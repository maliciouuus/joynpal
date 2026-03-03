"""
API pour la gestion des médias Unicorn
"""
import json
import uuid
import traceback
from datetime import timedelta
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View
from django.core.exceptions import ObjectDoesNotExist
from django.utils import timezone
from main.models.unicorn import UnicornMedia, MediaUploadSession, UnicornEscortProfile
from main.models import AgencyProfile
from main.services.supabase_storage import supabase_storage


def _resolve_active_profile(request, explicit_profile_id=None):
    """
    Determine the UnicornEscortProfile the current user is allowed to manage.
    Supports escort accounts, agency accounts (with multiple profiles) and staff.
    """
    user = request.user
    user_profile = getattr(user, 'user_profile', None)

    # Collect candidate profile IDs (explicit argument, query params, POST, session, JSON body handled by caller)
    candidate_ids = [
        explicit_profile_id,
        request.GET.get('profile_id') if hasattr(request, 'GET') else None,
        request.POST.get('profile_id') if hasattr(request, 'POST') else None,
        request.session.get('editing_profile_id'),
        request.session.get('creating_profile_id'),
    ]

    profile_id = next((value for value in candidate_ids if value not in [None, '', 'null']), None)

    if profile_id is not None:
        try:
            profile_id = int(profile_id)
        except (TypeError, ValueError):
            profile_id = None

    # Escort accounts have a direct relation
    if hasattr(user, 'unicorn_profile'):
        profile = user.unicorn_profile
        if profile_id and profile.id != profile_id:
            # If a different profile_id is requested, ensure the user is staff or agency handling
            if user_profile and user_profile.account_type == "agency":
                pass  # handled below
            elif user.is_staff:
                try:
                    return UnicornEscortProfile.objects.get(id=profile_id)
                except UnicornEscortProfile.DoesNotExist:
                    return None
            else:
                return None
        else:
            return profile

    # Agency accounts can manage multiple profiles
    if user_profile and user_profile.account_type == "agency":
        try:
            agency_profile = AgencyProfile.objects.get(user_profile=user_profile)
        except AgencyProfile.DoesNotExist:
            return None

        if profile_id:
            try:
                return UnicornEscortProfile.objects.get(id=profile_id, agency=agency_profile)
            except UnicornEscortProfile.DoesNotExist:
                return None

        return UnicornEscortProfile.objects.filter(agency=agency_profile).first()

    # Staff users can manage any profile via profile_id
    if user.is_staff and profile_id:
        try:
            return UnicornEscortProfile.objects.get(id=profile_id)
        except UnicornEscortProfile.DoesNotExist:
            return None

    # Fallback for other account types with an explicit profile_id they own
    if profile_id:
        try:
            return UnicornEscortProfile.objects.get(id=profile_id, user=user)
        except UnicornEscortProfile.DoesNotExist:
            return None

    return None


