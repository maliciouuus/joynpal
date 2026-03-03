"""
Template tags pour l'internationalisation (Israël uniquement).
"""
from django import template
from django.utils import translation

register = template.Library()

@register.filter
def get_name_in_language(obj, language_code=None):
    """
    Retourne le nom de l'objet dans la langue spécifiée ou la langue courante.
    Fonctionne avec Country, City, District.
    """
    if not obj:
        return ""
    
    if language_code is None:
        language_code = translation.get_language()
    
    # Essayer get_name_in_language d'abord
    if hasattr(obj, 'get_name_in_language'):
        return obj.get_name_in_language(language_code)
    
    # Essayer get_name(language) pour City, Country, District
    if hasattr(obj, 'get_name'):
        try:
            return obj.get_name(language=language_code)
        except:
            # Si get_name ne prend pas de paramètre language, l'appeler sans
            try:
                return obj.get_name()
            except:
                pass
    
    # Fallback pour les objets qui n'ont pas la méthode
    if hasattr(obj, 'name'):
        return obj.name
    
    return str(obj)

@register.filter
def city_name(obj):
    """
    Retourne le nom de la ville dans la langue courante.
    """
    return get_name_in_language(obj)

@register.filter
def country_name(obj):
    """
    Retourne le nom du pays dans la langue courante.
    """
    return get_name_in_language(obj)

@register.filter
def district_name(obj):
    """
    Retourne le nom de l'arrondissement dans la langue courante.
    """
    return get_name_in_language(obj)

@register.simple_tag
def current_language():
    """
    Retourne le code de la langue courante.
    """
    return translation.get_language()

@register.simple_tag
def language_name(language_code):
    """
    Retourne le nom de la langue.
    """
    language_names = {
        'en': 'English',
        'ru': 'Русский',
        'he': 'עברית',
    }
    return language_names.get(language_code, language_code)
