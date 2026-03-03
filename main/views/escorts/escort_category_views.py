from django.shortcuts import render
from django.db.models import Q, Count, Avg
from django.core.paginator import Paginator

from main.models import UnicornEscortProfile, Country, City
from main.models.unicorn.media import UnicornMedia
from main.forms.escort_filter_form import UnicornEscortFilterForm

def apply_filters(queryset, request):
    """Apply filters to escort queryset"""
    # Age filter
    age_min = request.GET.get('age_min')
    age_max = request.GET.get('age_max')
    if age_min:
        queryset = queryset.filter(age__gte=int(age_min))
    if age_max:
        queryset = queryset.filter(age__lte=int(age_max))
    
    # Ethnicity filter
    ethnicity = request.GET.get('ethnicity')
    if ethnicity:
        queryset = queryset.filter(ethnicity=ethnicity)
    
    # Hair color filter
    hair_color = request.GET.get('hair_color')
    if hair_color:
        queryset = queryset.filter(hair_color=hair_color)
    
    # Body type filter
    body_type = request.GET.get('body_type')
    if body_type:
        queryset = queryset.filter(body_type=body_type)
    
    # Verified only filter
    if request.GET.get('verified'):
        queryset = queryset.filter(verified_id=True)
    
    # With photos filter
    if request.GET.get('with_photos'):
        queryset = queryset.filter(
            media_files__media_type='photo',
            media_files__is_active=True
        ).distinct()
    
    # With videos filter
    if request.GET.get('with_videos'):
        queryset = queryset.filter(
            media_files__media_type='video',
            media_files__is_active=True
        ).distinct()
    
    return queryset

def list_escorts(request):
    """Liste générale des escorts - UNICORN SYSTEM"""
    from django.db.models import Case, When, Value, IntegerField, Q
    
    escorts = UnicornEscortProfile.objects.filter(
        is_active=True,
        moderation_status='ACTIVE'
    ).select_related(
        'user',
        'location',
        'location__city',
        'location__country',
        'subscription',
        'subscription__plan'
    ).prefetch_related(
        'media_files'
    ).annotate(
        # ✨ Priority sorting - VIP/PREMIUM first
        plan_priority=Case(
            When(subscription__plan__plan_type='VIP', then=Value(1)),
            When(subscription__plan__plan_type='ULTRA', then=Value(2)),
            When(subscription__plan__plan_type='PREMIUM', then=Value(3)),
            When(subscription__plan__plan_type='BASIC', then=Value(4)),
            default=Value(5),  # FREE (plan=NULL)
            output_field=IntegerField()
        )
    ).order_by('plan_priority', '-created_at')  # VIP first, then newest
    
    # Apply filters
    escorts = apply_filters(escorts, request)
    
    # Get all countries with escort count
    countries = Country.objects.annotate(
        escort_count=Count(
            'unicornlocation__profile',
            filter=Q(
                unicornlocation__profile__is_active=True,
                unicornlocation__profile__moderation_status='ACTIVE'
            )
        )
    ).filter(active=True).order_by('code')
    
    # Pagination
    total_escorts = escorts.count()
    paginator = Paginator(escorts, 24)  # 24 escorts per page
    page_number = request.GET.get('page')
    escorts_page = paginator.get_page(page_number)
    
    # Filter form
    filter_form = UnicornEscortFilterForm(request.GET)
    
    return render(request, 'escorts_grid.html', {
        'escorts': escorts_page,
        'page_obj': escorts_page,
        'title': 'All Escorts',
        'countries': countries,
        'cities': [],
        'total_escorts': total_escorts,
        'current_category': None,
        'filter_form': filter_form,
    })

