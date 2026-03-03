from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Avg
from django.db import models

from main.models import UserProfile, AgencyProfile
from main.models.unicorn.reviews import UnicornReview

@login_required
def my_favorites(request):
    """Vue pour afficher les favoris d'un membre - UNICORN SYSTEM"""
    from main.models.unicorn.favorites import UnicornFavorite
    
    try:
        # ⚡ OPTIMISATION N+1: Récupérer les favoris Unicorn avec TOUTES les relations
        from django.db.models import Prefetch
        from main.models.unicorn.media import UnicornMedia
        
        favorites_queryset = UnicornFavorite.objects.filter(
            user=request.user,
            profile__is_active=True,
            profile__moderation_status='ACTIVE'  # ✅ Seulement profils approuvés
        ).select_related(
            'profile',
            'profile__user',
            'profile__user__user_profile',
            'profile__location',
            'profile__location__city',
            'profile__location__country',
            'profile__subscription',
        ).prefetch_related(
            # ⚡ Prefetch SEULEMENT la photo primaire (pas toute la galerie)
            Prefetch(
                'profile__media_files',
                queryset=UnicornMedia.objects.filter(is_active=True, is_primary=True).order_by('display_order')[:1],
                to_attr='primary_photo_cached'
            )
        ).order_by('-created_at')
        
        favorites_count = favorites_queryset.count()
        print(f"🔍 DEBUG my_favorites: {favorites_count} favorites found")
        
        # Préparer les données pour le template
        favorites_data = []
        for favorite_obj in favorites_queryset:
            profile = favorite_obj.profile
            # Récupérer les données nécessaires
            escort_name = profile.escort_name if hasattr(profile, 'escort_name') else profile.user.username
            location = "Unknown"
            primary_photo = None
            
            try:
                if hasattr(profile, 'location') and profile.location:
                    if profile.location.city:
                        location = profile.location.city.name
                    elif profile.location.country:
                        location = profile.location.country.name
            except:
                pass
            
            # ⚡ OPTIMISATION: Utiliser la photo déjà chargée (0 queries!)
            try:
                primary_photo = profile.primary_photo_cached[0] if hasattr(profile, 'primary_photo_cached') and profile.primary_photo_cached else None
            except (IndexError, AttributeError):
                primary_photo = None
        
            favorites_data.append({
                'escort': profile,
                'favorite': favorite_obj,
                'escort_name': escort_name,
                'location': location,
                'primary_photo': primary_photo,
                'escort_url': f"/unicorn/{profile.slug}/" if hasattr(profile, 'slug') else f"/escorts/{profile.id}/",
            })
        
        # Paginer les résultats
        paginator = Paginator(favorites_data, 12)  # 12 par page
        page = request.GET.get('page')
        favorites = paginator.get_page(page)
        
        print(f"🔍 DEBUG: favorites object type: {type(favorites)}")
        print(f"🔍 DEBUG: favorites_count: {favorites_count}")
        
        context = {
            'favorites': favorites,
            'favorites_count': favorites_count,
            'total_favorites': favorites_count,  # Pour compatibilité avec le template
        }
        print(f"🔍 DEBUG: Context created successfully")
        return render(request, "private_area/member_favorites.html", context)
    except Exception as e:
        print(f"❌ Error in my_favorites: {e}")
        import traceback
        traceback.print_exc()
        # Fallback avec des données vides
        context = {
            'favorites': [],
            'favorites_count': 0,
            'total_favorites': 0,  # Pour compatibilité avec le template
        }
        return render(request, "private_area/member_favorites.html", context)

