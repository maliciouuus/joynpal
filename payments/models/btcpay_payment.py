from django.db import models
from django.contrib.auth.models import User
from .payment import Payment

class BTCPayPayment(models.Model):
    """Modèle pour les paiements BTCPay"""
    PAYMENT_STATUS_CHOICES = [
        ("New", "New"),
        ("Expired", "Expired"),
        ("Invalid", "Invalid"),
        ("Settled", "Settled"),
        ("Processing", "Processing"),
    ]
    
    # Relation avec le paiement de base
    payment = models.OneToOneField(Payment, on_delete=models.CASCADE, related_name="btcpay_payment")
    
    # Données BTCPay spécifiques
    invoice_id = models.CharField(max_length=100, unique=True)
    invoice_url = models.URLField(max_length=500)
    payment_address = models.CharField(max_length=255, blank=True)
    crypto_amount = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    crypto_currency = models.CharField(max_length=10, default="BTC")
    
    # Statut BTCPay
    btcpay_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default="New")
    
    # Métadonnées
    transaction_hash = models.CharField(max_length=255, blank=True, null=True)
    actually_paid = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "BTCPay Payment"
        verbose_name_plural = "BTCPay Payments"
        ordering = ["-created_at"]
    
    def __str__(self):
        return f"BTCPay {self.invoice_id} - {self.payment.user.username} - ${self.payment.amount}"
    
    def is_settled(self):
        return self.btcpay_status == "Settled"
    
    def is_expired(self):
        return self.btcpay_status == "Expired"
