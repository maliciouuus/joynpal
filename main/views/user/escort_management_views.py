from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.utils import timezone
from django.db.models import Q, Count, Avg
from django.core.exceptions import ObjectDoesNotExist
from django.urls import reverse

from main.models import (
    UserProfile, MemberProfile,
    Country, City, SubscriptionPlan
)
from main.models import UnicornEscortProfile
from main.models.unicorn.reviews import UnicornReview

@login_required
def manage_profiles(request):
    """Page de gestion des profils d'escort avec le nouveau système parfait"""
    try:
        user_profile = request.user.user_profile
    except ObjectDoesNotExist:
        # Créer un profil utilisateur par défaut
        user_profile = UserProfile.objects.create(
            user=request.user,
            account_type='member'  # Par défaut, on met member
        )
        messages.info(request, "Un profil utilisateur a été créé pour vous.")
    
    # Vérifier que l'utilisateur est une escort ou une agence
    if user_profile.account_type not in ["escort", "agency"]:
        messages.error(request, "Cette page est réservée aux escorts et agences.")
        return redirect("main:private_area")
    
    # 🦄 NOUVEAU SYSTÈME PARFAIT - Afficher la page de gestion
    profiles = []
    
    # Récupérer les profils unicorn
    try:
        from main.services.subscription_service import ProfileSubscriptionService
        subscription_service = ProfileSubscriptionService()
        
        # Pour les agences, récupérer tous les profils liés à l'agence
        if user_profile.account_type == "agency":
            try:
                from main.models import AgencyProfile
                agency_profile = AgencyProfile.objects.get(user_profile=user_profile)
                # Filtrer les profils par le champ agency (exclure les soft-deleted)
                unicorn_profiles = UnicornEscortProfile.objects.filter(
                    agency=agency_profile,
                    deleted_at__isnull=True  # ✅ Exclure les profils supprimés
                ).select_related('location')
            except AgencyProfile.DoesNotExist:
                unicorn_profiles = UnicornEscortProfile.objects.none()
        else:
            # Pour les escorts individuels, récupérer leur propre profil (exclure les soft-deleted)
            unicorn_profiles = UnicornEscortProfile.objects.filter(
                user=request.user,
                deleted_at__isnull=True  # ✅ Exclure les profils supprimés
            ).select_related('location')
        
        for profile in unicorn_profiles:
            # Obtenir les infos de subscription
            subscription_info = subscription_service.get_subscription_info(profile)
            
            # Obtenir city et country depuis UnicornLocation
            city = 'Not set'
            country = 'Not set'
            if hasattr(profile, 'location') and profile.location:
                if profile.location.city:
                    city = profile.location.city.get_name()
                if profile.location.country:
                    country = profile.location.country.get_name()
            
            # Obtenir la première photo de profil ou de galerie
            photo_url = None
            try:
                from main.models import UnicornMedia
                profile_photo = UnicornMedia.objects.filter(
                    profile=profile,
                    media_type='photo',
                    photo_type='profile',
                    is_active=True
                ).first()
                
                if not profile_photo:
                    # Fallback sur la première photo de galerie
                    profile_photo = UnicornMedia.objects.filter(
                        profile=profile,
                        media_type='photo',
                        photo_type='gallery',
                        is_active=True
                    ).first()
                
                if profile_photo:
                    photo_url = profile_photo.supabase_url
            except Exception as e:
                print(f"Erreur lors de la récupération de la photo: {e}")
            
            # Générer l'URL du profil - s'assurer que le slug existe
            if not profile.slug:
                profile.generate_slug()
                profile.save(update_fields=['slug'])
            
            # Générer l'URL du profil
            from django.urls import reverse
            try:
                profile_url = reverse('main:unicorn_escort_detail', kwargs={'slug': profile.slug})
            except Exception as e:
                # Fallback si le slug n'est toujours pas valide
                print(f"Erreur génération URL pour profil {profile.id}: {e}")
                profile_url = f"/escort/{profile.slug}/" if profile.slug else "#"
            
            profiles.append({
                'id': profile.id,
                'name': profile.escort_name or 'Unnamed Profile',
                'type': 'unicorn',
                'created_at': profile.created_at,
                'updated_at': profile.updated_at,
                'is_active': profile.is_active,
                'moderation_status': profile.moderation_status,
                'rejection_reason': profile.rejection_reason if profile.moderation_status == 'REJECTED' else None,
                'photo': photo_url,
                'city': city,
                'country': country,
                'subscription': subscription_info,
                'slug': profile.slug,
                'url': profile_url,
            })
    except Exception as e:
        print(f"Erreur lors de la récupération des profils unicorn: {e}")
    
    # NOTE: Les profils legacy EscortProfile ont été migrés vers UnicornEscortProfile
    # Plus besoin de les récupérer séparément

    # Récupérer les plans disponibles
    plans = {
        'basic': SubscriptionPlan.objects.filter(plan_type='BASIC').first(),
        'premium': SubscriptionPlan.objects.filter(plan_type='PREMIUM').first(),
        'vip': SubscriptionPlan.objects.filter(plan_type='VIP').first(),
    }
    
    # Calculer les statistiques
    stats = {
        'total_profiles': len(profiles),
        'active_profiles': len([p for p in profiles if p.get('is_active', False)]),
        'pending_profiles': len([p for p in profiles if not p.get('is_active', False)]),
        'draft_profiles': 0,  # Pour l'instant, pas de brouillons
    }
    
    context = {
        'profiles': profiles,
        'user_profile': user_profile,
        'has_profiles': len(profiles) > 0,
        'page_title': '🦄 Manage Your Perfect Profiles',
        'page_subtitle': 'Create, edit, and manage your escort profiles',
        'plans': plans,  # Ajouter les plans
        'stats': stats,  # ✅ Ajouter les stats
    }
    
    return render(request, 'private_area/manage_profiles_premium.html', context)
    
    # NOTE: Le code legacy utilisant EscortProfile a été supprimé
    # Tous les profils sont maintenant gérés via UnicornEscortProfile
    
    # Ajouter des statistiques pour chaque profil
    for profile in profiles:
        profile.stats = {
            'views': profile.view_count if hasattr(profile, 'view_count') else 0,
            'reviews': UnicornReview.objects.filter(unicorn_profile=profile).count(),
            'rating': UnicornReview.objects.filter(unicorn_profile=profile).aggregate(Avg('rating'))['rating__avg'] or 0,
            'completion': profile.calculate_completion_percentage(),
        }

    context = {
        'profiles': profiles,
        'user_profile': user_profile,
        'can_create_profile': user_profile.account_type == "agency" and len(profiles) < 10  # Limite de 10 profils par agence
    }

    return render(request, 'private_area/manage_profiles.html', context)

