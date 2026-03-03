"""
Système de crédits "Roses" - Plateforme de flirt
Les utilisateurs achètent des Roses pour envoyer aux modèles
Les modèles reçoivent des Roses qu'ils peuvent retirer
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
from django.db.models import F, Sum
from django.db import transaction


class RoseCredit(models.Model):
    """
    Wallet de Roses pour chaque utilisateur
    1 Rose = 1 crédit (peut être converti en $ selon le taux)
    """
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name="rose_credit"
    )
    balance = models.IntegerField(default=0, help_text="Nombre de Roses disponibles")
    total_earned = models.IntegerField(default=0, help_text="Total de Roses gagnées (pour les modèles)")
    total_spent = models.IntegerField(default=0, help_text="Total de Roses dépensées (pour les clients)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Rose Credit"
        verbose_name_plural = "Rose Credits"
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["balance"]),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.balance} Roses"
    
    def add_roses(self, amount: int, description: str = ""):
        """Ajouter des Roses (atomic, thread-safe)"""
        with transaction.atomic():
            RoseCredit.objects.filter(id=self.id).update(
                balance=F('balance') + amount,
                total_earned=F('total_earned') + amount
            )
            self.refresh_from_db()
            
            # Créer la transaction
            RoseTransaction.objects.create(
                user=self.user,
                credit=self,
                transaction_type="earn",
                amount=amount,
                description=description,
                status="completed"
            )
    
    def spend_roses(self, amount: int, description: str = "") -> bool:
        """Dépenser des Roses (atomic, thread-safe)"""
        with transaction.atomic():
            # Lock la ligne
            credit = RoseCredit.objects.select_for_update().get(id=self.id)
            
            if credit.balance >= amount:
                RoseCredit.objects.filter(id=self.id).update(
                    balance=F('balance') - amount,
                    total_spent=F('total_spent') + amount
                )
                self.refresh_from_db()
                
                # Créer la transaction
                RoseTransaction.objects.create(
                    user=self.user,
                    credit=self,
                    transaction_type="spend",
                    amount=amount,
                    description=description,
                    status="completed"
                )
                return True
            return False
    
    def get_balance(self) -> int:
        """Obtenir le solde de Roses"""
        return self.balance


class RoseTransaction(models.Model):
    """
    Transaction de Roses
    Track toutes les transactions (envoi, réception, achat, retrait)
    """
    TRANSACTION_TYPE_CHOICES = [
        ("purchase", "Purchase"),  # Client achète des Roses
        ("send", "Send"),  # Client envoie des Roses à un modèle
        ("receive", "Receive"),  # Modèle reçoit des Roses
        ("earn", "Earn"),  # Modèle gagne des Roses (synonyme de receive)
        ("spend", "Spend"),  # Client dépense des Roses
        ("withdrawal", "Withdrawal"),  # Modèle retire des Roses (converti en $)
        ("refund", "Refund"),  # Remboursement
    ]
    
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("cancelled", "Cancelled"),
    ]
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name="rose_transactions"
    )
    credit = models.ForeignKey(
        RoseCredit, 
        on_delete=models.CASCADE, 
        related_name="transactions",
        null=True,
        blank=True
    )
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    amount = models.IntegerField(help_text="Nombre de Roses")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    description = models.TextField(blank=True)
    
    # Relations pour tracking
    recipient = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="received_rose_transactions",
        help_text="Modèle qui reçoit les Roses"
    )
    conversation = models.ForeignKey(
        'main.ChatConversation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="rose_transactions",
        help_text="Conversation liée à cette transaction"
    )
    
    # Tracking d'affiliation
    affiliate_code = models.CharField(
        max_length=50,
        blank=True,
        help_text="Code d'affiliation du client qui a acheté/envoyé"
    )
    affiliate_source = models.CharField(
        max_length=100,
        blank=True,
        help_text="Source UTM (utm_source)"
    )
    affiliate_medium = models.CharField(
        max_length=100,
        blank=True,
        help_text="Medium UTM (utm_medium)"
    )
    
    # Commission et frais
    commission_amount = models.IntegerField(
        default=0,
        help_text="Nombre de roses pris en commission par la plateforme"
    )
    net_amount = models.IntegerField(
        default=0,
        help_text="Nombre de roses net après commission (pour le destinataire)"
    )
    
    # Métadonnées
    payment_id = models.CharField(
        max_length=100, 
        blank=True, 
        help_text="ID du paiement Stripe si achat"
    )
    stripe_payment_intent_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="Stripe Payment Intent ID"
    )
    order_id = models.CharField(
        max_length=100, 
        unique=True, 
        null=True, 
        blank=True,
        help_text="ID unique de la transaction"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["recipient"]),
            models.Index(fields=["status"]),
            models.Index(fields=["transaction_type"]),
            models.Index(fields=["conversation"]),
            models.Index(fields=["order_id"]),
        ]
    
    def __str__(self):
        return f"{self.get_transaction_type_display()} - {self.user.username} - {self.amount} Roses"


class RoseWithdrawal(models.Model):
    """
    Demande de retrait de Roses par un modèle/agence
    Les Roses sont converties en $ selon le taux de change
    On reverse l'argent via notre processeur (pas Stripe Connect direct)
    """
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("rejected", "Rejected"),
        ("cancelled", "Cancelled"),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="rose_withdrawals"
    )
    roses_amount = models.IntegerField(help_text="Nombre de Roses à retirer")
    conversion_rate = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        default=Decimal("0.10"),
        help_text="Taux de conversion: 1 Rose = X $"
    )
    
    # Montants
    gross_usd_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Montant brut en USD avant frais"
    )
    withdrawal_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        help_text="Frais de retrait en USD"
    )
    net_usd_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Montant net en USD après frais (ce qu'on reverse)"
    )
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    
    # Vérification requise
    account_verified = models.BooleanField(
        default=False,
        help_text="Compte vérifié avant retrait"
    )
    payout_account = models.ForeignKey(
        'AccountVerification',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="withdrawals"
    )
    
    # Paiement processeur
    processor_payment_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="ID de la transaction de reversement (référence interne)"
    )
    processor_type = models.CharField(
        max_length=20,
        choices=[
            ("bank_transfer", "Bank Transfer (IBAN/SWIFT)"),
            ("crypto", "Cryptocurrency"),
        ],
        default="bank_transfer",
        help_text="Méthode de reversement utilisée"
    )
    
    # Détails du reversement
    transfer_reference = models.CharField(
        max_length=100,
        blank=True,
        help_text="Référence du virement bancaire ou hash de transaction crypto"
    )
    transfer_confirmation = models.TextField(
        blank=True,
        help_text="Preuve de transfert (screenshot, hash blockchain, etc.)"
    )
    
    # Tracking
    processed_at = models.DateTimeField(null=True, blank=True)
    processed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="processed_withdrawals",
        help_text="Admin qui a traité le retrait"
    )
    rejection_reason = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["status"]),
            models.Index(fields=["created_at"]),
        ]
    
    def __str__(self):
        return f"Withdrawal - {self.user.username} - {self.roses_amount} Roses - ${self.net_usd_amount}"
    
    def calculate_amounts(self):
        """Calculer les montants (brut, frais, net)"""
        from payments.models.account_verification import CommissionSettings
        
        settings = CommissionSettings.get_active()
        
        # Montant brut
        gross = Decimal(str(self.roses_amount)) * self.conversion_rate
        
        # Frais (pourcentage + fixe)
        fee_percent = (gross * settings.withdrawal_fee_percent) / Decimal("100.00")
        fee_fixed = settings.withdrawal_fee_fixed
        total_fee = fee_percent + fee_fixed
        
        # Montant net
        net = gross - total_fee
        
        return gross, total_fee, net
    
    def save(self, *args, **kwargs):
        """Auto-calculer les montants si pas définis"""
        if not self.gross_usd_amount:
            gross, fee, net = self.calculate_amounts()
            self.gross_usd_amount = gross
            self.withdrawal_fee = fee
            self.net_usd_amount = net
        super().save(*args, **kwargs)

