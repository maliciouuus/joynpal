"""
🗺️ SITEMAPS - SEO OPTIMIZED
Generate dynamic sitemaps for all content
"""
from datetime import timedelta

from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.db.models import Max, Q
from django.urls import reverse
from django.utils import timezone

from .models import UnicornEscortProfile, Country, City, District, AgencyProfile

# Configuration du domaine pour les sitemaps
SITEMAP_PROTOCOL = getattr(settings, 'PROTOCOL', 'https')
SITEMAP_DOMAIN = getattr(settings, 'SITE_DOMAIN', 'fucknroses.com')

# Forcer fucknroses.com même en développement
if SITEMAP_DOMAIN == 'localhost:8000' or 'localhost' in SITEMAP_DOMAIN:
    SITEMAP_DOMAIN = 'fucknroses.com'
    SITEMAP_PROTOCOL = 'https'


def _normalize_language_code(code: str) -> str:
    return (code or '').split('-')[0]


DEFAULT_LANGUAGE = _normalize_language_code(getattr(settings, 'LANGUAGE_CODE', 'en'))
LANGUAGE_PREFIXES = sorted({
    _normalize_language_code(code)
    for code, _ in getattr(settings, 'LANGUAGES', [])
    if _normalize_language_code(code) and _normalize_language_code(code) != DEFAULT_LANGUAGE
})


_LASTMOD_CACHE = {
    'city': {},
    'country': {},
    'timestamp': None,
}


def _compute_lastmod_maps():
    city_map = {}
    country_map = {}
    escort_qs = UnicornEscortProfile.objects.filter(
        is_active=True,
        moderation_status='ACTIVE',
        location__city__isnull=False,
        location__country__isnull=False,
    ).values(
        'location__city_id',
        'location__country_id',
    ).annotate(
        lastmod=Max('updated_at')
    )
    
    for entry in escort_qs:
        city_id = entry['location__city_id']
        country_id = entry['location__country_id']
        lastmod = entry['lastmod']
        if city_id and lastmod:
            existing = city_map.get(city_id)
            city_map[city_id] = max(existing, lastmod) if existing else lastmod
        if country_id and lastmod:
            existing = country_map.get(country_id)
            country_map[country_id] = max(existing, lastmod) if existing else lastmod
    return city_map, country_map


def get_lastmod_maps():
    now = timezone.now()
    needs_refresh = (
        not _LASTMOD_CACHE['timestamp'] or
        now - _LASTMOD_CACHE['timestamp'] > timedelta(minutes=15)
    )
    if needs_refresh:
        city_map, country_map = _compute_lastmod_maps()
        _LASTMOD_CACHE['city'] = city_map
        _LASTMOD_CACHE['country'] = country_map
        _LASTMOD_CACHE['timestamp'] = now
    return _LASTMOD_CACHE['city'], _LASTMOD_CACHE['country']


class EscortSitemap(Sitemap):
    """Sitemap for escort profiles - MIGRÉ vers UnicornEscortProfile"""
    changefreq = "daily"
    priority = 0.9
    protocol = SITEMAP_PROTOCOL
    
    def items(self):
        return UnicornEscortProfile.objects.filter(
            is_active=True,
            slug__isnull=False
        ).exclude(slug='').select_related('location', 'location__city', 'location__country')
    
    def lastmod(self, obj):
        return obj.updated_at
    
    def location(self, obj):
        # Use SEO-friendly slug
        return f'/escort/{obj.slug}/'


class CitySitemap(Sitemap):
    """Sitemap for city pages"""
    changefreq = "weekly"
    priority = 0.7
    protocol = SITEMAP_PROTOCOL
    
    def __init__(self):
        self.city_lastmods, _ = get_lastmod_maps()
        self.latest_lastmod = max(self.city_lastmods.values(), default=None)
    
    def items(self):
        return City.objects.filter(active=True).select_related('country').order_by('code')
    
    def location(self, obj):
        country_slug = obj.country.get_slug() if obj.country else 'unknown'
        city_slug = obj.get_slug()
        return f'/escorts/{country_slug}/{city_slug}/'
    
    def lastmod(self, obj):
        return self.city_lastmods.get(obj.id)


class CountrySitemap(Sitemap):
    """Sitemap for country pages"""
    changefreq = "weekly"
    priority = 0.6
    protocol = SITEMAP_PROTOCOL
    
    def __init__(self):
        _, self.country_lastmods = get_lastmod_maps()
        self.latest_lastmod = max(self.country_lastmods.values(), default=None)
    
    def items(self):
        return Country.objects.filter(active=True).order_by('code')
    
    def location(self, obj):
        return f'/escorts/{obj.get_slug()}/'
    
    def lastmod(self, obj):
        return self.country_lastmods.get(obj.id)


class AgencySitemap(Sitemap):
    """Sitemap for agency profiles"""
    changefreq = "weekly"
    priority = 0.8
    protocol = SITEMAP_PROTOCOL
    
    def items(self):
        return AgencyProfile.objects.filter(
            is_verified=True,
            status='approved',
            user_profile__is_active=True
        ).exclude(slug='').order_by('slug')
    
    def lastmod(self, obj):
        return obj.updated_at
    
    def location(self, obj):
        return f'/agencies/{obj.slug}/'


