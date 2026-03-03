from django.db import models
from phonenumber_field.modelfields import PhoneNumberField
from django.utils import timezone
from django.utils.text import slugify

class AgencyProfile(models.Model):
    """Profil pour les agences"""
    
    # Statuts possibles
    STATUS_CHOICES = [
        ('pending_approval', 'En attente d\'approbation'),
        ('approved', 'Approuvé'),
        ('rejected', 'Rejeté'),
        ('suspended', 'Suspendu')
    ]

    user_profile = models.OneToOneField('main.UserProfile', on_delete=models.CASCADE)
    agency_name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=255, unique=True, blank=True, help_text="Slug SEO-friendly pour l'URL")
    description = models.TextField(blank=True)
    # ⚠️ DEPRECATED: escorts n'existe plus - Utiliser UnicornEscortProfile.agency à la place
    # escorts = models.ManyToManyField('main.EscortProfile', blank=True)
    website = models.URLField(blank=True, null=True)
    photo = models.URLField(max_length=500, blank=True, null=True)
    indicatif = models.CharField(max_length=6, blank=True, verbose_name="Indicatif téléphonique")
    phone_number = PhoneNumberField(blank=True, region=None, verbose_name="Numéro de téléphone")
    
    # Statut et approbation
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending_approval',
        help_text="Statut actuel de l'agence"
    )
    approved_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date d'approbation de l'agence"
    )
    approved_by = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_agencies',
        help_text="Admin qui a approuvé l'agence"
    )
    rejection_reason = models.TextField(
        blank=True,
        help_text="Raison du rejet si le statut est 'rejected'"
    )
    suspension_reason = models.TextField(
        blank=True,
        help_text="Raison de la suspension si le statut est 'suspended'"
    )
    admin_notes = models.TextField(
        blank=True,
        help_text="Notes administratives sur l'agence"
    )

    # Vérification
    is_verified = models.BooleanField(
        default=False,
        help_text="Indique si l'agence est vérifiée"
    )
    verification_submitted = models.BooleanField(
        default=False,
        help_text="Indique si l'agence a soumis des documents de vérification"
    )
    verification_documents = models.JSONField(
        default=list,
        blank=True,
        help_text="Liste des documents de vérification soumis"
    )
    verification_photo = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        help_text="Photo de vérification de l'agence"
    )
    verified_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date de vérification de l'agence"
    )
    verified_by = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_agencies',
        help_text="Admin qui a vérifié l'agence"
    )
    
    # Localisation
    country = models.ForeignKey('main.Country', on_delete=models.SET_NULL, null=True, blank=True)
    city = models.ForeignKey('main.City', on_delete=models.SET_NULL, null=True, blank=True)
    
    # Messageries
    whatsapp = models.BooleanField(default=False)
    viber = models.BooleanField(default=False)
    telegram = models.BooleanField(default=False)
    line = models.BooleanField(default=False)
    wechat = models.BooleanField(default=False)
    
    # IDs des messageries
    telegram_id = models.CharField(max_length=100, blank=True)
    line_id = models.CharField(max_length=100, blank=True)
    wechat_id = models.CharField(max_length=100, blank=True)

    # Dates
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Profil Agence"
        verbose_name_plural = "Profils Agences"
    
    def __str__(self):
        return f"Agency: {self.agency_name}"
    
    def save(self, *args, **kwargs):
        """Generate slug automatically on save"""
        if not self.slug:
            # Générer le slug : agency-name-123
            base_slug = slugify(self.agency_name)
            # On sauvegarde d'abord pour obtenir l'ID
            super().save(*args, **kwargs)
            # Puis on génère le slug avec l'ID
            self.slug = f"{base_slug}-{self.id}"
            # On sauvegarde à nouveau avec le slug
            super().save(update_fields=['slug'])
        else:
            super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        """Return SEO-friendly URL for the agency"""
        from django.urls import reverse
        return reverse('main:agency_detail', kwargs={'slug': self.slug})
    
    def get_national_phone_number(self):
        """Retourne le numéro de téléphone sans l'indicatif international"""
        if not self.phone_number:
            return ""
        
        phone_str = str(self.phone_number)
        if phone_str.startswith('+33'):
            return phone_str[3:]  # Enlever +33
        elif phone_str.startswith('+1'):
            return phone_str[2:]  # Enlever +1
        elif phone_str.startswith('+44'):
            return phone_str[3:]  # Enlever +44
        elif phone_str.startswith('+49'):
            return phone_str[3:]  # Enlever +49
        elif phone_str.startswith('+39'):
            return phone_str[3:]  # Enlever +39
        elif phone_str.startswith('+34'):
            return phone_str[3:]  # Enlever +34
        else:
            # Par défaut, essayer de détecter
            if phone_str.startswith('+'):
                # Trouver l'indicatif le plus long qui correspond
                for indicatif in ['+33', '+44', '+49', '+39', '+34', '+1']:
                    if phone_str.startswith(indicatif):
                        return phone_str[len(indicatif):]
            return phone_str

    def approve(self, admin_user, notes=""):
        """Approuve l'agence"""
        self.status = 'approved'
        self.approved_at = timezone.now()
        self.approved_by = admin_user
        self.admin_notes = notes
        self.save()

    def reject(self, reason, admin_user):
        """Rejette l'agence"""
        self.status = 'rejected'
        self.rejection_reason = reason
        self.admin_notes = f"Rejeté par {admin_user.username} le {timezone.now()}: {reason}"
        self.save()

    def suspend(self, reason, admin_user):
        """Suspend l'agence"""
        self.status = 'suspended'
        self.suspension_reason = reason
        self.admin_notes = f"Suspendu par {admin_user.username} le {timezone.now()}: {reason}"
        self.save()

    def verify(self, admin_user):
        """Vérifie l'agence"""
        if self.status != 'approved':
            raise ValueError("L'agence doit être approuvée avant d'être vérifiée")
        
        self.is_verified = True
        self.verified_at = timezone.now()
        self.verified_by = admin_user
        self.save()

    def can_be_verified(self):
        """Vérifie si l'agence peut être vérifiée"""
        return (
            self.status == 'approved' and
            self.verification_submitted and
            bool(self.verification_documents) and
            bool(self.verification_photo)
        ) 