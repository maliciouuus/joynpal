from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal

class UserWallet(models.Model):
    """Modèle pour le wallet de l utilisateur"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="payment_wallet")
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Wallet - {self.user.username} - ${self.balance}"
    
    def add_funds(self, amount):
        """Ajouter des fonds au wallet (atomic update - thread-safe)"""
        from django.db.models import F
        UserWallet.objects.filter(id=self.id).update(
            balance=F('balance') + Decimal(str(amount))
        )
        self.refresh_from_db()
    
    def deduct_funds(self, amount):
        """Déduire des fonds du wallet (atomic update - thread-safe)"""
        from django.db.models import F
        from django.db import transaction
        
        with transaction.atomic():
            # Lock la ligne pour éviter race condition
            wallet = UserWallet.objects.select_for_update().get(id=self.id)
            
            if wallet.balance >= Decimal(str(amount)):
                UserWallet.objects.filter(id=self.id).update(
                    balance=F('balance') - Decimal(str(amount))
                )
                self.refresh_from_db()
                return True
            return False
    
    def get_balance(self):
        return self.balance

class WalletTransaction(models.Model):
    """Modèle pour les transactions du wallet"""
    TRANSACTION_TYPE_CHOICES = [
        ("deposit", "Deposit"),
        ("withdrawal", "Withdrawal"),
        ("refund", "Refund"),
        ("purchase", "Purchase"),
        ("spend", "Spend"),
    ]
    
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("cancelled", "Cancelled"),
    ]
    
    PROVIDER_CHOICES = [
        ("card", "Credit Card"),
        ("btc", "BTCPay"),
        ("couverture", "Couverture"),
        ("internal", "Internal"),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="payment_transactions")
    wallet = models.ForeignKey(UserWallet, on_delete=models.CASCADE, null=True, blank=True, related_name="transactions")
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    description = models.TextField(blank=True)
    provider = models.CharField(max_length=20, choices=PROVIDER_CHOICES, default="card")
    provider_payment_id = models.CharField(max_length=100, blank=True, help_text="ID de paiement du prestataire")
    order_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["status"]),
            models.Index(fields=["provider_payment_id"]),
            models.Index(fields=["order_id"]),
            models.Index(fields=["wallet"]),
        ]
    
    def __str__(self):
        return f"{self.transaction_type} - {self.user.username} - ${self.amount}"
    
    def get_payment_method(self):
        return self.get_provider_display()