class CategorySitemap(Sitemap):
    """Sitemap for category pages (girls, boys, trans, pornstars)"""
    changefreq = "daily"
    priority = 0.8
    protocol = SITEMAP_PROTOCOL
    
    categories = ['girls', 'boys', 'trans', 'pornstars']
    
    def items(self):
        return self.categories
    
    def location(self, obj):
        return f'/escorts/{obj}/'


class CategoryCountrySitemap(Sitemap):
    """Sitemap for category + country combinations"""
    changefreq = "daily"
    priority = 0.85
    protocol = SITEMAP_PROTOCOL
    
    def __init__(self):
        _, self.country_lastmods = get_lastmod_maps()
        self.latest_lastmod = max(self.country_lastmods.values(), default=None)
    
    def items(self):
        # Generate all category x country combinations
        categories = ['girls', 'boys', 'trans', 'pornstars']
        countries = Country.objects.filter(active=True).order_by('code')
        
        combinations = []
        for category in categories:
            for country in countries:
                combinations.append({
                    'category': category,
                    'country': country,
                })
        return combinations
    
    def location(self, obj):
        return f"/escorts/{obj['category']}/{obj['country'].get_slug()}/"
    
    def lastmod(self, obj):
        return self.country_lastmods.get(obj['country'].id)


class CategoryCitySitemap(Sitemap):
    """Sitemap for category + city combinations"""
    changefreq = "daily"
    priority = 0.9
    protocol = SITEMAP_PROTOCOL
    
    def __init__(self):
        self.city_lastmods, _ = get_lastmod_maps()
        self.latest_lastmod = max(self.city_lastmods.values(), default=None)
    
    def items(self):
        # Generate all category x city combinations
        categories = ['girls', 'boys', 'trans', 'pornstars']
        cities = City.objects.filter(active=True).select_related('country').order_by('code')
        
        combinations = []
        for category in categories:
            for city in cities:
                combinations.append({
                    'category': category,
                    'city': city,
                })
        return combinations
    
    def location(self, obj):
        country_slug = obj['city'].country.get_slug()
        city_slug = obj['city'].get_slug()
        return f"/escorts/{obj['category']}/{country_slug}/{city_slug}/"
    
    def lastmod(self, obj):
        return self.city_lastmods.get(obj['city'].id)


class DistrictSitemap(Sitemap):
    """Sitemap for district pages"""
    changefreq = "weekly"
    priority = 0.75
    protocol = SITEMAP_PROTOCOL
    
    def items(self):
        return District.objects.filter(active=True).select_related('city', 'city__country').order_by('city__code', 'code')
    
    def location(self, obj):
        country_slug = obj.city.country.get_slug()
        city_slug = obj.city.get_slug()
        district_code = obj.code
        return f'/escorts/{country_slug}/{city_slug}/{district_code}/'


class StaticPagesSitemap(Sitemap):
    """Sitemap for static pages"""
    changefreq = "monthly"
    priority = 0.5
    protocol = SITEMAP_PROTOCOL
    
    def items(self):
        return [
            'index',
            'agencies',
            'all_reviews',
            'faq',
            'terms_of_service',
            'privacy_policy',
        ]
    
    def location(self, item):
        return reverse(f'main:{item}')


class LocalizedCitySitemap(CitySitemap):
    """Sitemap for localized city pages (/fr/, /he/, etc.)"""
    def __init__(self):
        super().__init__()
    
    def items(self):
        base_items = super().items()
        return [
            {
                'language': language,
                'city': city,
            }
            for language in LANGUAGE_PREFIXES
            for city in base_items
        ]
    
    def location(self, obj):
        base_path = super().location(obj['city'])
        return f"/{obj['language']}{base_path}"
    
    def lastmod(self, obj):
        return super().lastmod(obj['city'])


class LocalizedCategoryCitySitemap(CategoryCitySitemap):
    """Sitemap for localized category + city pages"""
    def __init__(self):
        super().__init__()
    
    def items(self):
        base_items = super().items()
        return [
            {
                'language': language,
                'category': item['category'],
                'city': item['city'],
            }
            for language in LANGUAGE_PREFIXES
            for item in base_items
        ]
    
    def location(self, obj):
        base_path = super().location({'category': obj['category'], 'city': obj['city']})
        return f"/{obj['language']}{base_path}"
    
    def lastmod(self, obj):
        return super().lastmod({'city': obj['city']})


class LocalizedDistrictSitemap(DistrictSitemap):
    """Sitemap for localized district pages (/fr/, /he/, etc.)"""
    def __init__(self):
        super().__init__()
    
    def items(self):
        base_items = super().items()
        return [
            {
                'language': language,
                'district': district,
            }
            for language in LANGUAGE_PREFIXES
            for district in base_items
        ]
    
    def location(self, obj):
        base_path = super().location(obj['district'])
        return f"/{obj['language']}{base_path}"


# Dictionary of all sitemaps
sitemaps = {
    'escorts': EscortSitemap,
    'cities': CitySitemap,
    'countries': CountrySitemap,
    'districts': DistrictSitemap,
    'agencies': AgencySitemap,
    'categories': CategorySitemap,
    'category_countries': CategoryCountrySitemap,
    'category_cities': CategoryCitySitemap,
    'static': StaticPagesSitemap,
}

if LANGUAGE_PREFIXES:
    sitemaps['cities_localized'] = LocalizedCitySitemap
    sitemaps['category_cities_localized'] = LocalizedCategoryCitySitemap
    sitemaps['districts_localized'] = LocalizedDistrictSitemap

