from django.db import models

class MemberProfile(models.Model):
    """Profil pour les membres"""
    user_profile = models.OneToOneField('main.UserProfile', on_delete=models.CASCADE)
    preferences = models.JSONField(default=dict, blank=True)
    # ⚠️ DEPRECATED: favorite_escorts n'existe plus - Utiliser UnicornFavorite à la place
    # favorite_escorts = models.ManyToManyField('main.EscortProfile', blank=True)
    
    class Meta:
        verbose_name = "Profil Membre"
        verbose_name_plural = "Profils Membres"
    
    def __str__(self):
        return f"Member: {self.user_profile.user.username}" 