"""
Modèle District simplifié avec système JSON intelligent.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class District(models.Model):
    """
    Quartier/Arrondissement avec système JSON intelligent pour les traductions.
    
    Le nom du quartier est récupéré via le système de traduction JSON :
    - translations/{country_code}/districts/{language}.json
    - Fallback automatique vers l'anglais si langue non disponible
    """
    code = models.CharField(
        max_length=50,
        verbose_name=_("Code"),
        help_text=_("Code unique du quartier (ex: 'center', 'florentin')")
    )
    
    city = models.ForeignKey(
        'main.City',
        on_delete=models.CASCADE,
        related_name='districts',
        verbose_name=_("Ville")
    )
    
    active = models.BooleanField(
        default=True,
        verbose_name=_("Actif"),
        help_text=_("Ce quartier est-il actif ?")
    )
    
    # Coordonnées optionnelles pour le quartier
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        verbose_name=_("Latitude"),
        help_text=_("Latitude pour la carte (optionnel)")
    )
    
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        verbose_name=_("Longitude"),
        help_text=_("Longitude pour la carte (optionnel)")
    )
    
    # Code postal optionnel
    postal_code = models.CharField(
        max_length=20,
        blank=True,
        verbose_name=_("Code postal"),
        help_text=_("Code postal du quartier (optionnel)")
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _("Quartier")
        verbose_name_plural = _("Quartiers")
        ordering = ['code']
        unique_together = ['code', 'city']
        app_label = 'main'
    
    def __str__(self):
        """Affiche le nom du quartier via le système JSON"""
        from main.services.translation_service import TranslationService
        return TranslationService.get_district_name(
            self.city.country.code,
            self.city.code,
            self.code
        )
    
    def get_name(self, language=None):
        """
        Récupère le nom du quartier dans une langue donnée via le système JSON.
        
        Args:
            language (str): Code de langue (ex: 'fr', 'en', 'ru', 'ar', 'he')
            
        Returns:
            str: Nom du quartier traduit
        """
        from main.services.translation_service import TranslationService
        return TranslationService.get_district_name(
            self.city.country.code,
            self.city.code,
            self.code,
            language
        )
    
    @property
    def is_active(self):
        """Vérifie si le quartier est actif"""
        return (self.active and 
                self.city.active and 
                self.city.country.active)
    
    @property
    def country(self):
        """Retourne le pays via la ville"""
        return self.city.country
    
    @property
    def coordinates(self):
        """Retourne les coordonnées sous forme de tuple"""
        if self.latitude and self.longitude:
            return (float(self.latitude), float(self.longitude))
        return None
    
    @property
    def full_name(self):
        """Retourne le nom complet : Quartier, Ville, Pays"""
        return f"{self.get_name()}, {self.city.get_name()}, {self.country.get_name()}"
    
    @classmethod
    def get_active_districts(cls, city=None):
        """
        Récupère tous les quartiers actifs, optionnellement filtrés par ville.
        
        Args:
            city (City): Ville pour filtrer les quartiers
            
        Returns:
            QuerySet: Quartiers actifs
        """
        queryset = cls.objects.filter(
            active=True,
            city__active=True,
            city__country__active=True
        )
        if city:
            queryset = queryset.filter(city=city)
        return queryset.order_by('code')
    
    @classmethod
    def get_by_code(cls, country_code, city_code, district_code):
        """
        Récupère un quartier par ses codes.
        
        Args:
            country_code (str): Code du pays
            city_code (str): Code de la ville
            district_code (str): Code du quartier
            
        Returns:
            District: Quartier trouvé ou None
        """
        try:
            return cls.objects.get(
                code=district_code,
                city__code=city_code,
                city__country__code=country_code,
                active=True,
                city__active=True,
                city__country__active=True
            )
        except cls.DoesNotExist:
            return None
