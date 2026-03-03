"""
Modèle Country simplifié avec système JSON intelligent.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class Country(models.Model):
    """
    Pays avec système JSON intelligent pour les traductions.
    
    Le nom du pays est récupéré via le système de traduction JSON :
    - translations/countries/{language}.json
    - Fallback automatique vers l'anglais si langue non disponible
    """
    code = models.CharField(
        max_length=2,
        unique=True,
        verbose_name=_("Code ISO"),
        help_text=_("Code ISO du pays (ex: 'il', 'fr', 'de')")
    )
    
    active = models.BooleanField(
        default=True,
        verbose_name=_("Actif"),
        help_text=_("Ce pays est-il actif sur le site ?")
    )
    
    priority = models.IntegerField(
        default=0,
        verbose_name=_("Priorité"),
        help_text=_("Ordre d'affichage (plus élevé = plus prioritaire)")
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _("Pays")
        verbose_name_plural = _("Pays")
        ordering = ['-priority', 'code']
        app_label = 'main'
    
    def __str__(self):
        """Affiche le nom du pays via le système JSON"""
        from main.services.translation_service import TranslationService
        return TranslationService.get_country_name(self.code)
    
    def get_name(self, language=None):
        """
        Récupère le nom du pays dans une langue donnée via le système JSON.
        
        Args:
            language (str): Code de langue (ex: 'fr', 'en', 'ru', 'ar', 'he')
            
        Returns:
            str: Nom du pays traduit
        """
        from main.services.translation_service import TranslationService
        return TranslationService.get_country_name(self.code, language)
    
    def get_slug(self):
        """
        Récupère le slug du pays pour les URLs propres.
        TOUJOURS en anglais pour la cohérence des URLs !
        
        Returns:
            str: Slug du pays (ex: 'israel', 'france', 'united-states')
        """
        from django.utils.text import slugify
        name = self.get_name('en')  # TOUJOURS en anglais pour les URLs
        return slugify(name)
    
    def get_cities_list(self, language=None):
        """
        Récupère la liste des villes de ce pays via le système JSON.
        
        Args:
            language (str): Code de langue
            
        Returns:
            dict: Dictionnaire des villes {clé: nom_traduit}
        """
        from main.services.translation_service import TranslationService
        return TranslationService.get_cities_list(self.code, language)
    
    @property
    def is_active(self):
        """Vérifie si le pays est actif"""
        return self.active
    
    @classmethod
    def get_active_countries(cls):
        """Récupère tous les pays actifs"""
        return cls.objects.filter(active=True).order_by('-priority', 'code')
    
    @classmethod
    def get_by_code(cls, code):
        """Récupère un pays par son code"""
        try:
            return cls.objects.get(code=code, active=True)
        except cls.DoesNotExist:
            return None
    
    @classmethod
    def get_by_slug(cls, slug, language='en'):
        """
        Récupère un pays par son slug (ex: 'israel', 'france')
        
        Args:
            slug (str): Slug du pays (ex: 'israel', 'united-states')
            language (str): Langue pour la recherche
            
        Returns:
            Country or None
        """
        # Essayer de trouver le pays dont le slug correspond
        for country in cls.objects.filter(active=True):
            if country.get_slug() == slug:
                return country
        return None
