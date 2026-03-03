"""
Advanced Search Views
Recherche avancée avec autocomplete
"""
from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.utils.translation import get_language

from main.models import UnicornEscortProfile, Country, City


def autocomplete_search(request):
    """
    API d'autocomplete pour la recherche
    Retourne les suggestions pendant la saisie
    """
    query = request.GET.get('q', '').strip()
    
    if len(query) < 2:
        return JsonResponse({'results': []})
    
    # Rechercher dans les profils actifs
    profiles = UnicornEscortProfile.objects.filter(
        Q(escort_name__icontains=query) |
        Q(location__city__translations__icontains=query) |
        Q(ethnicity__icontains=query) |
        Q(nationality__icontains=query),
        is_active=True,
        moderation_status='ACTIVE'
    ).select_related(
        'location',
        'location__city',
        'location__country'
    ).prefetch_related(
        'media_files'
    )[:8]  # Limite à 8 suggestions
    
    results = []
    for profile in profiles:
        # Récupérer la première photo
        first_photo = profile.media_files.filter(
            media_type='photo',
            is_active=True
        ).first()
        
        # Récupérer la localisation
        location_text = ""
        if hasattr(profile, 'location') and profile.location:
            if profile.location.city:
                location_text = f"{profile.location.city.get_name()}"
                if profile.location.country:
                    location_text += f", {profile.location.country.get_name()}"
        
        results.append({
            'name': profile.escort_name,
            'url': f'/escort/{profile.slug}/',
            'photo': first_photo.supabase_url if first_photo else None,
            'meta': f"{profile.age} • {location_text}" if location_text else f"{profile.age} years old"
        })
    
    return JsonResponse({'results': results})


def advanced_search(request):
    """
    Page de résultats de recherche avancée
    """
    query = request.GET.get('q', '').strip()
    
    if not query:
        return render(request, 'search/search_results.html', {
            'query': '',
            'escorts': [],
            'page_obj': None,
            'total_results': 0,
        })
    
    # Recherche multi-critères
    escorts = UnicornEscortProfile.objects.filter(
        Q(escort_name__icontains=query) |
        Q(location__city__translations__icontains=query) |
        Q(location__country__translations__icontains=query) |
        Q(ethnicity__icontains=query) |
        Q(nationality__icontains=query) |
        Q(hair_color__icontains=query) |
        Q(body_type__icontains=query),
        is_active=True,
        moderation_status='ACTIVE'
    ).select_related(
        'user',
        'location',
        'location__city',
        'location__country',
        'subscription'
    ).prefetch_related(
        'media_files'
    ).distinct()
    
    # Filtres additionnels (réutiliser la fonction apply_filters)
    from .escort_category_views import apply_filters
    escorts = apply_filters(escorts, request)
    
    # Pagination
    total_results = escorts.count()
    paginator = Paginator(escorts, 24)
    page_number = request.GET.get('page')
    escorts_page = paginator.get_page(page_number)
    
    # Récupérer les pays pour la sidebar
    countries = Country.objects.annotate(
        escort_count=Count(
            'unicornlocation__profile',
            filter=Q(
                unicornlocation__profile__is_active=True
            )
        )
    ).filter(active=True).order_by('code')
    
    return render(request, 'search/search_results.html', {
        'query': query,
        'escorts': escorts_page,
        'page_obj': escorts_page,
        'total_results': total_results,
        'countries': countries,
        'cities': [],
    })

