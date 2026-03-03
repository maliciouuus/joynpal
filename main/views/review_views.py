from django.shortcuts import render
from django.core.paginator import Paginator
from django.db.models import Q
from ..models import UnicornReview, Country, City

def all_reviews(request):
    """Vue pour afficher tous les avis"""
    # Filtres
    selected_country = request.GET.get('country')
    selected_city = request.GET.get('city')
    selected_rating = request.GET.get('rating')
    selected_date = request.GET.get('date')
    
    # Base query - Utilise UnicornReview
    reviews = UnicornReview.objects.filter(
        is_hidden=False,
        profile__is_active=True
    ).select_related(
        'profile',
        'profile__user',
        'profile__location__city',
        'profile__location__city__country',
        'reviewer'
    ).prefetch_related(
        'profile__media_files'
    )
    
    # Appliquer les filtres
    if selected_country:
        reviews = reviews.filter(profile__location__city__country_id=selected_country)
    
    if selected_city:
        reviews = reviews.filter(profile__location__city_id=selected_city)
    
    if selected_rating:
        reviews = reviews.filter(rating=selected_rating)
    
    if selected_date:
        from django.utils import timezone
        from datetime import timedelta
        now = timezone.now()
        
        if selected_date == 'week':
            reviews = reviews.filter(created_at__gte=now - timedelta(days=7))
        elif selected_date == 'month':
            reviews = reviews.filter(created_at__gte=now - timedelta(days=30))
        elif selected_date == '3months':
            reviews = reviews.filter(created_at__gte=now - timedelta(days=90))
        elif selected_date == '6months':
            reviews = reviews.filter(created_at__gte=now - timedelta(days=180))
        elif selected_date == 'year':
            reviews = reviews.filter(created_at__gte=now - timedelta(days=365))
    
    reviews = reviews.order_by('-created_at')
    
    # Récupérer tous les pays actifs
    countries = Country.objects.filter(active=True).order_by('-priority', 'code')
    
    # Récupérer les villes si un pays est sélectionné
    cities = []
    if selected_country:
        cities = City.objects.filter(
            country_id=selected_country,
            active=True
        ).order_by('code')
    
    # Choices pour les ratings
    rating_choices = [
        (5, '5 ★★★★★'),
        (4, '4 ★★★★'),
        (3, '3 ★★★'),
        (2, '2 ★★'),
        (1, '1 ★'),
    ]

    # Pagination - 20 avis par page
    paginator = Paginator(reviews, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'reviews': page_obj,
        'page_obj': page_obj,
        'countries': countries,
        'cities': cities,
        'selected_country': selected_country,
        'selected_city': selected_city,
        'selected_rating': selected_rating,
        'selected_date': selected_date,
        'rating_choices': rating_choices,
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': 'Escort Reviews - Verified Client Reviews & Ratings | FuckNRoses',
        'meta_description': f'Read {paginator.count} authentic escort reviews from verified clients. Real ratings, detailed feedback, honest experiences. Trusted reviews for Israel, France, Russia, and worldwide.',
        'meta_keywords': 'escort reviews, escort ratings, client reviews, verified reviews, escort feedback, escort testimonials',
    }

    return render(request, 'reviews.html', context)