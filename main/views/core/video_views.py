"""
🎥 VIDEO VIEWS - TIKTOK STYLE
Views pour la galerie vidéo et le lecteur vidéo
"""

from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count
from django.core.cache import cache
import json

from main.models import UnicornEscortProfile, UnicornMedia, Country, City


def video_gallery(request):
    """Galerie vidéo avec preview cards - Style Agencies"""
    
    # Filtres (comme agencies)
    country_filter = request.GET.get("country")
    city_filter = request.GET.get("city")
    
    # Base query pour les vidéos avec préchargement des photos
    videos_query = UnicornMedia.objects.filter(
        media_type='video',
        is_active=True,
        profile__is_active=True
    ).select_related(
        'profile',
        'profile__location',
        'profile__location__city',
        'profile__location__country'
    ).prefetch_related(
        'profile__media_files'
    )
    
    # Filtres géographiques (comme agencies)
    if country_filter:
        videos_query = videos_query.filter(
            profile__location__country_id=country_filter
        )
    if city_filter:
        videos_query = videos_query.filter(
            profile__location__city_id=city_filter
        )
    
    # Pagination
    paginator = Paginator(videos_query, 12)  # 12 vidéos par page
    page_number = request.GET.get('page', 1)
    videos_page = paginator.get_page(page_number)
    
    # Countries avec compteur de vidéos (TOUS les pays actifs comme agencies)
    countries = Country.objects.annotate(
        video_count=Count(
            'unicornlocation__profile__media_files',
            filter=Q(
                unicornlocation__profile__media_files__media_type='video',
                unicornlocation__profile__media_files__is_active=True,
                unicornlocation__profile__is_active=True
            ),
            distinct=True
        )
    ).filter(active=True).order_by("code")  # Pas de video_count__gt=0 comme agencies
    
    # Cities du pays sélectionné (TOUTES les villes actives comme agencies)
    cities = []
    if country_filter:
        cities = City.objects.annotate(
            video_count=Count(
                'unicornlocation__profile__media_files',
                filter=Q(
                    unicornlocation__profile__media_files__media_type='video',
                    unicornlocation__profile__media_files__is_active=True,
                    unicornlocation__profile__is_active=True
                ),
                distinct=True
            )
        ).filter(country_id=country_filter, active=True).order_by("code")  # Pas de video_count__gt=0 comme agencies
    
    context = {
        'videos': videos_page,
        'page_obj': videos_page,
        'countries': countries,
        'cities': cities,
        'selected_country': country_filter,
        'selected_city': city_filter,
        'total_videos': videos_query.count(),
        'has_more': videos_page.has_next(),
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': 'Premium Escort Videos - HD Escort Video Gallery | FuckNRoses',
        'meta_description': f'Watch {videos_query.count()} premium escort videos from verified escorts. HD video gallery with authentic content from escorts worldwide.',
        'meta_keywords': 'escort videos, escort video gallery, premium escort videos, HD escort videos, verified escort videos, escort content',
    }
    
    return render(request, 'video_gallery.html', context)


