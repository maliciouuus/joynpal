from django.db import models
from django.contrib.auth.models import User

class AffiliateCode(models.Model):
    """Modèle pour gérer les codes d'affiliation"""
    code = models.CharField(max_length=20, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used = models.DateTimeField(null=True, blank=True)
    total_uses = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Code: {self.code} (utilisé {self.total_uses} fois)"

class AffiliateTracking(models.Model):
    """Modèle pour tracker les codes d'affiliation et les conversions"""
    referral_code = models.CharField(max_length=20, unique=True, null=True, blank=True)
    ambassador_id = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"Affiliate: {self.referral_code or 'Unknown'}"

class AffiliateConversion(models.Model):
    """Modèle pour tracker les conversions d'affiliation"""
    affiliate_tracking = models.ForeignKey(AffiliateTracking, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    conversion_type = models.CharField(max_length=20, choices=[
        ('signup', 'Sign Up'),
        ('premium', 'Premium Upgrade'),
        ('escort_signup', 'Escort Sign Up'),
        ('agency_signup', 'Agency Sign Up'),
    ])
    amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default='USD')
    created_at = models.DateTimeField(auto_now_add=True)
    api_notification_sent = models.BooleanField(default=False)

    def __str__(self):
        return f"Conversion: {self.user.username} via {self.affiliate_tracking.referral_code}" 