@login_required
def create_profile(request):
    """Créer un nouveau profil d'escort"""
    try:
        user_profile = request.user.user_profile
    except ObjectDoesNotExist:
        messages.error(request, "Vous devez d'abord avoir un profil utilisateur.")
        return redirect('main:private_area')
    
    # Vérifier les permissions
    if user_profile.account_type not in ["escort", "agency"]:
        messages.error(request, "Seuls les escorts et agences peuvent créer des profils.")
        return redirect('main:private_area')
    
    if user_profile.account_type == "escort":
        # Une escort ne peut avoir qu'un seul profil
        try:
            existing_profile = UnicornEscortProfile.objects.get(user=request.user)
            messages.warning(request, "Vous avez déjà un profil escort.")
            return redirect('main:manage_profiles')
        except UnicornEscortProfile.DoesNotExist:
            # Rediriger vers le wizard qui créera le profil
            return redirect('main:unicorn_wizard_step', step=1)
    else:  # agency
        from main.models import AgencyProfile
        import uuid
        from django.contrib.auth.models import User
        
        try:
            agency_profile = AgencyProfile.objects.get(user_profile=user_profile)
            
            # Vérifier si un profil est en cours de création (protection contre double création)
            creating_profile_id = request.session.get('creating_profile_id')
            if creating_profile_id:
                try:
                    # Vérifier si le profil existe toujours et appartient à l'agence
                    existing_profile = UnicornEscortProfile.objects.get(
                        id=creating_profile_id,
                        agency=agency_profile
                    )
                    # Rediriger vers le wizard avec ce profile_id
                    return redirect(f'/private-area/unicorn/wizard/step/1/?profile_id={existing_profile.id}')
                except UnicornEscortProfile.DoesNotExist:
                    # Le profil n'existe plus, nettoyer la session
                    request.session.pop('creating_profile_id', None)
            
            # Vérifier la limite de profils pour l'agence (utiliser UnicornEscortProfile)
            profile_count = UnicornEscortProfile.objects.filter(agency=agency_profile).count()
            if profile_count >= 10:
                messages.error(request, "Vous avez atteint la limite de 10 profils.")
                return redirect('main:manage_profiles')
            
            # Créer un nouveau User pour ce profil escort
            escort_username = f"{request.user.username}_escort_{uuid.uuid4().hex[:8]}"
            escort_user = User.objects.create(
                username=escort_username,
                email=f"{escort_username}@example.com",
                is_active=False  # Inactif car c'est un profil d'agence
            )
            escort_user.set_password(f"temp_pass_{uuid.uuid4().hex[:8]}")
            escort_user.save()
            
            # Le signal post_save crée automatiquement un UserProfile avec account_type='member'
            # On doit le récupérer et mettre à jour le account_type
            from main.models import UserProfile
            escort_user_profile, created = UserProfile.objects.get_or_create(
                user=escort_user,
                defaults={
                    'account_type': 'escort',
                    'is_verified': False,
                }
            )
            # Si le profil existait déjà (créé par le signal), mettre à jour le account_type
            if not created:
                escort_user_profile.account_type = 'escort'
                escort_user_profile.is_verified = False
                escort_user_profile.save()
            
            # Créer le profil UnicornEscortProfile sans slug (sera généré automatiquement)
            # Le slug sera généré dans le wizard step 1 quand l'utilisateur saisira le nom
            new_profile = UnicornEscortProfile.objects.create(
                user=escort_user,
                escort_name="New Profile",
                gender='female',
                age=18,
                slug='',  # Slug vide, sera généré automatiquement par generate_slug() dans le save()
                is_active=False,
                agency=agency_profile
            )
            
            # Sauvegarder l'ID dans la session pour éviter la double création
            request.session['creating_profile_id'] = new_profile.id
            
            # Rediriger vers le wizard avec le profile_id pour éditer ce profil
            from django.urls import reverse
            return redirect(reverse('main:unicorn_wizard_step', kwargs={'step': 1}) + f'?profile_id={new_profile.id}')
            
        except AgencyProfile.DoesNotExist:
            messages.error(request, "Agency profile not found.")
            return redirect('main:manage_profiles')

