"""
Template tags pour la gestion des traductions de localisation.
"""
from django import template
from main.services.translation_service import TranslationService

register = template.Library()


@register.simple_tag
def get_country_name(country_key, language=None):
    """
    Template tag pour récupérer le nom d'un pays traduit.
    
    Usage:
        {% get_country_name "france" %}
        {% get_country_name "germany" "fr" %}
    """
    return TranslationService.get_country_name(country_key, language)


@register.simple_tag
def get_city_name(country_key, city_key, language=None):
    """
    Template tag pour récupérer le nom d'une ville traduit.
    
    Usage:
        {% get_city_name "israel" "tel_aviv" %}
        {% get_city_name "israel" "jerusalem" "fr" %}
    """
    return TranslationService.get_city_name(country_key, city_key, language)


@register.simple_tag
def get_district_name(country_key, city_key, district_key, language=None):
    """
    Template tag pour récupérer le nom d'un quartier traduit.
    
    Usage:
        {% get_district_name "israel" "tel_aviv" "center" %}
        {% get_district_name "israel" "jerusalem" "old_city" "fr" %}
    """
    return TranslationService.get_district_name(country_key, city_key, district_key, language)


@register.inclusion_tag('components/country_selector.html')
def country_selector(current_country=None, language=None):
    """
    Template tag pour afficher un sélecteur de pays.
    
    Usage:
        {% country_selector %}
        {% country_selector "israel" %}
        {% country_selector "france" "en" %}
    """
    countries = TranslationService.get_countries_list(language)
    return {
        'countries': countries,
        'current_country': current_country,
        'language': language
    }


@register.inclusion_tag('components/city_selector.html')
def city_selector(country_key, current_city=None, language=None):
    """
    Template tag pour afficher un sélecteur de villes.
    
    Usage:
        {% city_selector "israel" %}
        {% city_selector "israel" "tel_aviv" %}
        {% city_selector "israel" "jerusalem" "fr" %}
    """
    cities = TranslationService.get_cities_list(country_key, language)
    return {
        'cities': cities,
        'country_key': country_key,
        'current_city': current_city,
        'language': language
    }


@register.inclusion_tag('components/district_selector.html')
def district_selector(country_key, city_key, current_district=None, language=None):
    """
    Template tag pour afficher un sélecteur de quartiers.
    
    Usage:
        {% district_selector "israel" "tel_aviv" %}
        {% district_selector "israel" "jerusalem" "old_city" %}
        {% district_selector "israel" "tel_aviv" "center" "fr" %}
    """
    districts = TranslationService.get_districts_list(country_key, city_key, language)
    return {
        'districts': districts,
        'country_key': country_key,
        'city_key': city_key,
        'current_district': current_district,
        'language': language
    }


