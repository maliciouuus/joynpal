"""
Unicorn Pricing Model
Tarification pour les services
"""
from django.db import models
from main.models.mixins import TranslatedChoicesMixin
from django.utils.translation import gettext_lazy as _

class UnicornPricing(TranslatedChoicesMixin, models.Model):
    """
    💰 Tarification Unicorn
    Tous les tarifs pour les différents services
    """
    
    # Relation avec le profil principal
    profile = models.OneToOneField(
        'UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='pricing'
    )
    
    # 💰 RATES
    currency = models.CharField(
        max_length=10,
        choices=[
            ('Roses', 'Roses'),
        ],
        default='Roses',
        help_text="Currency for rates"
    )
    
    # 🏠 SERVICE TYPES
    service_type_incall = models.BooleanField(
        default=True,
        help_text="You provide incall services (clients come to you)"
    )
    
    service_type_outcall = models.BooleanField(
        default=True,
        help_text="You provide outcall services (you go to clients)"
    )
    
    # Incall rates
    incall_30min = models.IntegerField(
        null=True, blank=True,
        help_text="30 minutes incall rate"
    )
    incall_1hour = models.IntegerField(
        null=True, blank=True,
        help_text="1 hour incall rate"
    )
    incall_2hours = models.IntegerField(
        null=True, blank=True,
        help_text="2 hours incall rate"
    )
    incall_3hours = models.IntegerField(
        null=True, blank=True,
        help_text="3 hours incall rate"
    )
    incall_6hours = models.IntegerField(
        null=True, blank=True,
        help_text="6 hours incall rate"
    )
    incall_12hours = models.IntegerField(
        null=True, blank=True,
        help_text="12 hours incall rate"
    )
    incall_24hours = models.IntegerField(
        null=True, blank=True,
        help_text="24 hours incall rate"
    )
    
    # Outcall rates
    outcall_30min = models.IntegerField(
        null=True, blank=True,
        help_text="30 minutes outcall rate"
    )
    outcall_1hour = models.IntegerField(
        null=True, blank=True,
        help_text="1 hour outcall rate"
    )
    outcall_2hours = models.IntegerField(
        null=True, blank=True,
        help_text="2 hours outcall rate"
    )
    outcall_3hours = models.IntegerField(
        null=True, blank=True,
        help_text="3 hours outcall rate"
    )
    outcall_6hours = models.IntegerField(
        null=True, blank=True,
        help_text="6 hours outcall rate"
    )
    outcall_12hours = models.IntegerField(
        null=True, blank=True,
        help_text="12 hours outcall rate"
    )
    outcall_24hours = models.IntegerField(
        null=True, blank=True,
        help_text="24 hours outcall rate"
    )
    
    class Meta:
        verbose_name = "💰 Unicorn Pricing"
        verbose_name_plural = "💰 Unicorn Pricing"
    
    def __str__(self):
        return f"💰 Pricing for {self.profile.escort_name}"
    
    def get_incall_rates(self):
        """Retourne les tarifs incall"""
        rates = {}
        for field in self._meta.fields:
            if field.name.startswith('incall_'):
                duration = field.name.replace('incall_', '')
                rate = getattr(self, field.name)
                if rate:
                    rates[duration] = rate
        return rates
    
    def get_outcall_rates(self):
        """Retourne les tarifs outcall"""
        rates = {}
        for field in self._meta.fields:
            if field.name.startswith('outcall_'):
                duration = field.name.replace('outcall_', '')
                rate = getattr(self, field.name)
                if rate:
                    rates[duration] = rate
        return rates
    
    def get_minimum_rate(self):
        """Retourne le tarif minimum"""
        all_rates = []
        all_rates.extend(self.get_incall_rates().values())
        all_rates.extend(self.get_outcall_rates().values())
        return min(all_rates) if all_rates else None
