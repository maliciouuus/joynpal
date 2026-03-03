"""
Unicorn Creator Platforms Model
Modèle pour les plateformes de créateurs
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class UnicornCreator(models.Model):
    """
    Modèle pour les plateformes de créateurs
    """
    
    # Relation avec le profil unicorn
    profile = models.OneToOneField(
        'main.UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='creator_platforms'
    )
    
    # 🎬 CREATOR PLATFORMS
    onlyfans = models.URLField(
        blank=True, 
        default='', 
        help_text="OnlyFans profile URL"
    )
    
    mym = models.URLField(
        blank=True, 
        default='', 
        help_text="MYM.fans profile URL"
    )
    
    pornhub = models.URLField(
        blank=True, 
        default='', 
        help_text="Pornhub profile URL"
    )
    
    # 🕐 TIMESTAMPS
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Creator Platforms"
        verbose_name_plural = "Creator Platforms"
        ordering = ['-created_at']
    
    def __str__(self):
        platforms = []
        if self.onlyfans:
            platforms.append("OnlyFans")
        if self.mym:
            platforms.append("MYM")
        if self.pornhub:
            platforms.append("Pornhub")
        
        return f"Creator Platforms: {', '.join(platforms) if platforms else 'None'}"
