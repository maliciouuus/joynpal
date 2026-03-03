"""
Modèle pour les liens de paiement générés par les filles/agences
Permet de créer des liens personnalisés pour recevoir des paiements
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
import uuid


class PaymentLink(models.Model):
    """
    Lien de paiement généré par une fille/agence
    Le client peut utiliser ce lien pour payer directement
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('used', 'Used'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ]
    
    # Créateur du lien (fille/agence)
    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='payment_links',
        help_text="Fille ou agence qui a créé le lien"
    )
    
    # Informations du lien
    link_id = models.CharField(
        max_length=100,
        unique=True,
        help_text="ID unique du lien (pour l'URL)"
    )
    
    # Type de cadeau/don (pour conformité légale)
    GIFT_TYPE_CHOICES = [
        ('support', 'Soutien / Support'),
        ('attention', 'Attention / Appréciation'),
        ('gift', 'Cadeau'),
        ('personal_goal', 'Objectif Personnel'),
    ]
    
    gift_type = models.CharField(
        max_length=20,
        choices=GIFT_TYPE_CHOICES,
        default='support',
        help_text="Type de cadeau/don (pour conformité légale)"
    )
    
    title = models.CharField(
        max_length=200,
        blank=True,
        help_text="Titre du cadeau/don"
    )
    description = models.TextField(
        blank=True,
        help_text="Description détaillée du cadeau/don"
    )
    
    # Objectif personnel (si gift_type = 'personal_goal')
    personal_goal_description = models.CharField(
        max_length=500,
        blank=True,
        help_text="Description de l'objectif personnel (ex: sac, voyage, projet)"
    )
    
    # Montant
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Montant à payer en USD"
    )
    currency = models.CharField(
        max_length=3,
        default='USD'
    )
    
    # Statut
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )
    
    # Expiration
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date d'expiration du lien (optionnel)"
    )
    
    # Paiement associé (si le lien a été utilisé)
    payment = models.ForeignKey(
        'Payment',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payment_link',
        help_text="Paiement effectué via ce lien"
    )
    
    # Métadonnées
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Métadonnées supplémentaires (client, conversation, etc.)"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    used_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Payment Link"
        verbose_name_plural = "Payment Links"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['creator']),
            models.Index(fields=['link_id']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"Payment Link {self.link_id} - {self.creator.username} - ${self.amount}"
    
    def save(self, *args, **kwargs):
        if not self.link_id:
            # Générer un ID unique
            self.link_id = f"pay_{uuid.uuid4().hex[:16]}"
        super().save(*args, **kwargs)
    
    def is_active(self):
        """Vérifier si le lien est actif"""
        if self.status != 'active':
            return False
        if self.expires_at and self.expires_at < timezone.now():
            self.status = 'expired'
            self.save(update_fields=['status'])
            return False
        return True
    
    def get_payment_url(self):
        """Obtenir l'URL complète du lien de paiement"""
        from django.conf import settings
        base_url = getattr(settings, 'SITE_URL', 'http://127.0.0.1:6008')
        return f"{base_url}/pay/{self.link_id}/"
    
    def mark_as_used(self, payment):
        """Marquer le lien comme utilisé"""
        self.status = 'used'
        self.payment = payment
        self.used_at = timezone.now()
        self.save(update_fields=['status', 'payment', 'used_at'])

