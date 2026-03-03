import logging
from decimal import Decimal
from typing import Dict, Any, Optional
from django.contrib.auth.models import User
from ..models import UserWallet, WalletTransaction

logger = logging.getLogger(__name__)

class WalletService:
    """Service pour la gestion des wallets utilisateurs"""
    
    def __init__(self):
        self.logger = logger
    
    def get_or_create_wallet(self, user: User) -> UserWallet:
        """Obtenir ou créer un wallet pour un utilisateur"""
        wallet, created = UserWallet.objects.get_or_create(user=user)
        if created:
            self.logger.info(f"Wallet créé pour l utilisateur {user.username}")
        return wallet
    
    def add_funds(self, user: User, amount: Decimal, description: str = "", provider: str = "internal") -> bool:
        """Ajouter des fonds au wallet d un utilisateur"""
        try:
            from main.affiliate_service import AffiliateService
            
            wallet = self.get_or_create_wallet(user)
            
            # Créer la transaction
            transaction = WalletTransaction.objects.create(
                user=user,
                wallet=wallet,
                transaction_type="deposit",
                amount=amount,
                description=description,
                provider=provider,
                status="completed"
            )
            
            # Ajouter les fonds
            wallet.add_funds(amount)
            
            self.logger.info(f"Fonds ajoutés: {amount} pour {user.username}")
            
            # ✅ ESCORTDOLLARS: Notifier la transaction (uniquement si ce n'est pas un transfert interne)
            if provider != "internal" and amount > 0:
                try:
                    AffiliateService.notify_transaction(
                        user=user,
                        amount=amount,
                        transaction_type="deposit"
                    )
                    self.logger.info(f"✅ EscortDollars notification sent for user {user.id}")
                except Exception as e:
                    self.logger.warning(f"⚠️ Failed to notify EscortDollars: {str(e)}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur ajout fonds: {str(e)}")
            return False
    
    def deduct_funds(self, user: User, amount: Decimal, description: str = "") -> bool:
        """Déduire des fonds du wallet d un utilisateur"""
        try:
            wallet = self.get_or_create_wallet(user)
            
            if wallet.balance < amount:
                self.logger.warning(f"Fonds insuffisants pour {user.username}: {wallet.balance} < {amount}")
                return False
            
            # Créer la transaction
            transaction = WalletTransaction.objects.create(
                user=user,
                wallet=wallet,
                transaction_type="spend",
                amount=amount,
                description=description,
                provider="internal",
                status="completed"
            )
            
            # Déduire les fonds
            wallet.deduct_funds(amount)
            
            self.logger.info(f"Fonds déduits: {amount} pour {user.username}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur déduction fonds: {str(e)}")
            return False
    
    def get_balance(self, user: User) -> Decimal:
        """Obtenir le solde du wallet d un utilisateur"""
        wallet = self.get_or_create_wallet(user)
        return wallet.get_balance()
    
    def get_transactions(self, user: User, limit: int = 50) -> list:
        """Obtenir les transactions d un utilisateur"""
        return WalletTransaction.objects.filter(user=user).order_by("-created_at")[:limit]
    
    def create_transaction(self, user: User, transaction_type: str, amount: Decimal, 
                          description: str = "", provider: str = "internal", 
                          provider_payment_id: str = "", order_id: str = "") -> Optional[WalletTransaction]:
        """Créer une transaction"""
        try:
            wallet = self.get_or_create_wallet(user)
            
            transaction = WalletTransaction.objects.create(
                user=user,
                wallet=wallet,
                transaction_type=transaction_type,
                amount=amount,
                description=description,
                provider=provider,
                provider_payment_id=provider_payment_id,
                order_id=order_id,
                status="pending"
            )
            
            return transaction
            
        except Exception as e:
            self.logger.error(f"Erreur création transaction: {str(e)}")
            return None