@login_required
def my_reviews(request):
    """Vue pour afficher les avis d'un membre - UNICORN SYSTEM"""
    from main.models.unicorn.reviews import UnicornReview
    from django.core.paginator import Paginator
    
    try:
        # Récupérer les avis Unicorn avec les données nécessaires
        reviews = UnicornReview.objects.filter(
            reviewer=request.user
        ).select_related(
            'profile',
            'profile__location',
            'profile__location__city',
            'profile__location__country',
            'profile__subscription'
        ).prefetch_related(
            'profile__media_files'
        ).order_by('-created_at')
        
        # Paginer les résultats
        paginator = Paginator(reviews, 10)  # 10 par page
        page = request.GET.get('page')
        reviews_page = paginator.get_page(page)
        
        # Calculer les statistiques
        total_reviews = reviews.count()
        avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
        
        context = {
            'reviews': reviews_page,
            'page_obj': reviews_page,
            'total_reviews': total_reviews,
            'avg_rating': round(avg_rating, 1),
        }
        return render(request, "private_area/member_reviews.html", context)
    except Exception as e:
        print(f"❌ Error in my_reviews: {e}")
        # Fallback avec des données vides
        context = {
            'reviews': [],
            'total_reviews': 0,
            'avg_rating': 0,
        }
        return render(request, "private_area/member_reviews.html", context)

@login_required
def my_fans(request):
    """Vue pour afficher les fans d'un escort/agence - adaptée comme comments"""
    from main.models import UnicornEscortProfile, AgencyProfile
    from main.models.unicorn.favorites import UnicornFavorite
    from django.contrib.auth.models import User
    
    # Récupérer les paramètres de filtre
    selected_profile_id = request.GET.get("profile")
    
    # Initialiser les variables
    fans_users = []
    account_type = None
    agency_profiles = []
    
    try:
        user_profile = request.user.user_profile
    except ObjectDoesNotExist:
        messages.error(request, "Vous devez d'abord créer votre profil.")
        return redirect('main:private_area')
    
    # Vérifier que l'utilisateur est un escort ou une agence
    if user_profile.account_type not in ['escort', 'agency']:
        messages.error(request, "Cette page est réservée aux escorts et agences.")
        return redirect('main:private_area')
    
    # Vérifier si l'utilisateur a un UnicornEscortProfile (escort)
    try:
        unicorn_profile = UnicornEscortProfile.objects.get(user=request.user)
        account_type = "escort"
        # Pour les escorts : récupérer leurs propres fans
        favorites = UnicornFavorite.objects.filter(profile=unicorn_profile).select_related('user')
        fans_users = [fav.user for fav in favorites]
        
    except UnicornEscortProfile.DoesNotExist:
        # Vérifier si c'est une agence
        if user_profile.account_type == "agency":
            account_type = "agency"
            try:
                agency_profile = AgencyProfile.objects.get(user_profile=user_profile)
                
                # Récupérer tous les profils de l'agence via le champ agency
                agency_profiles = UnicornEscortProfile.objects.filter(agency=agency_profile)
                
                # Filtrer par profil si spécifié
                if selected_profile_id:
                    try:
                        selected_profile = agency_profiles.get(id=selected_profile_id)
                        favorites = UnicornFavorite.objects.filter(profile=selected_profile).select_related('user')
                        fans_users = [fav.user for fav in favorites]
                    except UnicornEscortProfile.DoesNotExist:
                        fans_users = []
                else:
                    # Tous les fans de tous les profils de l'agence
                    favorites = UnicornFavorite.objects.filter(profile__in=agency_profiles).select_related('user')
                    # Récupérer les users uniques (distinct)
                    fans_users = list(set([fav.user for fav in favorites]))
            except AgencyProfile.DoesNotExist:
                fans_users = []
        else:
            messages.error(request, "Access denied. This page is for escorts and agencies only.")
            return redirect('main:private_area')
    
    # Récupérer les UserProfile correspondants
    fans = UserProfile.objects.filter(user__in=fans_users)
    
    # Paginer les résultats
    paginator = Paginator(fans, 20)  # 20 par page
    page = request.GET.get('page')
    fans_page = paginator.get_page(page)
    
    context = {
        'fans': fans_page,
        'total_fans': paginator.count,
        'account_type': account_type,
        'user_profile': user_profile,
    }
    
    # Ajouter les données spécifiques aux agences
    if account_type == "agency":
        context.update({
            "agency_profiles": agency_profiles,
            "selected_profile_id": int(selected_profile_id) if selected_profile_id and selected_profile_id.isdigit() else None
        })
    
    return render(request, "private_area/my_fans.html", context)