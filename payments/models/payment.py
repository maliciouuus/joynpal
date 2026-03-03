from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal

class PaymentMethod(models.Model):
    """Méthodes de paiement supportées"""
    name = models.CharField(max_length=50, unique=True)
    display_name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    provider = models.CharField(max_length=50)  # btcpay, couverture
    sort_order = models.IntegerField(default=0, help_text="Order in dropdown (lower = first)")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Payment Method"
        verbose_name_plural = "Payment Methods"
        ordering = ["sort_order", "name"]
    
    def __str__(self):
        return self.display_name

class Payment(models.Model):
    """Modèle de base pour tous les paiements"""
    PAYMENT_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("cancelled", "Cancelled"),
        ("refunded", "Refunded"),
        ("expired", "Expired"),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default="pending")
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.CASCADE)
    
    # Métadonnées
    order_id = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    processed_at = models.DateTimeField(null=True, blank=True, help_text="Timestamp when webhook was processed (idempotence)")
    
    # Relations avec les wallets
    wallet = models.ForeignKey("UserWallet", on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["status"]),
            models.Index(fields=["order_id"]),
            models.Index(fields=["payment_method"]),
        ]
    
    def __str__(self):
        return f"Payment {self.order_id} - {self.user.username} - ${self.amount}"
    
    def is_completed(self):
        return self.status == "completed"
    
    def is_pending(self):
        return self.status in ["pending", "processing"]
    
    def can_be_refunded(self):
        return self.status == "completed"
    
    def mark_as_processed(self):
        """Marquer le paiement comme traité (idempotence webhook)"""
        if not self.processed_at:
            self.processed_at = timezone.now()
            self.save(update_fields=['processed_at'])
            return True
        return False
    
    def is_already_processed(self):
        """Vérifier si le webhook a déjà été traité"""
        return self.processed_at is not None
