"""
Unicorn Favorites Model
Système de favoris pour les profils Unicorn
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _


class UnicornFavorite(models.Model):
    """
    Favoris pour les profils Unicorn
    Permet aux utilisateurs de sauvegarder leurs profils préférés
    """
    
    # Utilisateur qui ajoute le favori
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='unicorn_favorites',
        verbose_name=_("User")
    )
    
    # Profil favori
    profile = models.ForeignKey(
        'main.UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='favorited_by',
        verbose_name=_("Profile")
    )
    
    # Date d'ajout
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Created at")
    )
    
    class Meta:
        unique_together = ['user', 'profile']
        verbose_name = _("Unicorn Favorite")
        verbose_name_plural = _("Unicorn Favorites")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['profile', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} → {self.profile.escort_name}"