def girls_list(request):
    """Liste des escorts féminines - UNICORN SYSTEM"""
    from django.db.models import Case, When, Value, IntegerField, Q
    
    escorts = UnicornEscortProfile.objects.filter(
        is_active=True,
        moderation_status='ACTIVE',
        gender='female'
    ).select_related(
        'user',
        'location',
        'location__city',
        'location__country',
        'subscription',
        'subscription__plan'
    ).prefetch_related(
        'media_files'
    ).annotate(
        plan_priority=Case(
            When(subscription__plan__plan_type='VIP', then=Value(1)),
            When(subscription__plan__plan_type='ULTRA', then=Value(2)),
            When(subscription__plan__plan_type='PREMIUM', then=Value(3)),
            When(subscription__plan__plan_type='BASIC', then=Value(4)),
            default=Value(5),  # FREE (plan=NULL)
            output_field=IntegerField()
        )
    ).order_by('plan_priority', '-created_at')
    
    # Apply filters
    escorts = apply_filters(escorts, request)
    
    # Get all countries with escort count
    countries = Country.objects.annotate(
        escort_count=Count(
            'unicornlocation__profile',
            filter=Q(
                unicornlocation__profile__is_active=True,
                unicornlocation__profile__moderation_status='ACTIVE',
                unicornlocation__profile__gender='female'
            )
        )
    ).filter(active=True).order_by('code')
    
    # Pagination
    total_escorts = escorts.count()
    paginator = Paginator(escorts, 24)
    page_number = request.GET.get('page')
    escorts_page = paginator.get_page(page_number)
    
    # Filter form
    filter_form = UnicornEscortFilterForm(request.GET)
    
    # 🎯 SEO: Titre limité à 60 caractères
    meta_title = f'Female Escorts - {total_escorts} Verified | FuckNRoses'
    if len(meta_title) > 60:
        meta_title = f'Female Escorts - Verified | FuckNRoses'
    
    return render(request, 'escorts_grid.html', {
        'escorts': escorts_page,
        'page_obj': escorts_page,
        'category': 'girls',
        'current_category': 'girls',
        'countries': countries,
        'cities': [],
        'total_escorts': total_escorts,
        'filter_form': filter_form,
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': meta_title,
        'meta_description': f'Browse {total_escorts} verified female escorts worldwide. Premium girls escort directory with HD photos, verified reviews, and secure booking. Find verified female escorts in Israel, France, Russia, and 50+ countries on FuckNRoses.',
        'meta_keywords': 'female escorts, girls escorts, verified female escorts, escort girls, premium female escorts, escort directory',
    })

def boys_list(request):
    """Liste des escorts masculins - UNICORN SYSTEM"""
    from django.db.models import Case, When, Value, IntegerField, Q
    
    escorts = UnicornEscortProfile.objects.filter(
        is_active=True,
        moderation_status='ACTIVE',
        gender='male'
    ).select_related(
        'user',
        'location',
        'location__city',
        'location__country',
        'subscription',
        'subscription__plan'
    ).prefetch_related(
        'media_files'
    ).annotate(
        plan_priority=Case(
            When(subscription__plan__plan_type='VIP', then=Value(1)),
            When(subscription__plan__plan_type='ULTRA', then=Value(2)),
            When(subscription__plan__plan_type='PREMIUM', then=Value(3)),
            When(subscription__plan__plan_type='BASIC', then=Value(4)),
            default=Value(5),  # FREE (plan=NULL)
            output_field=IntegerField()
        )
    ).order_by('plan_priority', '-created_at')
    
    # Apply filters
    escorts = apply_filters(escorts, request)
    
    # Get all countries with escort count
    countries = Country.objects.annotate(
        escort_count=Count(
            'unicornlocation__profile',
            filter=Q(
                unicornlocation__profile__is_active=True,
                unicornlocation__profile__moderation_status='ACTIVE',
                unicornlocation__profile__gender='male'
            )
        )
    ).filter(active=True).order_by('code')
    
    # Pagination
    total_escorts = escorts.count()
    paginator = Paginator(escorts, 24)
    page_number = request.GET.get('page')
    escorts_page = paginator.get_page(page_number)
    
    # Filter form
    filter_form = UnicornEscortFilterForm(request.GET)
    
    # 🎯 SEO: Titre limité à 60 caractères
    meta_title = f'Male Escorts - {total_escorts} Verified | FuckNRoses'
    if len(meta_title) > 60:
        meta_title = f'Male Escorts - Verified | FuckNRoses'
    
    return render(request, 'escorts_grid.html', {
        'escorts': escorts_page,
        'page_obj': escorts_page,
        'category': 'boys',
        'current_category': 'boys',
        'countries': countries,
        'cities': [],
        'total_escorts': total_escorts,
        'filter_form': filter_form,
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': meta_title,
        'meta_description': f'Browse {total_escorts} verified male escorts worldwide. Premium boys escort directory with HD photos, verified reviews, and secure booking. Find verified male escorts in Israel, France, Russia, and 50+ countries on FuckNRoses.',
        'meta_keywords': 'male escorts, boys escorts, verified male escorts, escort boys, premium male escorts, male escort directory',
    })

