from django.db import models

class SubscriptionPlan(models.Model):
    PLAN_TYPE_CHOICES = [
        ('BASIC', 'Basic'),
        ('PREMIUM', 'Premium'),
        ('VIP', 'VIP'),
    ]

    name = models.CharField(max_length=50)
    plan_type = models.CharField(max_length=10, choices=PLAN_TYPE_CHOICES)
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    yearly_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.name} (${self.monthly_price}/mo, ${self.yearly_price}/yr)" 