"""
🚨 Report System - World Class Escort Directory
Système de signalement pour les profils suspects
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from django.utils import timezone


class ProfileReport(models.Model):
    """
    🚨 Signalement de profil escort
    Permet aux membres de signaler des profils suspects
    """
    
    # Raisons de signalement
    REASON_CHOICES = [
        ('FAKE_PHOTOS', 'Fake Photos / Not Real Person'),
        ('SCAM', 'Scam / Fraud / Fake Prices'),
        ('UNDERAGE', 'Appears to be Underage'),
        ('STOLEN_CONTENT', 'Stolen Content / Identity Theft'),
        ('FAKE_LOCATION', 'Fake Location / Not Available'),
        ('INAPPROPRIATE_CONTENT', 'Inappropriate Content'),
        ('SPAM', 'Spam / Advertising'),
        ('HARASSMENT', 'Harassment / Threats'),
        ('OTHER', 'Other Reason'),
    ]
    
    # Statuts du signalement
    STATUS_CHOICES = [
        ('PENDING', 'Pending Review'),
        ('IN_REVIEW', 'In Review'),
        ('RESOLVED', 'Resolved'),
        ('DISMISSED', 'Dismissed'),
    ]
    
    # Actions prises
    ACTION_CHOICES = [
        ('NONE', 'No Action'),
        ('WARNING', 'Warning Sent to Escort'),
        ('PROFILE_SUSPENDED', 'Profile Suspended'),
        ('ACCOUNT_BANNED', 'Account Banned'),
        ('CONTENT_REMOVED', 'Content Removed'),
    ]
    
    # Profil signalé
    reported_profile = models.ForeignKey(
        'main.UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='reports',
        verbose_name=_("Reported Profile")
    )
    
    # Utilisateur qui signale (peut être anonyme)
    reported_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports_made',
        verbose_name=_("Reported By"),
        help_text="Null si signalement anonyme"
    )
    
    # Email du reporter (si anonyme)
    reporter_email = models.EmailField(
        blank=True,
        null=True,
        verbose_name=_("Reporter Email"),
        help_text="Email du reporter si anonyme"
    )
    
    # Raison du signalement
    reason = models.CharField(
        max_length=50,
        choices=REASON_CHOICES,
        verbose_name=_("Reason")
    )
    
    # Description détaillée
    description = models.TextField(
        verbose_name=_("Description"),
        help_text="Détails du signalement"
    )
    
    # Statut
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
        verbose_name=_("Status")
    )
    
    # Action prise
    action_taken = models.CharField(
        max_length=50,
        choices=ACTION_CHOICES,
        default='NONE',
        verbose_name=_("Action Taken")
    )
    
    # Priorité (basée sur le nombre de signalements)
    priority = models.CharField(
        max_length=20,
        choices=[
            ('LOW', 'Low'),
            ('MEDIUM', 'Medium'),
            ('HIGH', 'High'),
            ('CRITICAL', 'Critical'),
        ],
        default='LOW',
        verbose_name=_("Priority")
    )
    
    # Adresse IP du reporter
    reporter_ip = models.GenericIPAddressField(
        blank=True,
        null=True,
        verbose_name=_("Reporter IP")
    )
    
    # Modérateur qui a traité le signalement
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports_reviewed',
        verbose_name=_("Reviewed By")
    )
    
    # Notes du modérateur
    moderator_notes = models.TextField(
        blank=True,
        verbose_name=_("Moderator Notes")
    )
    
    # Dates
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Created At")
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Updated At")
    )
    
    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Reviewed At")
    )
    
    class Meta:
        verbose_name = "Profile Report"
        verbose_name_plural = "Profile Reports"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['reported_profile', 'status']),
            models.Index(fields=['status', 'priority']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"Report #{self.id} - {self.reported_profile.escort_name} ({self.get_reason_display()})"
    
    def get_reporter_name(self):
        """Retourne le nom du reporter"""
        if self.reported_by:
            return self.reported_by.username
        return "Anonymous"
    
    def calculate_priority(self):
        """
        Calcule la priorité basée sur le nombre de signalements
        pour ce profil dans les 30 derniers jours
        """
        from datetime import timedelta
        
        recent_reports = ProfileReport.objects.filter(
            reported_profile=self.reported_profile,
            created_at__gte=timezone.now() - timedelta(days=30),
            status__in=['PENDING', 'IN_REVIEW']
        ).count()
        
        if recent_reports >= 10:
            self.priority = 'CRITICAL'
        elif recent_reports >= 5:
            self.priority = 'HIGH'
        elif recent_reports >= 2:
            self.priority = 'MEDIUM'
        else:
            self.priority = 'LOW'
        
        self.save()
    
    def mark_as_reviewed(self, moderator, action_taken, notes=''):
        """Marque le signalement comme traité"""
        self.status = 'RESOLVED'
        self.reviewed_by = moderator
        self.reviewed_at = timezone.now()
        self.action_taken = action_taken
        self.moderator_notes = notes
        self.save()
    
    def suspend_profile(self, moderator, reason=''):
        """Suspend le profil signalé"""
        self.reported_profile.is_active = False
        self.reported_profile.suspension_reason = reason
        self.reported_profile.suspended_at = timezone.now()
        self.reported_profile.save()
        
        self.mark_as_reviewed(
            moderator,
            action_taken='PROFILE_SUSPENDED',
            notes=f"Profile suspended. Reason: {reason}"
        )
    
    def ban_account(self, moderator, reason='', duration_days=None):
        """
        Bannit le compte (temporaire ou permanent)
        
        Args:
            moderator: User qui effectue le ban
            reason: Raison du ban
            duration_days: Durée en jours (None = permanent, 7/30/90 = temporaire)
        """
        from datetime import timedelta
        
        # Désactiver le profil
        self.reported_profile.is_active = False
        self.reported_profile.is_banned = True
        self.reported_profile.ban_reason = reason
        self.reported_profile.banned_at = timezone.now()
        
        # ✅ FIX: Ban temporaire ou permanent
        if duration_days:
            self.reported_profile.ban_expires_at = timezone.now() + timedelta(days=duration_days)
        else:
            self.reported_profile.ban_expires_at = None  # Ban permanent
        
        self.reported_profile.save()
        
        # ✅ FIX: NE PAS désactiver user.is_active
        # Cela permet le débannissement et n'affecte pas les autres profils
        # Le middleware vérifiera is_banned sur le profil
        
        ban_type = f"{duration_days} days" if duration_days else "PERMANENT"
        self.mark_as_reviewed(
            moderator,
            action_taken='ACCOUNT_BANNED',
            notes=f"Account banned ({ban_type}). Reason: {reason}"
        )
    
    def unban_account(self, moderator, notes=''):
        """
        Débannit le compte
        """
        self.reported_profile.is_banned = False
        self.reported_profile.ban_reason = ""
        self.reported_profile.ban_expires_at = None
        self.reported_profile.save()
        
        self.mark_as_reviewed(
            moderator,
            action_taken='NONE',
            notes=f"Account unbanned. {notes}"
        )
    
    @classmethod
    def get_suspicious_profiles(cls):
        """
        Retourne les profils avec le plus de signalements en attente
        """
        from django.db.models import Count
        
        return cls.objects.filter(
            status__in=['PENDING', 'IN_REVIEW']
        ).values(
            'reported_profile'
        ).annotate(
            report_count=Count('id')
        ).filter(
            report_count__gte=2
        ).order_by('-report_count')

