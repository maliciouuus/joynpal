import requests
import logging
import json
from decimal import Decimal
from typing import Dict, Any, Optional
from django.conf import settings
from .base_service import BasePaymentService
from ..models import Payment, BTCPayPayment, PaymentMethod

logger = logging.getLogger(__name__)

class BTCPayService(BasePaymentService):
    """Service pour l intégration BTCPay"""
    
    def __init__(self):
        super().__init__()
        self.api_url = settings.BTCPAY_API_URL.rstrip("/")
        self.api_key = settings.BTCPAY_API_KEY
        self.store_id = settings.BTCPAY_STORE_ID
        self.webhook_secret = settings.BTCPAY_WEBHOOK_SECRET
        
        if not all([self.api_url, self.api_key, self.store_id]):
            raise ValueError("Configuration BTCPay manquante")
    
    def create_payment(self, amount: Decimal, user_id: int, **kwargs) -> Dict[str, Any]:
        """Créer un paiement BTCPay"""
        try:
            # Générer un order ID unique
            order_id = self.generate_order_id(user_id)
            
            # Données pour l API BTCPay
            invoice_data = {
                "amount": str(amount),
                "currency": "USD",
                "orderId": order_id,
                "description": kwargs.get("description", "Payment via BTCPay"),
                "buyerEmail": kwargs.get("email", ""),
                "redirectURL": kwargs.get("redirect_url", ""),
                "webhookURL": f"{settings.SITE_URL}/webhooks/btcpay/",
                "expirationTime": 3600,  # 1 heure
            }
            
            # Appel à l API BTCPay
            response = self._make_request("POST", f"/api/v1/stores/{self.store_id}/invoices", invoice_data)
            
            if response and response.get("id"):
                return {
                    "success": True,
                    "payment_id": response["id"],
                    "payment_url": response["checkoutLink"],
                    "order_id": order_id,
                    "amount": amount,
                    "currency": "USD"
                }
            else:
                return {
                    "success": False,
                    "error": "Erreur lors de la création du paiement BTCPay"
                }
                
        except Exception as e:
            self.logger.error(f"Erreur BTCPay create_payment: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def check_payment_status(self, payment_id: str) -> Dict[str, Any]:
        """Vérifier le statut d un paiement BTCPay"""
        try:
            response = self._make_request("GET", f"/api/v1/stores/{self.store_id}/invoices/{payment_id}")
            
            if response:
                return {
                    "success": True,
                    "status": response.get("status", "Unknown"),
                    "amount": response.get("amount"),
                    "currency": response.get("currency"),
                    "paid": response.get("status") == "Settled"
                }
            else:
                return {
                    "success": False,
                    "error": "Paiement non trouvé"
                }
                
        except Exception as e:
            self.logger.error(f"Erreur BTCPay check_status: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def process_webhook(self, data: Dict[str, Any]) -> bool:
        """Traiter un webhook BTCPay"""
        try:
            from main.affiliate_service import AffiliateService
            
            invoice_id = data.get("invoiceId")
            status = data.get("type")
            
            if not invoice_id or not status:
                return False
            
            logger.info(f"✅ BTCPay Webhook: {invoice_id} - Status: {status}")
            
            # Si le paiement est complété (Settled)
            if status in ["InvoiceSettled", "InvoicePaymentSettled"]:
                try:
                    # Récupérer le paiement BTCPay
                    btcpay_payment = BTCPayPayment.objects.select_related('payment', 'payment__user').get(
                        btcpay_invoice_id=invoice_id
                    )
                    
                    # ✅ IDEMPOTENCE: Vérifier si déjà traité
                    payment = btcpay_payment.payment
                    if payment.is_already_processed():
                        logger.warning(f"⚠️ Webhook already processed for payment {payment.order_id}")
                        return True  # Retourner success pour éviter retry
                    
                    # Mettre à jour le statut
                    btcpay_payment.btcpay_status = "Settled"
                    btcpay_payment.save()
                    
                    payment.status = "completed"
                    payment.mark_as_processed()  # Marquer comme traité
                    payment.save()
                    
                    logger.info(f"✅ Payment {payment.order_id} marked as completed")
                    
                    # ✅ TRAITER LES LIENS DE PAIEMENT
                    from ..services.payment_link_service import PaymentLinkService
                    payment_link_service = PaymentLinkService()
                    link_result = payment_link_service.process_payment_link_completion(payment)
                    
                    if link_result.get('is_payment_link') and link_result.get('success'):
                        logger.info(f"✅ Payment link processed: {link_result.get('payment_link_id')} - Creator credited: ${link_result.get('net_amount')}")
                    elif not link_result.get('is_payment_link'):
                        # Ce n'est pas un paiement via lien, créditer le wallet du client (achat de roses)
                        from ..services.wallet_service import WalletService
                        wallet_service = WalletService()
                        wallet_service.add_funds(
                            user=payment.user,
                            amount=payment.amount,
                            description=f"Payment completed: {payment.order_id}",
                            provider="btcpay"
                        )
                        logger.info(f"✅ Wallet credited for user {payment.user.id}: ${payment.amount}")
                    
                    # ✅ ESCORTDOLLARS: Notifier la transaction
                    if payment.user:
                        AffiliateService.notify_transaction(
                            user=payment.user,
                            amount=payment.amount,
                            transaction_type="deposit"
                        )
                        logger.info(f"✅ EscortDollars notification sent for user {payment.user.id}")
                    
                except BTCPayPayment.DoesNotExist:
                    logger.error(f"❌ BTCPayPayment not found: {invoice_id}")
                    return False
                except Exception as e:
                    logger.error(f"❌ Unexpected error processing webhook: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    return False
            
            # Si le paiement a échoué
            elif status in ["InvoiceExpired", "InvoiceInvalid"]:
                try:
                    btcpay_payment = BTCPayPayment.objects.get(btcpay_invoice_id=invoice_id)
                    btcpay_payment.btcpay_status = "Expired"
                    btcpay_payment.save()
                    
                    payment = btcpay_payment.payment
                    payment.status = "failed"
                    payment.save()
                    
                    logger.info(f"✅ Payment {payment.order_id} marked as failed")
                    return True
                    
                except BTCPayPayment.DoesNotExist:
                    logger.error(f"❌ BTCPayPayment not found: {invoice_id}")
                    return False
                except Exception as e:
                    logger.error(f"❌ Unexpected error: {str(e)}")
                    return False
            
            # Mettre à jour le statut du paiement
            self.log_payment_event("webhook_received", invoice_id, status=status)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur BTCPay webhook: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Optional[Dict]:
        """Faire une requête à l API BTCPay"""
        url = f"{self.api_url}{endpoint}"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"token {self.api_key}"
        }
        
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                self.logger.error(f"Erreur API BTCPay: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            self.logger.error(f"Erreur requête BTCPay: {str(e)}")
            return None
