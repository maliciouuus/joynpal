"""
🛡️ Modération System - World Class Escort Directory
Système de modération des changements de profils
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from django.utils import timezone


class ProfileChangeRequest(models.Model):
    """
    🛡️ Demande de changement de profil
    Track tous les changements avant qu'ils soient appliqués
    """
    
    # Types de changements
    CHANGE_TYPE_CHOICES = [
        ('PHOTO_ADD', 'Photo Added'),
        ('PHOTO_DELETE', 'Photo Deleted'),
        ('PHOTO_REPLACE', 'Photo Replaced'),
        ('VERIFICATION_PHOTO', 'Verification Photo'),
        ('INFO_UPDATE', 'Profile Info Updated'),
        ('LOCATION_CHANGE', 'Location Changed'),
        ('SERVICE_UPDATE', 'Services Updated'),
        ('PRICING_UPDATE', 'Pricing Updated'),
        ('AVAILABILITY_UPDATE', 'Availability Updated'),
        ('CONTACT_UPDATE', 'Contact Info Updated'),
        ('ABOUT_ME_UPDATE', 'About Me Updated'),
    ]
    
    # Statuts
    STATUS_CHOICES = [
        ('PENDING', 'Pending Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('AUTO_APPROVED', 'Auto-Approved'),
    ]
    
    # Profil concerné
    profile = models.ForeignKey(
        'main.UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='change_requests',
        verbose_name=_("Profile")
    )
    
    # Type de changement
    change_type = models.CharField(
        max_length=50,
        choices=CHANGE_TYPE_CHOICES,
        verbose_name=_("Change Type")
    )
    
    # Statut
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
        verbose_name=_("Status")
    )
    
    # Données
    old_data = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Old Data"),
        help_text="Anciennes valeurs (JSON)"
    )
    
    new_data = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("New Data"),
        help_text="Nouvelles valeurs (JSON)"
    )
    
    # Raison (optionnelle, fournie par l'utilisateur)
    reason = models.TextField(
        blank=True,
        verbose_name=_("Reason"),
        help_text="Raison du changement (optionnel)"
    )
    
    # Review
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='moderated_changes',
        verbose_name=_("Reviewed By")
    )
    
    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Reviewed At")
    )
    
    rejection_reason = models.TextField(
        blank=True,
        verbose_name=_("Rejection Reason"),
        help_text="Raison du rejet (si rejeté)"
    )
    
    # Métadonnées
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Created At")
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Updated At")
    )
    
    # Flags
    requires_manual_review = models.BooleanField(
        default=False,
        verbose_name=_("Requires Manual Review"),
        help_text="Si True, ne peut pas être auto-approuvé"
    )
    
    notification_sent = models.BooleanField(
        default=False,
        verbose_name=_("Notification Sent"),
        help_text="Email de notification envoyé"
    )
    
    class Meta:
        verbose_name = "Profile Change Request"
        verbose_name_plural = "Profile Change Requests"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['profile', 'status']),
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['change_type', 'status']),
        ]
    
    def __str__(self):
        return f"{self.get_change_type_display()} - {self.profile.escort_name} ({self.get_status_display()})"
    
    def approve(self, reviewed_by=None):
        """Approuve le changement"""
        self.status = 'APPROVED'
        self.reviewed_by = reviewed_by
        self.reviewed_at = timezone.now()
        self.save()
        
        # Applique les changements au profil
        self.apply_changes()
        
        # Envoie la notification
        from main.services.notification_service import NotificationService
        NotificationService.send_change_approved(self)
    
    def reject(self, reason, reviewed_by=None):
        """Rejette le changement"""
        self.status = 'REJECTED'
        self.rejection_reason = reason
        self.reviewed_by = reviewed_by
        self.reviewed_at = timezone.now()
        self.save()
        
        # Envoie la notification
        from main.services.notification_service import NotificationService
        NotificationService.send_change_rejected(self)
    
    def auto_approve(self):
        """Auto-approuve le changement (changements mineurs)"""
        self.status = 'AUTO_APPROVED'
        self.reviewed_at = timezone.now()
        self.save()
        
        # Applique les changements au profil
        self.apply_changes()
        
        # Envoie la notification
        from main.services.notification_service import NotificationService
        NotificationService.send_change_auto_approved(self)
    
    def apply_changes(self):
        """
        Applique les changements au profil
        Doit être overridé par le service de modération selon le type de changement
        """
        from main.services.moderation_service import ModerationService
        ModerationService.apply_change_request(self)
    
    @property
    def is_pending(self):
        """Vérifie si le changement est en attente"""
        return self.status == 'PENDING'
    
    @property
    def is_approved(self):
        """Vérifie si le changement est approuvé"""
        return self.status in ['APPROVED', 'AUTO_APPROVED']
    
    @property
    def is_rejected(self):
        """Vérifie si le changement est rejeté"""
        return self.status == 'REJECTED'
    
    @property
    def time_since_creation(self):
        """Temps écoulé depuis la création"""
        return timezone.now() - self.created_at
    
    @property
    def time_since_creation_hours(self):
        """Temps écoulé en heures"""
        return self.time_since_creation.total_seconds() / 3600


class ModerationLog(models.Model):
    """
    📝 Log de modération
    Historique complet des actions de modération
    """
    
    ACTION_CHOICES = [
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('AUTO_APPROVED', 'Auto-Approved'),
        ('FLAGGED', 'Flagged for Review'),
        ('NOTE_ADDED', 'Note Added'),
    ]
    
    # Changement concerné
    change_request = models.ForeignKey(
        ProfileChangeRequest,
        on_delete=models.CASCADE,
        related_name='logs',
        verbose_name=_("Change Request")
    )
    
    # Action
    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES,
        verbose_name=_("Action")
    )
    
    # Admin qui a fait l'action
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_("User")
    )
    
    # Note/Commentaire
    note = models.TextField(
        blank=True,
        verbose_name=_("Note")
    )
    
    # Métadonnées
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Created At")
    )
    
    class Meta:
        verbose_name = "Moderation Log"
        verbose_name_plural = "Moderation Logs"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_action_display()} - {self.change_request.profile.escort_name} ({self.created_at})"

