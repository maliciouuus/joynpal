"""
Vue pour afficher le détail d'un profil Unicorn Escort
⚡ OPTIMISÉ N+1 QUERIES: Toutes les relations chargées efficacement
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Avg, Prefetch
from django.core.paginator import Paginator

from ..models import (
    UnicornEscortProfile,
    UnicornReview,
    UnicornMedia,
    UnicornFavorite
)


def unicorn_escort_detail(request, slug):
    """
    Affiche le détail complet d'un profil Unicorn Escort
    ⚡ OPTIMISÉ: Toutes les relations chargées en 1 seule query
    """
    # ⚡ OPTIMISATION N+1: Charger TOUTES les relations d'un coup
    try:
        profile = UnicornEscortProfile.objects.select_related(
            'user',
            'user__user_profile',  # ⚡ Pour vérifier account_type
            'location',
            'location__country',
            'location__city',
            'location__district_1',
            'location__district_2',
            'contact_info',
            'services',
            'pricing',
            'languages',
            'creator_platforms',
            'agency',  # ⚡ Pour vérifier ownership
            'subscription',  # ⚡ Pour afficher le badge subscription
        ).prefetch_related(
            # ⚡ Prefetch TOUS les médias d'un coup (au lieu de 5 queries séparées)
            # 🔒 SÉCURITÉ: EXCLURE les photos de vérification dès le chargement initial
            Prefetch(
                'media_files',
                queryset=UnicornMedia.objects.filter(
                    is_active=True
                ).exclude(
                    photo_type='verification'  # 🔒 EXCLURE les photos de vérification
                ).order_by('display_order', '-created_at'),
                to_attr='all_media'
            ),
            # ⚡ Prefetch reviews avec reviewer (au lieu de query par review)
            Prefetch(
                'reviews',
                queryset=UnicornReview.objects.filter(is_hidden=False).select_related('reviewer').order_by('-created_at'),
                to_attr='visible_reviews'
            ),
        ).get(slug=slug)
    except UnicornEscortProfile.DoesNotExist:
        # 🔗 SEO: Rediriger vers /videos/ si le profil n'existe pas (broken link)
        from django.urls import reverse
        return redirect(reverse('main:video_gallery'))
    
    # ✅ Vérifier si le profil est visible (moderation_status + is_active)
    is_visible_to_public = (profile.moderation_status == 'ACTIVE' and profile.is_active)
    
    if not is_visible_to_public and not request.user.is_staff:
        # Vérifier si l'utilisateur est le propriétaire du profil ou l'agence propriétaire
        is_owner = False
        if request.user.is_authenticated:
            # Propriétaire direct (escort individuelle)
            if request.user == profile.user:
                is_owner = True
            # Vérifier si c'est l'agence propriétaire
            elif hasattr(request.user, 'user_profile'):
                from ..models import AgencyProfile
                try:
                    user_profile = request.user.user_profile
                    if user_profile.account_type == "agency":
                        agency_profile = AgencyProfile.objects.get(user_profile=user_profile)
                        if profile.agency == agency_profile:
                            is_owner = True
                except:
                    pass
        
        if not is_owner:
            # Redirection silencieuse sans message (pour éviter les messages répétés)
            return redirect('main:index')
    
    # ⚡ OPTIMISATION: Utiliser les médias déjà chargés (0 queries supplémentaires!)
    # 🔒 SÉCURITÉ: all_media EXCLUT déjà les photos de vérification (via prefetch_related)
    all_media = profile.all_media
    
    # 🔒 SÉCURITÉ: Filtrer les médias en Python (0 queries DB)
    # EXCLURE ABSOLUMENT les photos de vérification (carte d'identité) de la galerie publique
    gallery_photos = [
        m for m in all_media 
        if m.media_type == 'photo' 
        and m.photo_type == 'gallery'
    ]
    profile_photo = next((m for m in all_media if m.media_type == 'photo' and m.photo_type == 'profile'), None)
    
    # Si pas de photo de profil, utiliser la première photo de galerie
    if not profile_photo and gallery_photos:
        profile_photo = gallery_photos[0]
    
    video = next((m for m in all_media if m.media_type == 'video'), None)
    
    # 🔒 SÉCURITÉ: Charger la photo de vérification séparément (seulement pour admin/owner)
    # Elle n'est JAMAIS incluse dans all_media ni dans gallery_photos
    verification_photo = None
    if request.user.is_staff or (request.user.is_authenticated and request.user == profile.user):
        verification_photo = UnicornMedia.objects.filter(
            profile=profile,
            media_type='photo',
            photo_type='verification',
            is_active=True
        ).first()
    
    # ⚡ OPTIMISATION: Reviews déjà chargées via prefetch_related
    reviews = profile.visible_reviews  # 0 queries supplémentaires!
    
    # Calculer la note moyenne
    average_rating = UnicornReview.get_average_rating(profile)
    review_count = UnicornReview.get_review_count(profile)
    
    # Vérifier si l'utilisateur peut laisser un avis et ajouter en favoris
    can_review = False
    has_reviewed = False
    is_favorite = False
    is_member = False
    
    if request.user.is_authenticated:
        # Vérifier si c'est un membre (pas escort/agency)
        try:
            user_profile = request.user.user_profile
            is_member = user_profile.account_type == 'member'
        except:
            is_member = False
        
        # Reviews (seulement pour membres)
        if is_member:
            has_reviewed = UnicornReview.objects.filter(
                profile=profile,
                reviewer=request.user
            ).exists()
            # L'utilisateur peut laisser un avis s'il n'en a pas déjà laissé
            can_review = not has_reviewed
            
            # Vérifier si le profil est dans les favoris (seulement pour membres)
            is_favorite = UnicornFavorite.objects.filter(
                user=request.user,
                profile=profile
            ).exists()
    
    # ⚡ OPTIMISATION: Profils similaires avec toutes les relations
    similar_profiles = []
    if hasattr(profile, 'location') and profile.location and profile.location.city:
        similar_profiles = UnicornEscortProfile.objects.filter(
            location__city=profile.location.city,
            gender=profile.gender,
            is_active=True
        ).exclude(id=profile.id).select_related(
            'location',
            'location__city',
            'location__country',
            'user',
            'subscription'
        ).prefetch_related(
            Prefetch(
                'media_files',
                queryset=UnicornMedia.objects.filter(is_active=True, photo_type='profile').order_by('display_order')[:1],
                to_attr='profile_photo_only'
            )
        )[:6]
    
    # Préparer l'affichage de la localisation traduite
    location_display = None
    districts_display = []
    if hasattr(profile, 'location') and profile.location:
        location_parts = []
        
        # Ajouter les districts
        if profile.location.district_1:
            districts_display.append(profile.location.district_1.get_name())
            location_parts.append(profile.location.district_1.get_name())
        if profile.location.district_2:
            districts_display.append(profile.location.district_2.get_name())
            # Ne pas ajouter district_2 dans location_display pour éviter surcharge
        
        if profile.location.city:
            location_parts.append(profile.location.city.get_name())
        if profile.location.country:
            location_parts.append(profile.location.country.get_name())
        
        if location_parts:
            location_display = ', '.join(location_parts)
    
    # 🎯 SEO: Structured Data (Schema.org)
    import json
    schema_data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": profile.escort_name,
        "description": profile.about_me[:200] if profile.about_me else f"Meet {profile.escort_name}, verified escort profile",
            "image": profile_photo.supabase_url if profile_photo and profile_photo.supabase_url else None,
    }
    
    # Ajouter localisation si disponible
    if hasattr(profile, 'location') and profile.location:
        schema_data["address"] = {
            "@type": "PostalAddress",
            "addressLocality": profile.location.city.get_name() if profile.location.city else None,
            "addressCountry": profile.location.country.code if profile.location.country else None,
        }
    
    # Ajouter pricing si disponible
    if hasattr(profile, 'pricing') and profile.pricing:
        price = profile.pricing.incall_1hour or profile.pricing.outcall_1hour
        if price:
            schema_data["offers"] = {
                "@type": "Offer",
                "price": str(price),
                "priceCurrency": "EUR",
                "description": "1 hour rate. Verified premium escorts directory with HD photos.. Browse premium escorts on FuckNRoses."
            }
    
    # Ajouter reviews aggregate
    if review_count > 0 and average_rating:
        schema_data["aggregateRating"] = {
            "@type": "AggregateRating",
            "ratingValue": f"{average_rating:.1f}",
            "reviewCount": str(review_count),
            "bestRating": "5",
            "worstRating": "1"
        }
    
    # 🎯 SEO: Meta Tags optimisés avec mots-clés prioritaires
    from django.utils.translation import get_language
    current_language = get_language() or 'en'
    
    city_name = profile.location.city.get_name(language=current_language) if (hasattr(profile, 'location') and profile.location and profile.location.city) else "Worldwide"
    country_name = profile.location.country.get_name(language=current_language) if (hasattr(profile, 'location') and profile.location and profile.location.country) else ""
    country_code = profile.location.country.code.lower() if (hasattr(profile, 'location') and profile.location and profile.location.country) else ""
    
    is_israel = country_code == 'il'
    
    # Optimisation pour Israël avec mots-clés hébreux
    if is_israel and hasattr(profile, 'location') and profile.location and profile.location.city:
        city_name_he = profile.location.city.get_name(language='he')
        city_name_en = profile.location.city.get_name(language='en')
        
        if current_language == 'he':
            # Hébreu - Mots-clés prioritaires - Titre limité à 60 caractères
            meta_title = f"{profile.escort_name} - נערת ליווי {city_name_he} | FuckNRoses"
            if len(meta_title) > 60:
                # Raccourcir le nom si nécessaire
                max_name_len = 60 - len(f" - נערת ליווי {city_name_he} | FuckNRoses")
                if max_name_len > 0 and len(profile.escort_name) > max_name_len:
                    escort_name_short = profile.escort_name[:max_name_len].strip()
                    meta_title = f"{escort_name_short} - נערת ליווי {city_name_he} | FuckNRoses"
                else:
                    meta_title = f"{profile.escort_name} | FuckNRoses"
            # Meta description hébreu - Minimum 70 caractères, maximum 155
            meta_description = f"פגוש את {profile.escort_name}, נערת ליווי מאומתת ב{city_name_he}"
            if profile.age:
                meta_description += f". {profile.age} שנים"
            if review_count > 0:
                meta_description += f", {review_count} ביקורות מאומתות"
            if average_rating:
                meta_description += f", דירוג {average_rating:.1f}★"
            meta_description += ". צפה בפרופיל, תמונות, מחירים ב-FuckNRoses."
            
            # S'assurer que la description est entre 70 et 155 caractères
            if len(meta_description) < 70:
                meta_description = f"פגוש את {profile.escort_name}, נערת ליווי מאומתת ב{city_name_he}. פרופיל פרימיום עם תמונות HD וביקורות מאומתות ב-FuckNRoses."
            if len(meta_description) > 155:
                meta_description = meta_description[:152] + "..."
            
            meta_keywords = f"{profile.escort_name}, נערת ליווי {city_name_he}, ליווי {city_name_he}, זונה {city_name_he}"
            if profile.age:
                meta_keywords += f", {profile.age} שנים"
            meta_keywords += f", escorts {city_name_en}, verified escort {city_name_en}"
        else:
            # Anglais pour Israël - Titre limité à 60 caractères
            meta_title = f"{profile.escort_name} - Escort in {city_name_en} | FuckNRoses"
            if len(meta_title) > 60:
                # Raccourcir le nom si nécessaire
                max_name_len = 60 - len(f" - Escort in {city_name_en} | FuckNRoses")
                if max_name_len > 0 and len(profile.escort_name) > max_name_len:
                    escort_name_short = profile.escort_name[:max_name_len].strip()
                    meta_title = f"{escort_name_short} - Escort in {city_name_en} | FuckNRoses"
                else:
                    meta_title = f"{profile.escort_name} | FuckNRoses"
            # Meta description - Minimum 70 caractères, maximum 155
            meta_description = f"Meet {profile.escort_name}, verified escort in {city_name_en}, Israel"
            if profile.age:
                meta_description += f". {profile.age} years old"
            if profile.gender:
                meta_description += f" {profile.get_gender_display().lower()}"
            meta_description += " escort"
            if review_count > 0:
                meta_description += f" with {review_count} verified reviews"
            if average_rating:
                meta_description += f" and {average_rating:.1f}★ rating"
            meta_description += ". View profile, photos, rates on FuckNRoses."
            
            # S'assurer que la description est entre 70 et 155 caractères
            if len(meta_description) < 70:
                meta_description = f"Meet {profile.escort_name}, verified escort in {city_name_en}, Israel. Premium profile with HD photos, verified reviews, and secure booking on FuckNRoses."
            if len(meta_description) > 155:
                meta_description = meta_description[:152] + "..."
            
            meta_keywords = f"{profile.escort_name}, escort {city_name_en}, escorts {city_name_en}, נערת ליווי {city_name_he}"
            if profile.gender:
                meta_keywords += f", {profile.get_gender_display().lower()} escort"
            if profile.age:
                meta_keywords += f", {profile.age} years old"
            meta_keywords += ", verified escort, premium escort israel"
    else:
        # Autres pays - Titre limité à 60 caractères
        meta_title = f"{profile.escort_name}"
        if profile.age:
            meta_title += f" - {profile.age}yo"
        meta_title += f" in {city_name} | FuckNRoses"
        # Limiter à 60 caractères
        if len(meta_title) > 60:
            # Raccourcir le nom si nécessaire
            max_name_len = 60 - len(f" - {profile.age}yo in {city_name} | FuckNRoses") if profile.age else 60 - len(f" in {city_name} | FuckNRoses")
            if max_name_len > 0 and len(profile.escort_name) > max_name_len:
                escort_name_short = profile.escort_name[:max_name_len].strip()
                if profile.age:
                    meta_title = f"{escort_name_short} - {profile.age}yo in {city_name} | FuckNRoses"
                else:
                    meta_title = f"{escort_name_short} in {city_name} | FuckNRoses"
            else:
                meta_title = f"{profile.escort_name} | FuckNRoses"
        
        # Meta description - Minimum 70 caractères, maximum 155
        meta_description = f"Meet {profile.escort_name}, verified escort"
        if profile.age:
            meta_description += f". {profile.age} years old"
        if profile.gender:
            meta_description += f" {profile.get_gender_display().lower()}"
        meta_description += f" escort in {city_name}"
        if country_name:
            meta_description += f", {country_name}"
        meta_description += ". Premium profile with HD photos, verified reviews, and secure booking on FuckNRoses."
        
        # S'assurer que la description est entre 70 et 155 caractères
        if len(meta_description) < 70:
            meta_description = f"Meet {profile.escort_name}, verified escort in {city_name}. Premium profile with HD photos, verified reviews, and secure booking on FuckNRoses."
        if len(meta_description) > 155:
            meta_description = meta_description[:152] + "..."
        if country_name:
            meta_description += f", {country_name}"
        if review_count > 0:
            meta_description += f". {review_count} verified reviews"
        if average_rating:
            meta_description += f", {average_rating:.1f}★ rating"
        meta_description += ". View profile, photos, rates."
        # Limiter à 155 caractères
        if len(meta_description) > 155:
            meta_description = meta_description[:152] + "..."
        
        meta_keywords = f"{profile.escort_name}, escort {city_name}"
        if country_name:
            meta_keywords += f", {country_name} escorts"
        if profile.gender:
            meta_keywords += f", {profile.get_gender_display().lower()} escort"
        if profile.age:
            meta_keywords += f", {profile.age} years old"
        meta_keywords += ", verified escort, premium escort"
    
    # OG Image
    meta_image = profile_photo.supabase_url if (profile_photo and profile_photo.supabase_url) else None
    
    context = {
        'profile': profile,
        'escort': profile,  # Alias pour compatibilité avec les templates existants
        'gallery_photos': gallery_photos,
        'profile_photo': profile_photo,
        'video': video,
        'verification_photo': verification_photo,
        'reviews': reviews,
        'average_rating': average_rating,
        'review_count': review_count,
        'can_review': can_review,
        'has_reviewed': has_reviewed,
        'is_favorite': is_favorite,
        'is_member': is_member,  # Flag pour savoir si c'est un membre
        'similar_profiles': similar_profiles,
        'location_display': location_display,  # Localisation traduite
        'districts_display': districts_display,  # Liste des districts
        'is_unicorn': True,  # Flag pour le template
        # 🎯 SEO Meta Tags
        'meta_title': meta_title,
        'meta_description': meta_description,
        'meta_keywords': meta_keywords,
        'meta_image': meta_image,
        'og_type': 'profile',
        'schema_data': json.dumps(schema_data, ensure_ascii=False),
        'canonical_url': f'/escort/{profile.slug}/',
    }
    
    return render(request, 'unicorn/escort_detail.html', context)