def trans_list(request):
    """Liste des escorts trans - UNICORN SYSTEM"""
    from django.db.models import Case, When, Value, IntegerField, Q
    
    escorts = UnicornEscortProfile.objects.filter(
        is_active=True,
        moderation_status='ACTIVE',
        gender='transsexual'
    ).select_related(
        'user',
        'location',
        'location__city',
        'location__country',
        'subscription',
        'subscription__plan'
    ).prefetch_related(
        'media_files'
    ).annotate(
        plan_priority=Case(
            When(subscription__plan__plan_type='VIP', then=Value(1)),
            When(subscription__plan__plan_type='ULTRA', then=Value(2)),
            When(subscription__plan__plan_type='PREMIUM', then=Value(3)),
            When(subscription__plan__plan_type='BASIC', then=Value(4)),
            default=Value(5),  # FREE (plan=NULL)
            output_field=IntegerField()
        )
    ).order_by('plan_priority', '-created_at')
    
    # Apply filters
    escorts = apply_filters(escorts, request)
    
    # Get all countries with escort count
    countries = Country.objects.annotate(
        escort_count=Count(
            'unicornlocation__profile',
            filter=Q(
                unicornlocation__profile__is_active=True,
                unicornlocation__profile__moderation_status='ACTIVE',
                unicornlocation__profile__gender='transsexual'
            )
        )
    ).filter(active=True).order_by('code')
    
    # Pagination
    total_escorts = escorts.count()
    paginator = Paginator(escorts, 24)
    page_number = request.GET.get('page')
    escorts_page = paginator.get_page(page_number)
    
    # Filter form
    filter_form = UnicornEscortFilterForm(request.GET)
    
    # 🎯 SEO: Titre limité à 60 caractères
    meta_title = f'Trans Escorts - {total_escorts} Verified | FuckNRoses'
    if len(meta_title) > 60:
        meta_title = f'Trans Escorts - Verified | FuckNRoses'
    
    return render(request, 'escorts_grid.html', {
        'escorts': escorts_page,
        'page_obj': escorts_page,
        'category': 'trans',
        'current_category': 'trans',
        'countries': countries,
        'cities': [],
        'total_escorts': total_escorts,
        'filter_form': filter_form,
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': meta_title,
        'meta_description': f'Browse {total_escorts} verified trans escorts worldwide. Premium transgender escort directory with HD photos, verified reviews, and secure booking. Find verified trans escorts in Israel, France, Russia, and 50+ countries on FuckNRoses.',
        'meta_keywords': 'trans escorts, transgender escorts, verified trans escorts, trans escort directory, premium trans escorts, trans escort services',
    })

def pornstars_list(request):
    """Liste des creators certifiés - UNICORN SYSTEM"""
    from django.db.models import Case, When, Value, IntegerField, Q
    
    escorts = UnicornEscortProfile.objects.filter(
        is_active=True,
        moderation_status='ACTIVE',
        creator_certified=True
    ).select_related(
        'user',
        'location',
        'location__city',
        'location__country',
        'subscription',
        'subscription__plan'
    ).prefetch_related(
        'media_files'
    ).annotate(
        plan_priority=Case(
            When(subscription__plan__plan_type='VIP', then=Value(1)),
            When(subscription__plan__plan_type='ULTRA', then=Value(2)),
            When(subscription__plan__plan_type='PREMIUM', then=Value(3)),
            When(subscription__plan__plan_type='BASIC', then=Value(4)),
            default=Value(5),  # FREE (plan=NULL)
            output_field=IntegerField()
        )
    ).order_by('plan_priority', '-created_at')
    
    # Apply filters
    escorts = apply_filters(escorts, request)
    
    # Get all countries with escort count
    countries = Country.objects.annotate(
        escort_count=Count(
            'unicornlocation__profile',
            filter=Q(
                unicornlocation__profile__is_active=True,
                unicornlocation__profile__moderation_status='ACTIVE',
                unicornlocation__profile__creator_certified=True
            )
        )
    ).filter(active=True).order_by('code')
    
    # Pagination
    total_escorts = escorts.count()
    paginator = Paginator(escorts, 24)
    page_number = request.GET.get('page')
    escorts_page = paginator.get_page(page_number)
    
    # Filter form
    filter_form = UnicornEscortFilterForm(request.GET)
    
    return render(request, 'escorts_grid.html', {
        'escorts': escorts_page,
        'page_obj': escorts_page,
        'category': 'creators',
        'current_category': 'creators',
        'countries': countries,
        'cities': [],
        'total_escorts': total_escorts,
        'filter_form': filter_form,
    })

