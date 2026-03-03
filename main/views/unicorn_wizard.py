"""
🦄 UNICORN WIZARD - Simple Step-by-Step Profile Builder
1 page par section = SIMPLE et qui MARCHE
"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from ..models import UnicornEscortProfile, UnicornContactInfo, UnicornLocation, UnicornServices, UnicornPricing, UnicornLanguages, UnicornCreator, Country, City, District, UnicornMedia

# Configuration des steps
WIZARD_STEPS = {
    1: {'name': 'basic', 'title': 'Basic Information', 'template': 'unicorn/wizard/step_1_basic.html'},
    2: {'name': 'media', 'title': 'Media Gallery', 'template': 'unicorn/wizard/step_2_media.html'},
    3: {'name': 'contact', 'title': 'Contact Information', 'template': 'unicorn/wizard/step_3_contact.html'},
    4: {'name': 'location', 'title': 'Location', 'template': 'unicorn/wizard/step_4_location.html'},
    5: {'name': 'services', 'title': 'Services Offered', 'template': 'unicorn/wizard/step_5_services.html'},
    6: {'name': 'languages', 'title': 'Languages', 'template': 'unicorn/wizard/step_7_languages.html'},
    7: {'name': 'video', 'title': 'Video Profile', 'template': 'unicorn/wizard/step_9_video.html'},
    8: {'name': 'verification', 'title': 'Profile Verification', 'template': 'unicorn/wizard/step_10_verification.html'},
}

TOTAL_STEPS = len(WIZARD_STEPS)


@login_required
def wizard_step(request, step=1):
    """
    Affiche et traite une étape du wizard
    """
    # Validation du step
    if step < 1 or step > TOTAL_STEPS:
        messages.error(request, "Invalid step number")
        return redirect('main:unicorn_manage_profiles')
    
    step_config = WIZARD_STEPS[step]
    
    # Récupérer ou créer le profil
    user_profile = request.user.user_profile
    
    # Vérifier si on édite un profil existant (via profile_id dans l'URL ou session)
    profile_id = request.GET.get('profile_id') or request.session.get('editing_profile_id')
    profile = None
    created = False
    
    if profile_id:
        # Éditer un profil existant
        try:
            if user_profile.account_type == "agency":
                from ..models import AgencyProfile
                agency_profile = AgencyProfile.objects.get(user_profile=user_profile)
                profile = UnicornEscortProfile.objects.get(id=profile_id, agency=agency_profile)
            else:
                profile = UnicornEscortProfile.objects.get(id=profile_id, user=request.user)
            created = False
        except UnicornEscortProfile.DoesNotExist:
            messages.error(request, "Profile not found or you don't have permission to edit it.")
            return redirect('main:manage_profiles')
    else:
        # Pas de profile_id fourni - rediriger vers create_profile pour créer un nouveau profil
        if user_profile.account_type == "agency":
            # Pour les agences, rediriger vers create_profile qui créera le profil
            return redirect('main:create_profile')
        else:
            # Pour les escorts individuels, utiliser get_or_create (un seul profil)
            profile, created = UnicornEscortProfile.objects.get_or_create(
                user=request.user,
                defaults={
                    'escort_name': request.user.username,
                    'gender': 'female',
                    'age': 18
                }
            )
    
    # ✅ Stocker le profil en édition dans la session (GET & POST)
    if profile:
        request.session['editing_profile_id'] = profile.id
        request.session['creating_profile_id'] = profile.id

    # Traitement POST - Sauvegarde
    if request.method == 'POST':
        print(f"\n🦄 === WIZARD STEP {step} SAVE ===")
        print(f"📊 POST data: {request.POST}")
        
        try:
            if step == 1:
                # Basic Info
                old_escort_name = profile.escort_name
                new_escort_name = request.POST.get('escort_name', profile.escort_name)
                
                profile.escort_name = new_escort_name
                profile.gender = request.POST.get('gender', profile.gender)
                profile.age = int(request.POST.get('age', profile.age))
                profile.ethnicity = request.POST.get('ethnicity', '')
                profile.nationality = request.POST.get('nationality', '')
                profile.hair_color = request.POST.get('hair_color', '')
                profile.hair_length = request.POST.get('hair_length', '')
                profile.eye_color = request.POST.get('eye_color', '')
                profile.height = request.POST.get('height') or None
                profile.weight = request.POST.get('weight') or None
                profile.body_type = request.POST.get('body_type', '')
                profile.bust_type = request.POST.get('bust_type', '')
                profile.breast_size = request.POST.get('breast_size', '')
                profile.pubic_hair = request.POST.get('pubic_hair', '')
                profile.has_tattoos = request.POST.get('has_tattoos') == 'on'
                profile.has_piercings = request.POST.get('has_piercings') == 'on'
                profile.about_me = request.POST.get('about_me', '')
                
                # Si le nom a changé ou si le slug est vide, régénérer le slug basé sur le nom
                if new_escort_name != old_escort_name or not profile.slug:
                    profile.slug = ''  # Réinitialiser le slug pour le régénérer
                    profile.generate_slug()  # Générer le slug basé sur le nouveau nom
                
                profile.save()
                
            elif step == 3:
                # Contact Info
                contact, _ = UnicornContactInfo.objects.get_or_create(profile=profile)
                contact.country_code = request.POST.get('country_code', '+972')
                contact.phone = request.POST.get('phone', '')
                contact.whatsapp = request.POST.get('whatsapp') == 'on'
                contact.viber = request.POST.get('viber') == 'on'
                contact.telegram = request.POST.get('telegram') == 'on'
                contact.line = request.POST.get('line') == 'on'
                contact.wechat = request.POST.get('wechat') == 'on'
                contact.snapchat = request.POST.get('snapchat') == 'on'
                contact.telegram_id = request.POST.get('telegram_id', '')
                contact.line_id = request.POST.get('line_id', '')
                contact.wechat_id = request.POST.get('wechat_id', '')
                contact.snapchat_id = request.POST.get('snapchat_id', '')
                contact.website = request.POST.get('website', '')
                contact.save()
                
            elif step == 4:
                # Location
                location, _ = UnicornLocation.objects.get_or_create(profile=profile)
                location.country_id = request.POST.get('country') or None
                location.city_id = request.POST.get('city') or None
                
                # Districts - utiliser _id pour assigner l'ID directement
                district_1_id = request.POST.get('district_1', '')
                district_2_id = request.POST.get('district_2', '')
                
                location.district_1_id = district_1_id if district_1_id else None
                location.district_2_id = district_2_id if district_2_id else None
                
                location.save()
                
            elif step == 5:
                # Services
                services, _ = UnicornServices.objects.get_or_create(profile=profile)
                
                # Flirt type (virtual/real/ai/mixed)
                services.flirt_type = request.POST.get('flirt_type', '')
                
                # Orientation
                services.orientation = request.POST.get('orientation', '')
                
                # Target clients
                services.service_for_men = request.POST.get('service_for_men') == 'on'
                services.service_for_women = request.POST.get('service_for_women') == 'on'
                services.service_for_couples = request.POST.get('service_for_couples') == 'on'
                services.service_for_trans = request.POST.get('service_for_trans') == 'on'
                services.service_for_gays = request.POST.get('service_for_gays') == 'on'
                services.service_for_groups = request.POST.get('service_for_groups') == 'on'
                
                # All service checkboxes (virtual, AI, real, and legacy services)
                service_fields = [f for f in dir(services) if f.startswith('service_') and not f.startswith('service_for_') and not f.startswith('service_type_')]
                for field in service_fields:
                    if hasattr(services, field):
                        setattr(services, field, request.POST.get(field) == 'on')
                
                services.save()
                
            elif step == 6:
                # Languages
                lang, _ = UnicornLanguages.objects.get_or_create(profile=profile)
                lang.language_1 = request.POST.get('language_1', '')
                lang.language_1_level = request.POST.get('language_1_level', '')
                lang.language_2 = request.POST.get('language_2', '')
                lang.language_2_level = request.POST.get('language_2_level', '')
                lang.save()
                
            elif step == 7:
                # Video Upload
                from main.services.supabase_storage import supabase_storage
                
                # ✅ NOUVEAU: Gérer la suppression de la vidéo existante
                if request.POST.get('delete_video') == 'true':
                    print("🗑️ Deleting existing video...")
                    existing_videos = UnicornMedia.objects.filter(
                        profile=profile,
                        media_type='video'
                    )
                    
                    for video in existing_videos:
                        # Supprimer de Supabase
                        try:
                            if video.supabase_path:
                                supabase_storage.delete_file(video.supabase_path)
                                print(f"✅ Deleted video from Supabase: {video.supabase_path}")
                        except Exception as e:
                            print(f"⚠️ Error deleting from Supabase: {e}")
                        
                        # Supprimer de la DB
                        video.delete()
                    
                    messages.success(request, "Video deleted successfully!")
                
                # Upload nouvelle vidéo
                if request.FILES.get('video'):
                    video_file = request.FILES['video']
                    print(f"📹 Uploading new video: {video_file.name}")
                    
                    # ✅ Supprimer l'ancienne vidéo AVANT d'uploader la nouvelle
                    existing_videos = UnicornMedia.objects.filter(
                        profile=profile,
                        media_type='video'
                    )
                    
                    for old_video in existing_videos:
                        try:
                            if old_video.supabase_path:
                                supabase_storage.delete_file(old_video.supabase_path)
                                print(f"✅ Deleted old video from Supabase: {old_video.supabase_path}")
                        except Exception as e:
                            print(f"⚠️ Error deleting old video: {e}")
                        
                        old_video.delete()
                    
                    # Upload vers Supabase
                    upload_result = supabase_storage.upload_file(
                        file=video_file,
                        profile_id=profile.id,
                        media_type='video',
                        file_name=video_file.name
                    )
                    
                    if upload_result['success']:
                        # Créer le nouvel objet UnicornMedia
                        data = upload_result['data']
                        UnicornMedia.objects.create(
                            profile=profile,
                            uploaded_by=request.user,
                            media_type='video',
                            supabase_path=data['supabase_path'],
                            supabase_url=data['supabase_url'],
                            file_name=data['file_name'],
                            file_size=data['file_size'],
                            mime_type=data['mime_type'],
                            is_active=True
                        )
                        print(f"✅ New video uploaded successfully: {data['supabase_url']}")
                        messages.success(request, "Video uploaded successfully!")
                    else:
                        print(f"❌ Video upload failed: {upload_result.get('error')}")
                        messages.error(request, f"Error uploading video: {upload_result.get('error')}")
                        
            elif step == 9:
                # Verification Photo Upload
                if request.FILES.get('verification_photo'):
                    from main.services.supabase_storage import supabase_storage
                    
                    photo_file = request.FILES['verification_photo']
                    print(f"📸 Uploading verification photo: {photo_file.name}")
                    
                    # Upload vers Supabase avec la bonne signature
                    upload_result = supabase_storage.upload_file(
                        file=photo_file,
                        profile_id=profile.id,
                        media_type='verification',
                        file_name=photo_file.name
                    )
                    
                    if upload_result['success']:
                        # Créer ou mettre à jour l'objet UnicornMedia
                        UnicornMedia.objects.filter(
                            profile=profile,
                            media_type='photo',
                            photo_type='verification'
                        ).update(is_active=False)  # Désactiver les anciennes photos
                        
                        data = upload_result['data']
                        UnicornMedia.objects.create(
                            profile=profile,
                            uploaded_by=request.user,
                            media_type='photo',
                            photo_type='verification',
                            supabase_path=data['supabase_path'],
                            supabase_url=data['supabase_url'],
                            file_name=data['file_name'],
                            file_size=data['file_size'],
                            mime_type=data['mime_type'],
                            width=data.get('width'),
                            height=data.get('height'),
                            is_active=True,
                            is_verified=False  # En attente de vérification admin
                        )
                        print(f"✅ Verification photo uploaded successfully: {data['supabase_url']}")
                    else:
                        print(f"❌ Verification photo upload failed: {upload_result.get('error')}")
                        messages.error(request, f"Error uploading photo: {upload_result.get('error')}")
            
            # Media (step 2) géré par upload AJAX direct
            
            # Pas de message de succès pour éviter les messages répétés
            print(f"✅ Step {step} saved successfully\n")
            
            # Sauvegarder le profile_id dans la session pour les prochaines étapes
            if profile:
                request.session['editing_profile_id'] = profile.id
                request.session['creating_profile_id'] = profile.id  # Mettre à jour aussi creating_profile_id
            
            # Rediriger vers le step suivant
            if step < TOTAL_STEPS:
                return redirect('main:unicorn_wizard_step', step=step+1)
            else:
                # Nettoyer la session quand le wizard est terminé
                request.session.pop('creating_profile_id', None)
                request.session.pop('editing_profile_id', None)
                return redirect('main:unicorn_wizard_complete')
                
        except Exception as e:
            print(f"❌ Error saving step {step}: {e}")
            messages.error(request, f"Error saving: {str(e)}")
    
    # GET - Afficher le formulaire
    context = {
        'profile': profile,
        'step': step,
        'step_config': step_config,
        'total_steps': TOTAL_STEPS,
        'progress_percentage': int((step / TOTAL_STEPS) * 100),
        'prev_step': step - 1 if step > 1 else None,
        'next_step': step + 1 if step < TOTAL_STEPS else None,
    }
    
    # Charger les données spécifiques au step
    if step == 1:
        # Charger les choix de nationalité depuis le modèle
        context['nationality_choices'] = UnicornEscortProfile._meta.get_field('nationality').choices
    elif step == 3:
        context['contact_info'] = getattr(profile, 'contact_info', None)
    elif step == 4:
        context['location'] = getattr(profile, 'location', None)
        # Charger tous les pays pour le select
        context['countries'] = Country.objects.filter(active=True).order_by('-priority', 'code')
    elif step == 5:
        context['services'] = getattr(profile, 'services', None)
    elif step == 6:
        context['languages'] = getattr(profile, 'languages', None)
    elif step == 7:
        # Charger la vidéo existante si elle existe
        existing_video = UnicornMedia.objects.filter(
            profile=profile,
            media_type='video',
            is_active=True
        ).first()
        context['existing_video'] = existing_video
    elif step == 9:
        # Charger la photo de vérification existante si elle existe
        existing_verification = UnicornMedia.objects.filter(
            profile=profile,
            media_type='photo',
            photo_type='verification',
            is_active=True
        ).first()
        context['existing_verification'] = existing_verification
    
    return render(request, step_config['template'], context)


@login_required
def wizard_complete(request):
    """Page de félicitations après avoir terminé le wizard"""
    try:
        profile = request.user.unicorn_profile
        profile.is_complete = True
        profile.save()
    except:
        profile = None
    
    context = {
        'profile': profile,
    }
    
    return render(request, 'unicorn/wizard/complete.html', context)


@login_required
def wizard_reset(request):
    """Reset wizard session"""
    messages.info(request, "Wizard reset")
    return redirect('unicorn_wizard:wizard_step', step=1)

