"""
Service pour gérer les Roses (crédits)
- Achat de Roses (client)
- Envoi de Roses (client → fille)
- Commission automatique
- Tracking d'affiliation
"""
import logging
import secrets
from decimal import Decimal
from typing import Dict, Any, Optional
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Sum, Count
from django.utils import timezone
from ..models.rose_credit import RoseCredit, RoseTransaction
from ..models.account_verification import CommissionSettings

logger = logging.getLogger(__name__)


class RoseService:
    """Service pour gérer les transactions de Roses"""
    
    def __init__(self):
        self.logger = logger
    
    def get_or_create_credit(self, user: User) -> RoseCredit:
        """Obtenir ou créer un wallet de Roses pour un utilisateur"""
        credit, created = RoseCredit.objects.get_or_create(user=user)
        if created:
            self.logger.info(f"RoseCredit créé pour {user.username}")
        return credit
    
    def purchase_roses(
        self,
        user: User,
        roses_amount: int,
        stripe_payment_intent_id: str,
        affiliate_code: str = "",
        affiliate_source: str = "",
        affiliate_medium: str = ""
    ) -> Dict[str, Any]:
        """
        Client achète des Roses
        On encaisse via Stripe, on prend commission, on crédite le client
        """
        try:
            with transaction.atomic():
                settings = CommissionSettings.get_active()
                
                # Calculer la commission
                commission = int((roses_amount * settings.purchase_commission_percent) / Decimal("100.00"))
                net_roses = roses_amount - commission
                
                # Créer le wallet si nécessaire
                credit = self.get_or_create_credit(user)
                
                # Créditer les roses (net après commission)
                credit.add_roses(net_roses, f"Purchase {roses_amount} roses (commission: {commission})")
                
                # Créer la transaction
                order_id = f"rose_purchase_{user.id}_{int(timezone.now().timestamp())}_{secrets.token_hex(4)}"
                trans = RoseTransaction.objects.create(
                    user=user,
                    credit=credit,
                    transaction_type="purchase",
                    amount=roses_amount,
                    commission_amount=commission,
                    net_amount=net_roses,
                    status="completed",
                    description=f"Purchase of {roses_amount} roses",
                    stripe_payment_intent_id=stripe_payment_intent_id,
                    order_id=order_id,
                    affiliate_code=affiliate_code,
                    affiliate_source=affiliate_source,
                    affiliate_medium=affiliate_medium
                )
                
                # Track affiliation
                if affiliate_code:
                    self._track_affiliate_purchase(user, roses_amount, affiliate_code, trans.id)
                
                self.logger.info(f"✅ Roses achetées: {user.username} - {roses_amount} roses (net: {net_roses}, commission: {commission})")
                
                return {
                    "success": True,
                    "transaction_id": trans.id,
                    "roses_credited": net_roses,
                    "commission": commission
                }
                
        except Exception as e:
            self.logger.error(f"❌ Erreur achat roses: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def send_roses(
        self,
        sender: User,
        recipient: User,
        roses_amount: int,
        conversation_id: Optional[int] = None,
        description: str = ""
    ) -> Dict[str, Any]:
        """
        Client envoie des Roses à une fille
        On prend commission, on crédite la fille (net)
        """
        try:
            with transaction.atomic():
                settings = CommissionSettings.get_active()
                
                # Vérifier le solde du client
                sender_credit = self.get_or_create_credit(sender)
                if sender_credit.balance < roses_amount:
                    return {
                        "success": False,
                        "error": "Insufficient roses balance",
                        "balance": sender_credit.balance,
                        "required": roses_amount
                    }
                
                # Calculer la commission
                commission = int((roses_amount * settings.send_commission_percent) / Decimal("100.00"))
                net_roses = roses_amount - commission
                
                # Débiter le client
                sender_credit.spend_roses(roses_amount, f"Sent {roses_amount} roses to {recipient.username}")
                
                # Convertir les Roses reçues en USD et créditer le my_wallet de la fille
                from ..services.wallet_service import WalletService
                usd_amount = Decimal(str(net_roses)) * settings.rose_to_usd_rate
                wallet_service = WalletService()
                wallet_service.add_funds(
                    user=recipient,
                    amount=usd_amount,
                    description=f"Received {roses_amount} roses from {sender.username} (net: {net_roses} roses = ${usd_amount})",
                    provider="roses"
                )
                
                # Garder trace dans RoseCredit pour historique (mais le solde réel est dans my_wallet)
                recipient_credit = self.get_or_create_credit(recipient)
                recipient_credit.add_roses(net_roses, f"Received {roses_amount} roses from {sender.username} (net: {net_roses}, converted to ${usd_amount} in wallet)")
                
                # Lier la conversation si fournie
                conversation_obj = None
                if conversation_id:
                    try:
                        from main.models.chat import ChatConversation
                        conversation_obj = ChatConversation.objects.get(id=conversation_id)
                    except:
                        pass
                
                # Créer transaction pour le client
                order_id_send = f"rose_send_{sender.id}_{recipient.id}_{int(timezone.now().timestamp())}_{secrets.token_hex(4)}"
                trans_send = RoseTransaction.objects.create(
                    user=sender,
                    credit=sender_credit,
                    transaction_type="send",
                    amount=roses_amount,
                    commission_amount=commission,
                    net_amount=net_roses,
                    status="completed",
                    recipient=recipient,
                    conversation=conversation_obj,
                    description=description or f"Sent {roses_amount} roses to {recipient.username}",
                    order_id=order_id_send
                )
                
                # Créer transaction pour la fille
                order_id_receive = f"rose_receive_{recipient.id}_{sender.id}_{int(timezone.now().timestamp())}_{secrets.token_hex(4)}"
                trans_receive = RoseTransaction.objects.create(
                    user=recipient,
                    credit=recipient_credit,
                    transaction_type="receive",
                    amount=roses_amount,
                    commission_amount=commission,
                    net_amount=net_roses,
                    status="completed",
                    recipient=recipient,
                    conversation=conversation_obj,
                    description=f"Received {roses_amount} roses from {sender.username}",
                    order_id=order_id_receive
                )
                
                self.logger.info(f"✅ Roses envoyées: {sender.username} → {recipient.username} - {roses_amount} roses (net: {net_roses}, commission: {commission})")
                
                return {
                    "success": True,
                    "transaction_id": trans_send.id,
                    "roses_sent": roses_amount,
                    "roses_received": net_roses,
                    "commission": commission
                }
                
        except Exception as e:
            self.logger.error(f"❌ Erreur envoi roses: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_balance(self, user: User) -> int:
        """Obtenir le solde de Roses d'un utilisateur"""
        credit = self.get_or_create_credit(user)
        return credit.get_balance()
    
    def get_earnings(self, user: User) -> Dict[str, Any]:
        """Obtenir les gains totaux d'une fille"""
        credit = self.get_or_create_credit(user)
        
        # Transactions reçues
        received = RoseTransaction.objects.filter(
            user=user,
            transaction_type__in=["receive", "earn"],
            status="completed"
        ).aggregate(
            total_roses=Sum('net_amount'),
            total_transactions=Count('id')
        )
        
        return {
            "total_earned_roses": credit.total_earned,
            "current_balance": credit.balance,
            "total_received": received['total_roses'] or 0,
            "total_transactions": received['total_transactions'] or 0
        }
    
    def _track_affiliate_purchase(self, user: User, amount: int, affiliate_code: str, transaction_id: int):
        """Tracker l'achat pour l'affiliation"""
        try:
            from main.affiliate_service import AffiliateService
            
            # Notifier l'affiliation
            AffiliateService.notify_transaction(
                user=user,
                amount=Decimal(str(amount)),
                transaction_type="rose_purchase",
                metadata={
                    "affiliate_code": affiliate_code,
                    "transaction_id": transaction_id,
                    "roses_amount": amount
                }
            )
            
            self.logger.info(f"✅ Affiliation trackée: {affiliate_code} - {amount} roses")
            
        except Exception as e:
            self.logger.warning(f"⚠️ Erreur tracking affiliation: {str(e)}")

