from django.db import models
from django.contrib.auth.models import User

class BlacklistedClient(models.Model):
    """Client blacklisté par une escort"""
    phone_number = models.CharField(max_length=20, help_text="Numéro de téléphone du client")
    message = models.TextField(help_text="Message/raison de la blacklist")
    added_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blacklisted_clients', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Client Blacklisté"
        verbose_name_plural = "Clients Blacklistés"
        unique_together = ['phone_number']  # Un numéro ne peut être blacklisté qu'une fois
    
    def __str__(self):
        return f"{self.phone_number} - {self.added_by.username if self.added_by else 'Anonymous'}"