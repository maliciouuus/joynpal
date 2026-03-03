"""
Système de vérification de compte pour les filles/agences
Permet d'activer les retraits après vérification (comme OnlyFans)
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal


class AccountVerification(models.Model):
    """
    Vérification de compte pour activer les retraits
    Obligatoire pour les filles/agences qui veulent retirer
    """
    VERIFICATION_STATUS_CHOICES = [
        ("not_started", "Not Started"),
        ("pending", "Pending Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("suspended", "Suspended"),
    ]
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="account_verification"
    )
    
    # Statut de vérification
    status = models.CharField(
        max_length=20,
        choices=VERIFICATION_STATUS_CHOICES,
        default="not_started"
    )
    
    # Documents d'identité
    id_document_front = models.URLField(
        blank=True,
        help_text="URL du document d'identité recto (Supabase)"
    )
    id_document_back = models.URLField(
        blank=True,
        help_text="URL du document d'identité verso (Supabase)"
    )
    id_document_type = models.CharField(
        max_length=20,
        choices=[
            ("passport", "Passport"),
            ("id_card", "ID Card"),
            ("drivers_license", "Driver's License"),
        ],
        blank=True
    )
    
    # Selfie avec ID
    selfie_with_id = models.URLField(
        blank=True,
        help_text="Selfie tenant le document d'identité"
    )
    
    # Informations personnelles
    full_name = models.CharField(max_length=100, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    country = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    
    # Informations de contact
    phone_verified = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)
    
    # Notes admin
    admin_notes = models.TextField(
        blank=True,
        help_text="Notes internes pour l'admin"
    )
    rejection_reason = models.TextField(
        blank=True,
        help_text="Raison du rejet si status = rejected"
    )
    
    # Tracking
    submitted_at = models.DateTimeField(null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_accounts",
        help_text="Admin qui a vérifié le compte"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Account Verification"
        verbose_name_plural = "Account Verifications"
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["status"]),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_status_display()}"
    
    def is_verified(self):
        """Vérifier si le compte est approuvé"""
        return self.status == "approved"
    
    def can_withdraw(self):
        """Vérifier si l'utilisateur peut retirer"""
        try:
            payout = self.user.payout_account
            return self.is_verified() and payout.is_active and payout.is_verified
        except:
            return False


class PayoutAccount(models.Model):
    """
    Compte de retrait configuré par la fille/agence
    Où on reverse l'argent après vérification
    """
    PAYMENT_METHOD_CHOICES = [
        ("bank_transfer", "Bank Transfer (IBAN/SWIFT)"),
        ("crypto", "Cryptocurrency"),
    ]
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="payout_account"
    )
    
    # Méthode de paiement
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default="bank_transfer"
    )
    
    # Informations bancaires (IBAN/SWIFT)
    bank_account_holder = models.CharField(
        max_length=200,
        blank=True,
        help_text="Nom du titulaire du compte"
    )
    bank_iban = models.CharField(
        max_length=34,
        blank=True,
        help_text="IBAN (International Bank Account Number)"
    )
    bank_swift = models.CharField(
        max_length=11,
        blank=True,
        help_text="SWIFT/BIC code"
    )
    bank_name = models.CharField(
        max_length=200,
        blank=True,
        help_text="Nom de la banque"
    )
    bank_address = models.TextField(
        blank=True,
        help_text="Adresse de la banque"
    )
    bank_country = models.CharField(
        max_length=100,
        blank=True,
        help_text="Pays de la banque"
    )
    
    # Crypto
    crypto_wallet_address = models.CharField(
        max_length=200,
        blank=True,
        help_text="Adresse du wallet crypto"
    )
    crypto_type = models.CharField(
        max_length=20,
        choices=[
            ("bitcoin", "Bitcoin (BTC)"),
            ("ethereum", "Ethereum (ETH)"),
            ("usdt", "USDT (Tether)"),
            ("usdc", "USDC"),
            ("tron", "TRON (TRX)"),
        ],
        blank=True,
        help_text="Type de cryptomonnaie"
    )
    crypto_network = models.CharField(
        max_length=20,
        choices=[
            ("bitcoin", "Bitcoin Network"),
            ("ethereum", "Ethereum Network (ERC-20)"),
            ("tron", "TRON Network (TRC-20)"),
            ("bsc", "Binance Smart Chain (BEP-20)"),
        ],
        blank=True,
        help_text="Réseau blockchain"
    )
    
    # Statut
    is_active = models.BooleanField(default=False, help_text="Compte activé pour retraits")
    is_verified = models.BooleanField(default=False, help_text="Compte vérifié par admin")
    
    # Notes
    admin_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Payout Account"
        verbose_name_plural = "Payout Accounts"
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["is_active"]),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_payment_method_display()}"


class CommissionSettings(models.Model):
    """
    Configuration des commissions et frais
    On prend un pourcentage sur chaque transaction
    """
    # Commission sur achat de roses (client achète)
    purchase_commission_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("10.00"),
        help_text="% de commission sur l'achat de roses (ex: 10% = 10.00)"
    )
    
    # Commission sur envoi de roses (client → fille)
    send_commission_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("20.00"),
        help_text="% de commission sur l'envoi de roses (ex: 20% = 20.00)"
    )
    
    # Frais de retrait (fille retire)
    withdrawal_fee_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("5.00"),
        help_text="% de frais sur le retrait (ex: 5% = 5.00)"
    )
    
    # Frais fixes
    withdrawal_fee_fixed = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("2.00"),
        help_text="Frais fixes de retrait en USD"
    )
    
    # Minimum de retrait
    min_withdrawal_roses = models.IntegerField(
        default=100,
        help_text="Minimum de roses pour pouvoir retirer"
    )
    
    # Taux de conversion Rose → USD
    rose_to_usd_rate = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        default=Decimal("0.10"),
        help_text="1 Rose = X USD (ex: 0.10 = $0.10 par rose)"
    )
    
    # Actif
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Commission Settings"
        verbose_name_plural = "Commission Settings"
    
    def __str__(self):
        return f"Commission Settings (Active: {self.is_active})"
    
    @classmethod
    def get_active(cls):
        """Obtenir les paramètres actifs"""
        return cls.objects.filter(is_active=True).first() or cls.objects.create()

