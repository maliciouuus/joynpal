from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _


class UserProfile(models.Model):
    """Profil utilisateur étendu"""
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE,
        related_name='user_profile',
        verbose_name=_("Utilisateur")
    )
    
    # Type de compte
    ACCOUNT_TYPE_CHOICES = [
        ('member', _('Membre')),
        ('escort', _('Escort')),
        ('agency', _('Agence'))
    ]
    account_type = models.CharField(
        max_length=20,
        choices=ACCOUNT_TYPE_CHOICES,
        default='member',
        verbose_name=_("Type de compte")
    )
    
    # Informations de contact
    phone = models.CharField(
        max_length=20,
        blank=True,
        default='',
        verbose_name=_("Numéro de téléphone")
    )
    
    website = models.URLField(
        blank=True,
        default='',
        verbose_name=_("Site web")
    )
    
    # Relations
    # ⚠️ DEPRECATED: favorites field removed - use UnicornFavorite instead
    # favorites = models.ManyToManyField(
    #     'main.EscortProfile',
    #     related_name='favorited_by',
    #     blank=True,
    #     verbose_name=_("Favoris")
    # )

    # ⚠️ DEPRECATED: reviews field removed - use UnicornReview instead
    # reviews = models.ManyToManyField(
    #     'main.EscortProfile',
    #     through='main.EscortReview',
    #     related_name='reviewed_by',
    #     blank=True,
    #     verbose_name=_("Avis")
    # )
    
    # Statut et vérification
    is_verified = models.BooleanField(
        default=False,
        verbose_name=_("Compte vérifié")
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_("Compte actif")
    )
    
    verification_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Date de vérification")
    )
    
    VERIFICATION_METHOD_CHOICES = [
        ('id', _("Pièce d'identité")),
        ('video', _("Appel vidéo")),
        ('selfie', _("Selfie avec note"))
    ]
    verification_method = models.CharField(
        max_length=20,
        choices=VERIFICATION_METHOD_CHOICES,
        null=True,
        blank=True,
        verbose_name=_("Méthode de vérification")
    )
    
    # Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Date de création")
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Dernière modification")
    )
    
    class Meta:
        verbose_name = _("Profil utilisateur")
        verbose_name_plural = _("Profils utilisateurs")
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_account_type_display()}"
    
    def save(self, *args, **kwargs):
        """Surcharge de save pour gérer les cas spéciaux"""
        # Si c'est un nouveau profil
        is_new = not self.pk
        
        super().save(*args, **kwargs)
        
        if is_new:
            # Créer les objets liés nécessaires selon le type de compte
            # ⚠️ EscortProfile n'est plus utilisé - UnicornEscortProfile est créé via le wizard
            # if self.account_type == 'escort':
            #     # EscortProfile n'existe plus - Utiliser UnicornEscortProfile à la place
            #     pass
            if self.account_type == 'agency':
                from .agency_profile import AgencyProfile
                AgencyProfile.objects.create(user_profile=self)