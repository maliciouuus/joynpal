"""
Service pour gérer les paiements via liens de paiement
Crédite automatiquement le créateur du lien après paiement
"""
import logging
from decimal import Decimal
from typing import Dict, Any, Optional
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from ..models import Payment
from ..models.payment_link import PaymentLink
from ..models.account_verification import CommissionSettings
from .wallet_service import WalletService

logger = logging.getLogger(__name__)


class PaymentLinkService:
    """Service pour gérer les paiements via liens de paiement"""
    
    def __init__(self):
        self.logger = logger
        self.wallet_service = WalletService()
    
    def process_payment_link_completion(self, payment: Payment) -> Dict[str, Any]:
        """
        Traiter un paiement complété via un lien de paiement
        - Applique les commissions
        - Crédite le wallet du créateur
        - Marque le lien comme utilisé
        """
        try:
            # Vérifier si ce paiement est lié à un PaymentLink
            try:
                payment_link = PaymentLink.objects.get(payment=payment)
            except PaymentLink.DoesNotExist:
                # Ce n'est pas un paiement via lien, rien à faire
                return {
                    "success": True,
                    "is_payment_link": False,
                    "message": "Not a payment link payment"
                }
            
            # Vérifier que le lien n'a pas déjà été traité
            if payment_link.status == 'used':
                self.logger.warning(f"⚠️ Payment link {payment_link.link_id} already processed")
                return {
                    "success": True,
                    "is_payment_link": True,
                    "already_processed": True
                }
            
            with transaction.atomic():
                settings = CommissionSettings.get_active()
                
                # Récupérer le créateur du lien
                creator = payment_link.creator
                
                # Calculer la commission (commission sur paiement direct)
                # On peut utiliser send_commission_percent ou créer un nouveau paramètre
                # Pour l'instant, utilisons send_commission_percent
                commission_percent = settings.send_commission_percent
                commission_amount = (payment.amount * commission_percent) / Decimal("100.00")
                net_amount = payment.amount - commission_amount
                
                # Créditer le wallet du créateur (net après commission)
                success = self.wallet_service.add_funds(
                    user=creator,
                    amount=net_amount,
                    description=f"Payment via link: {payment_link.title or payment_link.link_id} (${payment.amount} - commission ${commission_amount} = ${net_amount})",
                    provider="payment_link"
                )
                
                if not success:
                    raise Exception("Failed to add funds to creator wallet")
                
                # Marquer le lien comme utilisé
                payment_link.mark_as_used(payment)
                
                # Créer une transaction de tracking (optionnel, pour historique)
                from ..models.rose_credit import RoseTransaction
                try:
                    # Convertir USD en roses pour le tracking (optionnel)
                    roses_equivalent = int(net_amount / settings.rose_to_usd_rate)
                    
                    # Créer transaction pour historique
                    RoseTransaction.objects.create(
                        user=creator,
                        transaction_type="receive",
                        amount=roses_equivalent,
                        net_amount=roses_equivalent,
                        status="completed",
                        description=f"Payment link payment: ${net_amount} (equivalent to {roses_equivalent} roses)",
                        order_id=f"payment_link_{payment_link.link_id}_{payment.order_id}"
                    )
                except Exception as e:
                    self.logger.warning(f"⚠️ Failed to create tracking transaction: {str(e)}")
                
                self.logger.info(
                    f"✅ Payment link processed: {payment_link.link_id} - "
                    f"Creator: {creator.username} - "
                    f"Amount: ${payment.amount} - "
                    f"Commission: ${commission_amount} - "
                    f"Net: ${net_amount}"
                )
                
                return {
                    "success": True,
                    "is_payment_link": True,
                    "creator_id": creator.id,
                    "amount": float(payment.amount),
                    "commission": float(commission_amount),
                    "net_amount": float(net_amount),
                    "payment_link_id": payment_link.link_id
                }
                
        except PaymentLink.DoesNotExist:
            return {
                "success": True,
                "is_payment_link": False
            }
        except Exception as e:
            self.logger.error(f"❌ Erreur traitement payment link: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "error": str(e)
            }

