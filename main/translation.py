"""
Configuration des traductions pour les modèles.
"""
from modeltranslation.translator import register, TranslationOptions
from .models import Country, City, District

@register(Country)
class CountryTranslationOptions(TranslationOptions):
    """
    Options de traduction pour le modèle Country.
    """
    fields = ('name',)
    required_languages = ('fr',)  # Le français est requis comme langue par défaut

@register(City)
class CityTranslationOptions(TranslationOptions):
    """
    Options de traduction pour le modèle City.
    """
    fields = ('name',)
    required_languages = ('fr',)

@register(District)
class DistrictTranslationOptions(TranslationOptions):
    """
    Options de traduction pour le modèle District.
    """
    fields = ('name',)
    required_languages = ('fr',)


