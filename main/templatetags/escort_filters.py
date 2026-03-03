from django import template
from django.urls import reverse
from django.utils.text import slugify

register = template.Library()


@register.filter
def filter_by_city(escorts_list, city_name):
    """
    Filtre une liste d'escorts par ville et retourne la liste filtrée
    """
    return [
        escort
        for escort in escorts_list
        if escort.get("profile")
        and escort["profile"].city
        and escort["profile"].city.name == city_name
    ]


@register.filter
def stars(rating):
    """
    Génère une chaîne d'étoiles pleines et vides en fonction de la note
    """
    full_stars = "★" * int(rating)
    empty_stars = "☆" * (5 - int(rating))
    return full_stars + empty_stars


@register.filter
def get_item(dictionary, key):
    """Get an item from a dictionary using bracket notation in templates"""
    if dictionary is None:
        return None
    return dictionary.get(key)


@register.filter
def split(value, delimiter=','):
    """Split a string by delimiter"""
    return value.split(delimiter)


@register.simple_tag
def category_url(category, country=None, city=None, district=None):
    """
    Génère une URL hiérarchique pour une catégorie d'escorts
    
    Usage:
    {% category_url 'girls' %}                           → /girls/
    {% category_url 'girls' country='France' %}          → /girls/france/
    {% category_url 'girls' country='France' city='Paris' %} → /girls/france/paris/
    """
    
    if district and city and country:
        url_name = f'main:{category}_district'
        country_slug = country.get_slug() if hasattr(country, 'get_slug') else slugify(str(country))
        city_slug = city.get_slug() if hasattr(city, 'get_slug') else slugify(str(city))
        return reverse(url_name, kwargs={
            'country_name': country_slug,
            'city_name': city_slug,
            'district_slug': district.slug if hasattr(district, 'slug') else slugify(str(district))
        })
    elif city and country:
        url_name = f'main:{category}_city'
        country_slug = country.get_slug() if hasattr(country, 'get_slug') else slugify(str(country))
        city_slug = city.get_slug() if hasattr(city, 'get_slug') else slugify(str(city))
        return reverse(url_name, kwargs={
            'country_name': country_slug,
            'city_name': city_slug
        })
    elif country:
        url_name = f'main:{category}_country'
        country_slug = country.get_slug() if hasattr(country, 'get_slug') else slugify(str(country))
        return reverse(url_name, kwargs={
            'country_name': country_slug
        })
    else:
        url_name = f'main:{category}_list'
        return reverse(url_name)

@register.simple_tag
def category_country_url(category, country):
    """Génère l'URL pour une catégorie dans un pays"""
    # Utiliser le slug du pays pour une URL propre
    country_slug = country.get_slug() if hasattr(country, 'get_slug') else slugify(str(country))
    return reverse(f'main:{category}_country', kwargs={
        'country_name': country_slug
    })

@register.simple_tag
def category_city_url(category, country, city):
    """Génère l'URL pour une catégorie dans une ville"""
    return reverse(f'main:{category}_city', kwargs={
        'country_name': slugify(country.name if hasattr(country, 'name') else country),
        'city_name': slugify(city.name if hasattr(city, 'name') else city)
    })

@register.simple_tag
def category_district_url(category, country, city, district):
    """Génère l'URL pour une catégorie dans un district"""
    return reverse(f'{category}_district', kwargs={
        'country_name': slugify(country.name if hasattr(country, 'name') else country),
        'city_name': slugify(city.name if hasattr(city, 'name') else city),
        'district_slug': district.slug if hasattr(district, 'slug') else slugify(district.name if hasattr(district, 'name') else district)
    })

@register.filter
def get_category_name(category):
    """Retourne le nom affiché de la catégorie"""
    category_names = {
        'girls': 'Girls',
        'boys': 'Boys', 
        'trans': 'Trans',
        'pornstars': 'Pornstars',
    }
    return category_names.get(category, category.title())

@register.filter
def get_category_icon(category):
    """Retourne l'icône de la catégorie"""
    category_icons = {
        'girls': '👩',
        'boys': '👨',
        'trans': '🏳️‍⚧️',
        'pornstars': '⭐',
    }
    return category_icons.get(category, '👤')

@register.filter
def get_section_status(escort, section_name):
    """Retourne le statut d'une section donnée"""
    field_name = f"{section_name}_section_status"
    return getattr(escort, field_name, "not_started")

@register.simple_tag(takes_context=True)
def current_filters_url(context, **kwargs):
    """
    Génère une URL en conservant les filtres actuels et en ajoutant/modifiant les paramètres donnés
    
    Usage:
    {% current_filters_url country='france' %}
    {% current_filters_url city='paris' %}
    """
    request = context['request']
    current_params = request.GET.copy()
    
    # Ajouter/modifier les nouveaux paramètres
    for key, value in kwargs.items():
        if value:
            current_params[key] = value
        elif key in current_params:
            del current_params[key]
    
    # Construire l'URL avec les paramètres
    base_url = request.path
    if current_params:
        return f"{base_url}?{current_params.urlencode()}"
    return base_url


@register.filter
def in_list(value, list_param):
    """
    Vérifie si une valeur est dans une liste
    Usage: {% if value|in_list:list_param %}
    """
    if not list_param:
        return False
    if hasattr(list_param, '__iter__') and not isinstance(list_param, str):
        return value in list_param
    return False


@register.simple_tag(takes_context=True)
def get_list_param(context, param_name):
    """
    Récupère une liste de paramètres GET
    Usage: {% get_list_param 'languages' as selected_languages %}
    """
    request = context.get('request')
    if request:
        return request.GET.getlist(param_name)
    return []
