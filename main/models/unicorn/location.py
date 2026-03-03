"""
Unicorn Location Model
Modèle pour les informations de localisation
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class UnicornLocation(models.Model):
    """
    📍 Informations de Localisation Unicorn
    Gère la localisation et les services de l'escort
    """
    
    # Relation avec le profil principal
    profile = models.OneToOneField(
        'UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='location'
    )
    
    # 🌍 LOCATION - Relations avec les modèles Country/City/District
    country = models.ForeignKey(
        'Country',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text="Country where you provide services"
    )
    
    city = models.ForeignKey(
        'City',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text="Main city where you provide services"
    )
    
    # 🏘️ DISTRICTS (maximum 2) - Relations avec District
    district_1 = models.ForeignKey(
        'District',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='unicorn_location_district_1',
        help_text="First district where you provide services"
    )
    
    district_2 = models.ForeignKey(
        'District',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='unicorn_location_district_2',
        help_text="Second district where you provide services (optional)"
    )
    
    # 🚗 TRAVEL
    travel_available = models.BooleanField(
        default=False,
        help_text="Do you provide travel/outcall services?"
    )
    
    # 🕐 TIMESTAMPS
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "📍 Unicorn Location"
        verbose_name_plural = "📍 Unicorn Locations"
    
    def __str__(self):
        if self.city and self.country:
            return f"📍 {self.city.get_name()}, {self.country.get_name()}"
        elif self.city:
            return f"📍 {self.city.get_name()}"
        elif self.country:
            return f"📍 {self.country.get_name()}"
        else:
            return "📍 Location not set"
    
    def get_service_types(self):
        """Retourne les types de services disponibles"""
        return []
