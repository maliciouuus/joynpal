from django.db import models
from django.contrib.auth.models import User
from .payment import Payment

class CouverturePayment(models.Model):
    """Modèle pour les paiements Couverture"""
    PAYMENT_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("cancelled", "Cancelled"),
    ]
    
    # Relation avec le paiement de base
    payment = models.OneToOneField(Payment, on_delete=models.CASCADE, related_name="couverture_payment")
    
    # Données Couverture spécifiques
    couverture_payment_id = models.CharField(max_length=100, unique=True)
    payment_url = models.URLField(max_length=500, blank=True)
    
    # Détails de la carte
    card_type = models.CharField(max_length=20, blank=True)  # Visa, Mastercard, etc.
    last_four_digits = models.CharField(max_length=4, blank=True)
    
    # Statut Couverture
    couverture_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default="pending")
    
    # Métadonnées
    external_webhook_url = models.URLField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Couverture Payment"
        verbose_name_plural = "Couverture Payments"
        ordering = ["-created_at"]
    
    def __str__(self):
        return f"Couverture {self.couverture_payment_id} - {self.payment.user.username} - ${self.payment.amount}"
    
    def is_completed(self):
        return self.couverture_status == "completed"
    
    def is_processing(self):
        return self.couverture_status == "processing"