@method_decorator(csrf_exempt, name='dispatch')
@method_decorator(login_required, name='dispatch')
class MediaAPIView(View):
    """
    API pour gérer les médias des profils escort
    """
    
    def get(self, request):
        """Récupérer les médias d'un profil"""
        try:
            profile = _resolve_active_profile(request)
            if not profile:
                return JsonResponse({
                    'success': False,
                    'error': 'No unicorn profile found. Please create a profile first.'
                }, status=400)
            print(f'📸 Loading media for profile: {profile.escort_name} (ID: {profile.id})')
            
            # Récupérer tous les médias du profil
            media_files = UnicornMedia.objects.filter(
                profile=profile,
                is_active=True
            ).order_by('display_order', '-created_at')
            
            print(f'📸 Found {media_files.count()} media files')
            
            # Organiser par type
            media_data = {
                'profile_photo': None,
                'gallery_photos': [],
                'videos': [],
                'verification_photo': None
            }
            
            for media in media_files:
                media_dict = {
                    'id': media.id,
                    'media_type': media.media_type,
                    'photo_type': media.photo_type,
                    'video_type': media.video_type,
                    'supabase_url': media.supabase_url,
                    'file_name': media.file_name,
                    'file_size': media.file_size,
                    'get_formatted_size': media.get_formatted_size(),
                    'title': media.title,
                    'description': media.description,
                    'is_primary': media.is_primary,
                    'is_private': media.is_private,
                    'is_verified': media.is_verified,
                    'display_order': media.display_order,
                    'created_at': media.created_at.isoformat(),
                    'width': media.width,
                    'height': media.height,
                    'duration': media.duration,
                    'get_formatted_duration': media.get_formatted_duration(),
                }
                
                # Organiser par type
                if media.media_type == 'photo':
                    if media.photo_type == 'profile':
                        media_data['profile_photo'] = media_dict
                    elif media.photo_type == 'gallery':
                        media_data['gallery_photos'].append(media_dict)
                    elif media.photo_type == 'verification':
                        media_data['verification_photo'] = media_dict
                elif media.media_type == 'video':
                    media_data['videos'].append(media_dict)
            
            return JsonResponse({
                'success': True,
                'media': media_data,
                'stats': {
                    'total_photos': len(media_data['gallery_photos']) + (1 if media_data['profile_photo'] else 0) + (1 if media_data['verification_photo'] else 0),
                    'total_videos': len(media_data['videos']),
                    'gallery_photos_count': len(media_data['gallery_photos']),
                    'max_gallery_photos': 20,
                    'max_videos': 5
                }
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Error loading media: {str(e)}'
            }, status=500)
    
    def post(self, request):
        """Uploader un nouveau média"""
        try:
            profile = _resolve_active_profile(request, request.POST.get('profile_id'))
            if not profile:
                return JsonResponse({
                    'success': False,
                    'error': 'No unicorn profile found. Please create a profile first.'
                }, status=400)
            
            # Vérifier si un fichier a été envoyé
            if 'file' not in request.FILES:
                return JsonResponse({
                    'success': False,
                    'error': 'No file provided'
                }, status=400)
            
            file = request.FILES['file']
            
            # Récupérer les paramètres
            media_type = request.POST.get('media_type', 'gallery_photo')
            
            # Déterminer le type de média et photo/video
            if media_type in ['profile', 'profile_photo']:
                media_type_val = 'photo'
                photo_type = 'profile'
                video_type = None
            elif media_type in ['gallery', 'gallery_photo']:
                media_type_val = 'photo'
                photo_type = 'gallery'
                video_type = None
            elif media_type in ['verification', 'verification_photo']:
                media_type_val = 'photo'
                photo_type = 'verification'
                video_type = None
            elif media_type in ['video', 'videos']:
                media_type_val = 'video'
                photo_type = None
                video_type = 'gallery'
            else:
                media_type_val = 'photo'
                photo_type = 'gallery'
                video_type = None
            
            # Upload vers Supabase S3 Storage
            upload_result = supabase_storage.upload_file(
                file=file,
                profile_id=profile.id,
                media_type=media_type,
                file_name=file.name
            )
            
            if not upload_result['success']:
                return JsonResponse({
                    'success': False,
                    'error': f"Upload failed: {upload_result['error']}"
                }, status=400)
            
            # Créer l'objet UnicornMedia avec les vraies données Supabase
            upload_data = upload_result['data']
            media = UnicornMedia.objects.create(
                profile=profile,
                uploaded_by=request.user,
                media_type=media_type_val,
                photo_type=photo_type,
                video_type=video_type,
                supabase_path=upload_data['supabase_path'],
                supabase_url=upload_data['supabase_url'],
                file_name=upload_data['file_name'],
                file_size=upload_data['file_size'],
                mime_type=upload_data['mime_type'],
                width=upload_data.get('width'),
                height=upload_data.get('height'),
                title=file.name,
                description="",
                is_primary=(photo_type == 'profile'),
                is_private=False,
                is_verified=(photo_type == 'verification'),
                is_active=True,
                display_order=0
            )
            
            return JsonResponse({
                'success': True,
                'media': {
                    'id': media.id,
                    'media_type': media.media_type,
                    'photo_type': media.photo_type,
                    'video_type': media.video_type,
                    'supabase_url': media.supabase_url,
                    'file_name': media.file_name,
                    'file_size': media.file_size,
                    'get_formatted_size': media.get_formatted_size(),
                    'title': media.title,
                    'description': media.description,
                    'is_primary': media.is_primary,
                    'is_private': media.is_private,
                    'is_verified': media.is_verified,
                    'display_order': media.display_order,
                    'created_at': media.created_at.isoformat(),
                    'width': media.width,
                    'height': media.height,
                    'duration': media.duration,
                    'get_formatted_duration': media.get_formatted_duration(),
                }
            })
            
        except Exception as e:
            print(f"❌ Media API POST Error: {str(e)}")
            print(f"❌ Traceback: {traceback.format_exc()}")
            return JsonResponse({
                'success': False,
                'error': f'Upload error: {str(e)}'
            }, status=500)