@login_required
def edit_profile(request, profile_id):
    """Éditer un profil d'escort existant - Legacy function, redirects to Unicorn wizard"""
    # Cette fonction est legacy - rediriger vers le wizard Unicorn
    try:
        profile = UnicornEscortProfile.objects.get(id=profile_id)
        # Vérifier les permissions
        user_profile = request.user.user_profile
        if user_profile.account_type == "escort":
            if profile.user != request.user:
                messages.error(request, "Vous n'avez pas la permission d'éditer ce profil.")
                return redirect('main:manage_profiles')
        elif user_profile.account_type == "agency":
            try:
                agency_profile = user_profile.agency_profile
                if profile.agency != agency_profile:
                    messages.error(request, "Vous n'avez pas la permission d'éditer ce profil.")
                    return redirect('main:manage_profiles')
            except:
                messages.error(request, "Vous n'avez pas la permission d'éditer ce profil.")
                return redirect('main:manage_profiles')
        
        # Rediriger vers le wizard Unicorn
        return redirect('main:unicorn_wizard_step', step=1, profile_id=profile_id)
    except UnicornEscortProfile.DoesNotExist:
        messages.error(request, "Profil non trouvé.")
        return redirect('main:manage_profiles')

@login_required
def delete_profile(request, profile_id):
    """Supprimer un profil d'escort (legacy) - Cette fonction est deprecated"""
    # Cette fonction est legacy - rediriger vers unicorn_delete_profile
    # Si le profil est un UnicornEscortProfile, utiliser la fonction Unicorn
    try:
        profile = UnicornEscortProfile.objects.get(id=profile_id)
        # Rediriger vers la fonction de suppression Unicorn
        from django.urls import reverse
        return redirect('main:delete_unicorn_profile', profile_id=profile_id)
    except UnicornEscortProfile.DoesNotExist:
        # Si c'est vraiment un profil legacy, on peut le supprimer
        # Mais normalement, tous les profils devraient être migrés
        messages.error(request, "Profil non trouvé. Les profils legacy ont été migrés vers Unicorn.")
        return redirect('main:manage_profiles')