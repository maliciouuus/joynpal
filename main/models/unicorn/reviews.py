"""
Unicorn Review Model
Système de reviews pour les profils Unicorn
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg

class UnicornReview(models.Model):
    """
    Avis sur les profils Unicorn
    """
    
    # Profil évalué
    profile = models.ForeignKey(
        'main.UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name=_("Profile")
    )
    
    # Auteur de l'avis
    reviewer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='unicorn_reviews',
        verbose_name=_("Reviewer")
    )
    
    # Note de 1 à 5
    rating = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ],
        verbose_name=_("Rating"),
        help_text=_("Rating from 1 to 5 stars")
    )
    
    # Commentaire
    comment = models.TextField(
        verbose_name=_("Comment"),
        help_text=_("Your experience with this escort")
    )
    
    # Champs de modération
    is_verified = models.BooleanField(
        default=False,
        verbose_name=_("Verified"),
        help_text=_("Review has been verified by moderation")
    )
    
    is_hidden = models.BooleanField(
        default=False,
        verbose_name=_("Hidden"),
        help_text=_("Review is hidden from public")
    )
    
    moderation_notes = models.TextField(
        blank=True,
        verbose_name=_("Moderation notes"),
        help_text=_("Internal notes for moderation")
    )
    
    # Dates
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Created at")
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Updated at")
    )
    
    class Meta:
        unique_together = ['profile', 'reviewer']
        verbose_name = _("Unicorn Review")
        verbose_name_plural = _("Unicorn Reviews")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['profile', 'is_verified', 'is_hidden']),
            models.Index(fields=['reviewer', 'created_at']),
        ]
    
    def __str__(self):
        return f"Review by {self.reviewer.username} for {self.profile.escort_name}"
    
    def get_rating_display(self):
        """Retourne la note sous forme d'étoiles"""
        return "★" * self.rating + "☆" * (5 - self.rating)
    
    def can_be_edited(self):
        """Vérifie si l'avis peut encore être modifié (24h)"""
        from django.utils import timezone
        from datetime import timedelta
        edit_window = timedelta(hours=24)
        return timezone.now() - self.created_at <= edit_window
    
    @classmethod
    def get_average_rating(cls, profile):
        """Calcule la note moyenne pour un profil"""
        result = cls.objects.filter(
            profile=profile,
            is_verified=True,
            is_hidden=False
        ).aggregate(avg_rating=Avg('rating'))
        return result['avg_rating'] or 0
    
    @classmethod
    def get_review_count(cls, profile):
        """Compte le nombre d'avis pour un profil"""
        return cls.objects.filter(
            profile=profile,
            is_verified=True,
            is_hidden=False
        ).count()

