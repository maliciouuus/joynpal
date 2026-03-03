"""
Template tags pour générer des URLs dynamiques selon la catégorie
"""
from django import template
from django.urls import reverse

register = template.Library()


@register.simple_tag
def category_url(url_type, category=None, **kwargs):
    """
    Génère une URL en fonction de la catégorie.
    
    Args:
        url_type: Type d'URL ('list', 'country', 'city', 'district')
        category: Catégorie ('girls', 'boys', 'trans', 'pornstars') ou None
        **kwargs: Paramètres de l'URL (country_name, city_name, district_slug)
    
    Returns:
        URL générée
    
    Exemples:
        {% category_url 'country' category='girls' country_name='israel' %}
        -> /escorts/girls/israel/
        
        {% category_url 'country' country_name='israel' %}
        -> /escorts/israel/
    """
    if category:
        # URLs avec catégorie
        if url_type == 'list':
            url_name = f'main:{category}_list'
        elif url_type == 'country':
            url_name = f'main:{category}_country'
        elif url_type == 'city':
            url_name = f'main:{category}_city'
        elif url_type == 'district':
            url_name = f'main:{category}_district'
        else:
            url_name = 'main:list_escorts'
    else:
        # URLs sans catégorie
        if url_type == 'list':
            url_name = 'main:list_escorts'
        elif url_type == 'country':
            url_name = 'main:list_escorts_country'
        elif url_type == 'city':
            url_name = 'main:list_escorts_city'
        elif url_type == 'district':
            url_name = 'main:list_escorts_district'
        else:
            url_name = 'main:list_escorts'
    
    try:
        return reverse(url_name, kwargs=kwargs)
    except Exception as e:
        # Fallback en cas d'erreur
        return reverse('main:list_escorts')