@method_decorator(csrf_exempt, name='dispatch')
@method_decorator(login_required, name='dispatch')
class MediaDetailAPIView(View):
    """
    API pour gérer un média spécifique
    """
    
    def delete(self, request, media_id):
        """Supprimer un média"""
        try:
            profile = _resolve_active_profile(request)
            if not profile:
                return JsonResponse({
                    'success': False,
                    'error': 'No unicorn profile found. Please create a profile first.'
                }, status=400)

            media = UnicornMedia.objects.get(id=media_id, profile=profile)
            
            # Supprimer le fichier de Supabase
            try:
                supabase_storage.delete_file(media.supabase_path)
                print(f"✅ File deleted from Supabase: {media.supabase_path}")
            except Exception as e:
                print(f"⚠️ Warning: Could not delete file from Supabase: {e}")
                # Continue anyway to delete from database
            
            # Supprimer l'objet de la base de données
            media.delete()
            
            return JsonResponse({
                'success': True,
                'message': 'Media deleted successfully'
            })
            
        except UnicornMedia.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Media not found'
            }, status=404)
        except Exception as e:
            print(f"❌ Delete error: {str(e)}")
            print(f"❌ Traceback: {traceback.format_exc()}")
            return JsonResponse({
                'success': False,
                'error': f'Delete error: {str(e)}'
            }, status=500)
    
    def patch(self, request, media_id):
        """Mettre à jour les métadonnées d'un média"""
        try:
            profile = _resolve_active_profile(request)
            if not profile:
                return JsonResponse({
                    'success': False,
                    'error': 'No unicorn profile found. Please create a profile first.'
                }, status=400)

            media = UnicornMedia.objects.get(id=media_id, profile=profile)
            
            data = json.loads(request.body)
            
            # Mettre à jour les champs autorisés
            if 'title' in data:
                media.title = data['title']
            if 'description' in data:
                media.description = data['description']
            if 'is_primary' in data:
                media.is_primary = data['is_primary']
            if 'is_private' in data:
                media.is_private = data['is_private']
            if 'display_order' in data:
                media.display_order = data['display_order']
            
            media.save()
            
            return JsonResponse({
                'success': True,
                'media': {
                    'id': media.id,
                    'title': media.title,
                    'description': media.description,
                    'is_primary': media.is_primary,
                    'is_private': media.is_private,
                    'order': media.order,
                }
            })
            
        except UnicornMedia.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Media not found'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Update error: {str(e)}'
            }, status=500)


@csrf_exempt
@login_required
def reorder_media(request):
    """Réorganiser l'ordre des médias"""
    try:
        data = json.loads(request.body)
        media_ids = data.get('media_ids', [])
        
        profile = _resolve_active_profile(request, explicit_profile_id=data.get('profile_id'))
        if not profile:
            return JsonResponse({
                'success': False,
                'error': 'No unicorn profile found. Please create a profile first.'
            }, status=400)
        
        # Mettre à jour l'ordre de chaque média
        for index, media_id in enumerate(media_ids):
            UnicornMedia.objects.filter(
                id=media_id,
                profile=profile
            ).update(display_order=index + 1)
        
        return JsonResponse({
            'success': True,
            'message': 'Media reordered successfully'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Reorder error: {str(e)}'
        }, status=500)


@csrf_exempt
@login_required
def create_upload_session(request):
    """Créer une session d'upload pour les gros fichiers"""
    try:
        data = json.loads(request.body)
        
        profile = _resolve_active_profile(request, explicit_profile_id=data.get('profile_id'))
        if not profile:
            return JsonResponse({
                'success': False,
                'error': 'No unicorn profile found. Please create a profile first.'
            }, status=400)
        
        # Créer une session d'upload
        session = MediaUploadSession.objects.create(
            profile=profile,
            file_name=data['file_name'],
            file_size=data['file_size'],
            mime_type=data['mime_type'],
            media_type=data['media_type'],
            photo_type=data.get('photo_type'),
            video_type=data.get('video_type'),
            is_primary=data.get('is_primary', False),
            is_private=data.get('is_private', False),
            expires_at=timezone.now() + timedelta(hours=24)
        )
        
        return JsonResponse({
            'success': True,
            'session_id': str(session.session_id),
            'upload_url': f'/api/unicorn/media/upload/{session.session_id}/'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Session creation error: {str(e)}'
        }, status=500)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def reorder_photos(request):
    """
    Réordonner les photos de la galerie
    """
    try:
        data = json.loads(request.body)
        photo_ids = data.get('photo_ids', [])
        
        print(f"\n📋 === REORDER PHOTOS REQUEST ===")
        print(f"👤 User: {request.user.username}")
        print(f"📊 Photo IDs: {photo_ids}")
        
        profile = _resolve_active_profile(request, explicit_profile_id=data.get('profile_id'))
        if not profile:
            return JsonResponse({
                'success': False,
                'error': 'No unicorn profile found'
            }, status=400)
        
        # Update display_order for each photo
        for index, photo_id in enumerate(photo_ids):
            try:
                media = UnicornMedia.objects.get(
                    id=photo_id,
                    profile=profile,
                    media_type='photo',
                    photo_type='gallery'
                )
                media.display_order = index
                media.save()
                print(f"✅ Photo {photo_id} → order {index}")
            except UnicornMedia.DoesNotExist:
                print(f"⚠️ Photo {photo_id} not found")
                continue
        
        print(f"✅ Photos reordered successfully!")
        print(f"=== END REORDER PHOTOS ===\n")
        
        return JsonResponse({
            'success': True,
            'message': 'Photos reordered successfully!'
        })
        
    except Exception as e:
        print(f"❌ Error reordering photos: {e}")
        traceback.print_exc()
        return JsonResponse({
            'success': False,
            'error': f'Error reordering photos: {str(e)}'
        }, status=400)
