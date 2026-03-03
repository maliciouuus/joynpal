import requests
import logging
from decimal import Decimal
from typing import Dict, Any, Optional
from django.conf import settings
from .base_service import BasePaymentService

logger = logging.getLogger(__name__)

class CouvertureService(BasePaymentService):
    """Service pour l intégration Couverture PayGate (Pixcorn)"""
    
    def __init__(self):
        super().__init__()
        self.base_url = settings.PAYMENT_COUVERTURE_API_URL
        self.api_key = getattr(settings, 'PAYMENT_COUVERTURE_API_KEY', '')
        # Endpoints Pixcorn (selon doc officielle)
        self.create_endpoint = f"{self.base_url}/payments/api/create/"
        self.status_endpoint = f"{self.base_url}/payments/api/status/"  # À vérifier si existe
    
    def create_payment(self, amount: Decimal, user_id: int, **kwargs) -> Dict[str, Any]:
        """Créer un paiement Couverture"""
        try:
            # Générer un order ID unique
            order_id = self.generate_order_id(user_id)
            
            # Données pour l API Pixcorn selon la doc officielle
            payment_data = {
                "amount": float(amount),
                "currency": kwargs.get("currency", "USD"),
                "customer_email": kwargs.get("email", ""),
                "order_id": order_id,
                "webhook_url": f"{settings.SITE_URL}/payments/couverture-webhook/"
            }
            
            logger.info(f"🔵 Appel API Pixcorn: {self.create_endpoint}")
            logger.info(f"📤 Données envoyées: {payment_data}")
            
            # Headers avec authentification X-API-Key (selon doc Pixcorn)
            headers = {
                "Content-Type": "application/json",
                "X-API-Key": self.api_key
            }
            
            # Appel à l API Couverture/Pixcorn
            response = requests.post(
                self.create_endpoint,
                json=payment_data,
                headers=headers,
                timeout=30
            )
            
            logger.info(f"📥 Status Code: {response.status_code}")
            logger.info(f"📥 Réponse brute (200 premiers caractères): {response.text[:200]}")
            
            # Accept 200 OK ou 201 Created (Pixcorn retourne 201)
            if response.status_code in [200, 201]:
                try:
                    result = response.json()
                    
                    # Vérifier si Pixcorn indique un succès dans le JSON
                    if result.get("success") or "payment_url" in result:
                        logger.info(f"✅ Pixcorn Payment créé: {result.get('payment_id')}")
                        return {
                            "success": True,
                            "payment_id": result.get("payment_id"),
                            "payment_url": result.get("payment_url"),
                            "order_id": order_id,
                            "amount": amount
                        }
                    else:
                        logger.warning(f"⚠️ Réponse avec success=false: {result}")
                        return {
                            "success": False,
                            "error": result.get("message", "Payment creation failed")
                        }
                        
                except ValueError as json_error:
                    logger.error(f"❌ Réponse non-JSON reçue: {response.text[:500]}")
                    return {
                        "success": False,
                        "error": f"API ne renvoie pas du JSON valide. Réponse: {response.text[:200]}"
                    }
            else:
                logger.error(f"❌ Erreur HTTP {response.status_code}: {response.text[:500]}")
                return {
                    "success": False,
                    "error": f"Erreur API Pixcorn: {response.status_code} - {response.text[:200]}"
                }
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erreur réseau Couverture: {str(e)}")
            return {
                "success": False,
                "error": f"Erreur de connexion à l'API: {str(e)}"
            }
        except Exception as e:
            logger.error(f"❌ Erreur Couverture create_payment: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def check_payment_status(self, payment_id: str) -> Dict[str, Any]:
        """Vérifier le statut d un paiement Couverture/Pixcorn"""
        try:
            headers = {
                "X-API-Key": self.api_key
            }
            response = requests.get(
                f"{self.status_endpoint}{payment_id}",
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "success": True,
                    "status": result.get("status", "unknown"),
                    "amount": result.get("amount"),
                    "paid": result.get("status") == "completed"
                }
            else:
                return {
                    "success": False,
                    "error": f"Erreur API: {response.status_code}"
                }
                
        except Exception as e:
            self.logger.error(f"Erreur Couverture check_status: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def process_webhook(self, data: Dict[str, Any]) -> bool:
        """Traiter un webhook Couverture/Pixcorn"""
        try:
            from ..models import CouverturePayment, Payment
            from main.affiliate_service import AffiliateService
            
            event = data.get("event")
            payment_id = data.get("payment_id")
            
            if event == "payment.paid":
                order_id = data.get("merchant_order_id")
                payout_amount = data.get("payout_amount")
                status = data.get("status")
                
                logger.info(f"✅ Pixcorn Payment Paid: {payment_id} - Order: {order_id} - Amount: {payout_amount}")
                
                # Mettre à jour le statut du paiement dans la DB
                try:
                    couverture_payment = CouverturePayment.objects.select_related('payment', 'payment__user').get(
                        couverture_payment_id=payment_id
                    )
                    
                    # ✅ IDEMPOTENCE: Vérifier si déjà traité
                    payment = couverture_payment.payment
                    if payment.is_already_processed():
                        logger.warning(f"⚠️ Webhook already processed for payment {order_id}")
                        return True  # Retourner success pour éviter retry
                    
                    couverture_payment.couverture_status = "completed"
                    couverture_payment.save()
                    
                    # Mettre à jour le paiement de base
                    payment.status = "completed"
                    payment.mark_as_processed()  # Marquer comme traité
                    payment.save()
                    
                    logger.info(f"✅ Payment {order_id} marked as completed")
                    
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
                            amount=payout_amount or payment.amount,
                            description=f"Payment completed: {order_id}",
                            provider="couverture"
                        )
                        logger.info(f"✅ Wallet credited for user {payment.user.id}: ${payout_amount or payment.amount}")
                    
                    # Notifier EscortDollars de la transaction
                    if payment.user:
                        AffiliateService.notify_transaction(
                            user=payment.user,
                            amount=payout_amount or payment.amount,
                            transaction_type="deposit"
                        )
                        logger.info(f"✅ EscortDollars notification sent for user {payment.user.id}")
                    
                except CouverturePayment.DoesNotExist:
                    logger.error(f"❌ CouverturePayment not found: {payment_id}")
                    return False
                except Exception as e:
                    logger.error(f"❌ Unexpected error processing webhook: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    return False
            
            elif event == "payment.failed":
                logger.warning(f"⚠️ Pixcorn Payment Failed: {payment_id}")
                try:
                    couverture_payment = CouverturePayment.objects.get(couverture_payment_id=payment_id)
                    couverture_payment.couverture_status = "failed"
                    couverture_payment.save()
                    
                    payment = couverture_payment.payment
                    payment.status = "failed"
                    payment.save()
                    
                    logger.info(f"✅ Payment {payment.order_id} marked as failed")
                    return True
                    
                except CouverturePayment.DoesNotExist:
                    logger.error(f"❌ CouverturePayment not found: {payment_id}")
                    return False
                except Exception as e:
                    logger.error(f"❌ Unexpected error: {str(e)}")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Couverture webhook error: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