def video_player(request, video_id):
    """Lecteur vidéo TikTok-style"""
    
    # Vidéo actuelle
    current_video = get_object_or_404(
        UnicornMedia.objects.select_related(
            'profile',
            'profile__location',
            'profile__location__city',
            'profile__location__country'
        ),
        id=video_id,
        media_type='video',
        is_active=True,
        profile__is_active=True
    )
    
    # Queue de vidéos (similaires)
    video_queue = list(UnicornMedia.objects.filter(
        media_type='video',
        is_active=True,
        profile__is_active=True
    ).select_related(
        'profile',
        'profile__location',
        'profile__location__city',
        'profile__location__country'
    ).exclude(id=video_id)[:20])  # Limite à 20 vidéos
    
    # Ajouter la vidéo actuelle au début
    video_queue.insert(0, current_video)
    
    # Convertir en JSON pour JavaScript
    video_queue_json = json.dumps([{
        'id': video.id,
        'video_url': video.supabase_url,
        'duration': float(video.duration) if video.duration else None,
        'likes_count': getattr(video, 'likes_count', 0),
        'profile': {
            'id': video.profile.id,
            'slug': video.profile.slug,
            'escort_name': video.profile.escort_name,
            'age': video.profile.age,
            'city': video.profile.location.city.get_name() if hasattr(video.profile, 'location') and video.profile.location and video.profile.location.city else None,
            'photo': video.profile.media_files.filter(media_type='photo', is_active=True).first().supabase_url if video.profile.media_files.filter(media_type='photo', is_active=True).exists() else None,
            'verified_id': video.profile.verified_id,
            'creator_certified': video.profile.creator_certified,
        }
    } for video in video_queue])
    
    # 🎯 SEO: Générer meta tags dynamiques
    profile = current_video.profile
    city_name = profile.location.city.get_name() if hasattr(profile, 'location') and profile.location and profile.location.city else None
    country_name = profile.location.country.get_name() if hasattr(profile, 'location') and profile.location and profile.location.country else None
    
    # Meta title unique - Limité à 60 caractères
    meta_title = f"{profile.escort_name} - Video | FuckNRoses"
    if city_name:
        meta_title = f"{profile.escort_name} - Video {city_name} | FuckNRoses"
        if len(meta_title) > 60:
            # Raccourcir le nom si nécessaire
            max_name_len = 60 - len(f" - Video {city_name} | FuckNRoses")
            if max_name_len > 0 and len(profile.escort_name) > max_name_len:
                escort_name_short = profile.escort_name[:max_name_len].strip()
                meta_title = f"{escort_name_short} - Video {city_name} | FuckNRoses"
            else:
                meta_title = f"{profile.escort_name} - Video | FuckNRoses"
    
    # Meta description unique avec détails - Minimum 70 caractères, maximum 155
    meta_description = f"Watch exclusive video from {profile.escort_name}"
    if city_name:
        meta_description += f" in {city_name}"
    if country_name:
        meta_description += f", {country_name}"
    if profile.age:
        meta_description += f". {profile.age} years old verified escort"
    else:
        meta_description += ". Verified escort"
    meta_description += " with premium videos, HD photos, and authentic reviews on FuckNRoses."
    
    # S'assurer que la description est entre 70 et 155 caractères
    if len(meta_description) < 70:
        meta_description = f"Watch exclusive video from {profile.escort_name}. Verified escort with premium videos, HD photos, authentic reviews, and secure booking on FuckNRoses."
    if len(meta_description) > 155:
        meta_description = meta_description[:152] + "..."
    
    # Canonical URL
    from main.services.seo_international_service import SEOInternationalService
    from django.utils.translation import get_language
    current_language = get_language() or 'en'
    canonical_url = SEOInternationalService.get_canonical_url(
        request.path
    )
    
    context = {
        'current_video': current_video,
        'video_queue': video_queue,
        'video_queue_json': video_queue_json,
        # 🎯 SEO META TAGS
        'meta_title': meta_title,
        'meta_description': meta_description,
        'canonical_url': canonical_url.replace('https://fucknroses.com', ''),
        'hreflang_tags': SEOInternationalService.get_hreflang_tags(request.path, canonical_url=canonical_url),
    }
    
    return render(request, 'video_player.html', context)


@csrf_exempt
def video_api(request):
    """API pour charger plus de vidéos"""
    
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    # Paramètres (comme agencies)
    page = int(request.GET.get('page', 1))
    offset = int(request.GET.get('offset', 0))
    country_filter = request.GET.get('country')
    city_filter = request.GET.get('city')
    
    # Query
    videos_query = UnicornMedia.objects.filter(
        media_type='video',
        is_active=True,
        profile__is_active=True
    ).select_related(
        'profile',
        'profile__location',
        'profile__location__city',
        'profile__location__country'
    )
    
    # Filtres géographiques (comme agencies)
    if country_filter:
        videos_query = videos_query.filter(
            profile__location__country_id=country_filter
        )
    if city_filter:
        videos_query = videos_query.filter(
            profile__location__city_id=city_filter
        )
    
    # Pagination
    paginator = Paginator(videos_query, 12)
    videos_page = paginator.get_page(page)
    
    # Formater les données
    videos_data = []
    for video in videos_page:
        videos_data.append({
            'id': video.id,
            'video_url': video.supabase_url,
            'duration': float(video.duration) if video.duration else None,
            'likes_count': getattr(video, 'likes_count', 0),
            'profile': {
                'id': video.profile.id,
                'slug': video.profile.slug,
                'escort_name': video.profile.escort_name,
                'age': video.profile.age,
                'city': video.profile.location.city.get_name() if hasattr(video.profile, 'location') and video.profile.location and video.profile.location.city else None,
                'photo': video.profile.media_files.filter(media_type='photo', is_active=True).first().supabase_url if video.profile.media_files.filter(media_type='photo', is_active=True).exists() else None,
                'subscription': {
                    'plan_name': video.profile.subscription.plan_name if hasattr(video.profile, 'subscription') and video.profile.subscription else 'FREE'
                },
            }
        })
    
    return JsonResponse({
        'videos': videos_data,
        'has_more': videos_page.has_next(),
        'total_count': videos_query.count(),
    })


@csrf_exempt
@login_required
def toggle_video_like(request, video_id):
    """Toggle like sur une vidéo"""
    
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        video = get_object_or_404(UnicornMedia, id=video_id, media_type='video')
        
        # Logique de like (à implémenter selon ton modèle)
        # Pour l'instant, simulation
        liked = False  # Récupérer depuis la DB
        likes_count = 0  # Récupérer depuis la DB
        
        return JsonResponse({
            'success': True,
            'liked': liked,
            'likes_count': likes_count,
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)
