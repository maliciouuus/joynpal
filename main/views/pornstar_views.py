from django.http import JsonResponse
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST
from django.utils import timezone

"""
✅ MIGRÉ vers UnicornCreator
Les fonctionnalités creator sont maintenant gérées via UnicornCreator et UnicornEscortProfile.creator_certified
"""
from main.models import UnicornEscortProfile
from main.models.unicorn.creator import UnicornCreator

@login_required
@require_POST
def save_pornstar_info(request):
    """Save creator profile information - MIGRÉ vers UnicornCreator"""
    try:
        # Get the Unicorn escort profile
        try:
            unicorn_profile = UnicornEscortProfile.objects.get(user=request.user)
        except UnicornEscortProfile.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Profile not found. Please create your profile first.'
            }, status=404)
        
        # Get or create UnicornCreator
        creator, created = UnicornCreator.objects.get_or_create(profile=unicorn_profile)
        
        # Get profile URLs
        onlyfans_url = request.POST.get('onlyfans_profile', '').strip()
        mym_url = request.POST.get('mym_profile', '').strip()
        pornhub_url = request.POST.get('pornhub_profile', '').strip()
        username = request.POST.get('profile_username', '').strip()
        
        # Validate URLs
        if onlyfans_url and not onlyfans_url.startswith('https://onlyfans.com/'):
            return JsonResponse({
                'success': False,
                'message': 'Invalid OnlyFans URL. Must start with https://onlyfans.com/'
            }, status=400)
            
        if mym_url and not mym_url.startswith('https://mym.fans/'):
            return JsonResponse({
                'success': False,
                'message': 'Invalid MYM URL. Must start with https://mym.fans/'
            }, status=400)
        
        if pornhub_url and not pornhub_url.startswith('https://www.pornhub.com/'):
            return JsonResponse({
                'success': False,
                'message': 'Invalid Pornhub URL. Must start with https://www.pornhub.com/'
            }, status=400)
            
        # Save profile information to UnicornCreator
        creator.onlyfans = onlyfans_url
        creator.mym = mym_url
        creator.pornhub = pornhub_url
        creator.save()
        
        # Reset creator_certified status when URLs are updated (admin must verify again)
        unicorn_profile.creator_certified = False
        unicorn_profile.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Creator profile submitted for verification',
            'data': {
                'onlyfans': creator.onlyfans,
                'mym': creator.mym,
                'pornhub': creator.pornhub,
                'is_verified': unicorn_profile.creator_certified,
                'status': 'approved' if unicorn_profile.creator_certified else 'pending'
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)

@login_required
def get_creator_status(request):
    """Get current creator profile status - MIGRÉ vers UnicornCreator"""
    try:
        unicorn_profile = UnicornEscortProfile.objects.get(user=request.user)
        creator = getattr(unicorn_profile, 'creator_platforms', None)
        
        # Get or create if doesn't exist
        if not creator:
            creator, _ = UnicornCreator.objects.get_or_create(profile=unicorn_profile)
        
        return JsonResponse({
            'success': True,
            'data': {
                'onlyfans_url': creator.onlyfans if creator else '',
                'mym_url': creator.mym if creator else '',
                'pornhub_url': creator.pornhub if creator else '',
                'is_verified': unicorn_profile.creator_certified,
                'status': 'approved' if unicorn_profile.creator_certified else 'pending',
                'platform': 'onlyfans' if creator and creator.onlyfans else 'mym' if creator and creator.mym else 'pornhub' if creator and creator.pornhub else None
            }
        })
        
    except UnicornEscortProfile.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Profile not found. Please create your profile first.'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)

@login_required
@user_passes_test(lambda u: u.is_staff)
@require_POST
def verify_creator(request, escort_id):
    """Admin view to verify creator status - MIGRÉ vers UnicornEscortProfile"""
    try:
        # Try UnicornEscortProfile first
        unicorn_profile = UnicornEscortProfile.objects.get(id=escort_id)
        
        action = request.POST.get('action')
        notes = request.POST.get('notes', '')
        
        if action == 'approve':
            unicorn_profile.creator_certified = True
            unicorn_profile.save()
            message = 'Creator status approved'
        elif action == 'reject':
            unicorn_profile.creator_certified = False
            unicorn_profile.save()
            message = 'Creator status rejected'
        else:
            return JsonResponse({
                'success': False,
                'message': 'Invalid action'
            }, status=400)
        
        return JsonResponse({
            'success': True,
            'message': message,
            'data': {
                'status': 'approved' if unicorn_profile.creator_certified else 'rejected',
                'is_verified': unicorn_profile.creator_certified,
                'verified_by': request.user.username
            }
        })
        
    except UnicornEscortProfile.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Profile not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)
