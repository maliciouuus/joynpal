from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from main.models import AgencyProfile, Country, City

def agencies_list(request):
    """Vue pour lister les agences"""
    agencies = AgencyProfile.objects.filter(
        is_verified=True,
        user_profile__is_active=True
    ).select_related(
        'user_profile',
        'country',
        'city'
    )

    # Filtres
    country_filter = request.GET.get("country")
    city_filter = request.GET.get("city")

    if country_filter:
        agencies = agencies.filter(country_id=country_filter)
    if city_filter:
        agencies = agencies.filter(city_id=city_filter)

    # Pagination - 20 agences par page
    paginator = Paginator(agencies, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    # Récupérer tous les pays pour les filtres
    countries = Country.objects.filter(active=True).order_by("code")

    # Récupérer les villes du pays sélectionné
    cities = []
    if country_filter:
        cities = City.objects.filter(country_id=country_filter, active=True).order_by("code")

    context = {
        "agencies": page_obj,
        "page_obj": page_obj,
        "countries": countries,
        "cities": cities,
        "selected_country": country_filter,
        "selected_city": city_filter,
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': 'Elite Escort Agencies - Verified Escort Agencies Worldwide | FuckNRoses',
        'meta_description': f'Browse {paginator.count} verified elite escort agencies worldwide. Premium escort agencies with verified escorts, HD photos, and secure booking. Find trusted escort agencies in Israel, France, Russia, and 50+ countries on FuckNRoses.',
        'meta_keywords': 'escort agencies, elite escort agencies, verified escort agencies, escort agency directory, premium escort agencies, escort management',
    }

    return render(request, "agencies.html", context)

def agency_detail(request, slug):
    """Page de détail d'une agence"""
    agency = get_object_or_404(
        AgencyProfile.objects.select_related('user_profile', 'country', 'city'),
        slug=slug,
        is_verified=True,
        user_profile__is_active=True
    )

    # Récupérer les escorts de cette agence (Unicorn)
    escorts_qs = (
        agency.unicorn_profiles.filter(
            is_active=True,
            is_banned=False,
            deleted_at__isnull=True
        )
        .select_related(
            'location__country',
            'location__city',
            'subscription__plan'
        )
        .prefetch_related('media_files')
        .order_by('-created_at')
    )

    escorts = list(escorts_qs)

    context = {
        "agency": agency,
        "escorts": escorts,
        "escorts_count": len(escorts),
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': f'{agency.agency_name} - Premium Escort Agency | FuckNRoses',
        'meta_description': f'Discover {agency.agency_name} - verified escort agency with {len(escorts)} premium escorts. View profiles, photos, and services. Elite agency on FuckNRoses.',
        'meta_keywords': f'{agency.agency_name}, escort agency, verified agency, premium escorts, elite agency',
    }

    return render(request, "agency_detail.html", context)