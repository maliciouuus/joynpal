"""
Modèle City simplifié avec système JSON intelligent.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class City(models.Model):
    """
    Ville avec système JSON intelligent pour les traductions.
    
    Le nom de la ville est récupéré via le système de traduction JSON :
    - translations/{country_code}/cities/{language}.json
    - Fallback automatique vers l'anglais si langue non disponible
    """
    code = models.CharField(
        max_length=50,
        verbose_name=_("Code"),
        help_text=_("Code unique de la ville (ex: 'tel_aviv', 'jerusalem')")
    )
    
    country = models.ForeignKey(
        'main.Country',
        on_delete=models.CASCADE,
        related_name='cities',
        verbose_name=_("Pays")
    )
    
    active = models.BooleanField(
        default=True,
        verbose_name=_("Actif"),
        help_text=_("Cette ville est-elle active ?")
    )
    
    # Coordonnées pour la carte
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        verbose_name=_("Latitude"),
        help_text=_("Latitude pour la carte")
    )
    
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        verbose_name=_("Longitude"),
        help_text=_("Longitude pour la carte")
    )
    
    # Métadonnées optionnelles
    population = models.IntegerField(
        null=True,
        blank=True,
        verbose_name=_("Population"),
        help_text=_("Population de la ville (optionnel)")
    )
    
    has_districts = models.BooleanField(
        default=False,
        verbose_name=_("A des quartiers"),
        help_text=_("Cette ville a-t-elle des quartiers/arrondissements ?")
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _("Ville")
        verbose_name_plural = _("Villes")
        ordering = ['code']
        unique_together = ['code', 'country']
        app_label = 'main'
    
    def __str__(self):
        """Affiche le nom de la ville via le système JSON"""
        from main.services.translation_service import TranslationService
        return TranslationService.get_city_name(self.country.code, self.code)
    
    def get_name(self, language=None):
        """
        Récupère le nom de la ville dans une langue donnée via le système JSON.
        
        Args:
            language (str): Code de langue (ex: 'fr', 'en', 'ru', 'ar', 'he')
            
        Returns:
            str: Nom de la ville traduit
        """
        from main.services.translation_service import TranslationService
        return TranslationService.get_city_name(self.country.code, self.code, language)
    
    def get_slug(self):
        """
        Récupère le slug de la ville pour les URLs propres.
        TOUJOURS en anglais pour la cohérence des URLs !
        
        Returns:
            str: Slug de la ville (ex: 'tel-aviv', 'paris', 'new-york')
        """
        from django.utils.text import slugify
        name = self.get_name('en')  # TOUJOURS en anglais pour les URLs
        return slugify(name)
    
    def get_districts_list(self, language=None):
        """
        Récupère la liste des quartiers de cette ville via le système JSON.
        
        Args:
            language (str): Code de langue
            
        Returns:
            dict: Dictionnaire des quartiers {clé: nom_traduit}
        """
        from main.services.translation_service import TranslationService
        return TranslationService.get_districts_list(
            self.country.code, 
            self.code, 
            language
        )
    
    @property
    def is_active(self):
        """Vérifie si la ville est active"""
        return self.active and self.country.active
    
    @property
    def coordinates(self):
        """Retourne les coordonnées sous forme de tuple"""
        if self.latitude and self.longitude:
            return (float(self.latitude), float(self.longitude))
        return None
    
    @classmethod
    def get_active_cities(cls, country=None):
        """
        Récupère toutes les villes actives, optionnellement filtrées par pays.
        
        Args:
            country (Country): Pays pour filtrer les villes
            
        Returns:
            QuerySet: Villes actives
        """
        queryset = cls.objects.filter(active=True, country__active=True)
        if country:
            queryset = queryset.filter(country=country)
        return queryset.order_by('code')
    
    @classmethod
    def get_by_slug(cls, city_slug, country, language='en'):
        """
        Récupère une ville par son slug (nom traduit slugifié).
        NOTE: Les slugs sont TOUJOURS en anglais pour la cohérence des URLs !
        
        Args:
            city_slug (str): Slug de la ville (ex: 'acre', 'tel-aviv', 'beer-sheva')
            country (Country): Pays de la ville
            language (str): Langue pour la recherche (ignoré, toujours en anglais)
            
        Returns:
            City: Instance de la ville ou None
        """
        from django.utils.text import slugify
        
        # D'abord essayer avec le code directement (ex: 'tel_aviv' -> 'tel_aviv')
        city_code = city_slug.replace('-', '_').lower()
        try:
            return cls.objects.get(code=city_code, country=country, active=True)
        except cls.DoesNotExist:
            pass
        
        # Si échec, parcourir toutes les villes du pays et comparer les slugs EN ANGLAIS
        # car get_slug() retourne toujours l'anglais
        cities = cls.objects.filter(country=country, active=True)
        for city in cities:
            city_name = city.get_name('en')  # TOUJOURS en anglais comme get_slug()
            if slugify(city_name) == city_slug:
                return city
        
        return None
    
    @classmethod
    def get_by_code(cls, country_code, city_code):
        """
        Récupère une ville par son code et celui de son pays.
        
        Args:
            country_code (str): Code du pays
            city_code (str): Code de la ville
            
        Returns:
            City: Ville trouvée ou None
        """
        try:
            return cls.objects.get(
                code=city_code,
                country__code=country_code,
                active=True,
                country__active=True
            )
        except cls.DoesNotExist:
            return None
