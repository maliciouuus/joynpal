from typing import Dict, Any
from decimal import Decimal
from django.contrib.auth.models import User
from .btcpay_service import BTCPayService
from .couverture_service import CouvertureService
from .wallet_service import WalletService
from ..models import Payment, PaymentMethod, BTCPayPayment, CouverturePayment
import logging
import uuid
import time

logger = logging.getLogger(__name__)

class PaymentServiceFactory:
    """Factory pour gérer les différents services de paiement"""
    
    def __init__(self):
        self.btcpay_service = BTCPayService()
        self.couverture_service = CouvertureService()
        self.wallet_service = WalletService()
    
    def create_payment(self, provider: str, amount: Decimal, user: User, **kwargs) -> Dict[str, Any]:
        """Créer un paiement avec le provider spécifié"""
        try:
            # ✅ VALIDATION: Montants min/max
            MIN_AMOUNT = Decimal("10.00")
            MAX_AMOUNT = Decimal("10000.00")
            
            if amount < MIN_AMOUNT:
                return {
                    "success": False,
                    "error": f"Minimum payment amount is ${MIN_AMOUNT}"
                }
            
            if amount > MAX_AMOUNT:
                return {
                    "success": False,
                    "error": f"Maximum payment amount is ${MAX_AMOUNT}"
                }
            
            # Obtenir la méthode de paiement
            payment_method = PaymentMethod.objects.get(name=provider)
            
            # Générer un order ID VRAIMENT unique (cryptographically secure)
            import secrets
            timestamp = int(time.time())
            unique_id = secrets.token_hex(8)  # 16 caractères hex (cryptographically secure)
            order_id = f"order_{user.id}_{payment_method.name}_{timestamp}_{unique_id}"
            
            # Créer le paiement de base
            payment = Payment.objects.create(
                user=user,
                amount=amount,
                payment_method=payment_method,
                order_id=order_id,
                description=kwargs.get("description", f"Payment via {provider}"),
                status="pending"
            )
            
            # Créer le paiement spécifique selon le provider
            if provider == "btcpay":
                return self._create_btcpay_payment(payment, amount, user, **kwargs)
            elif provider == "couverture":
                return self._create_couverture_payment(payment, amount, user, **kwargs)
            else:
                return {"success": False, "error": f"Provider {provider} non supporté"}
                
        except Exception as e:
            logger.error(f"Erreur création paiement: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _create_btcpay_payment(self, payment: Payment, amount: Decimal, user: User, **kwargs) -> Dict[str, Any]:
        """Créer un paiement BTCPay"""
        try:
            # Appeler le service BTCPay
            result = self.btcpay_service.create_payment(amount, user.id, **kwargs)
            
            if result["success"]:
                # Créer l enregistrement BTCPay
                btcpay_payment = BTCPayPayment.objects.create(
                    payment=payment,
                    invoice_id=result["payment_id"],
                    invoice_url=result["payment_url"],
                    crypto_currency="BTC"
                )
                
                return {
                    "success": True,
                    "payment_id": result["payment_id"],
                    "payment_url": result["payment_url"],
                    "order_id": payment.order_id
                }
            else:
                payment.status = "failed"
                payment.save()
                return result
                
        except Exception as e:
            logger.error(f"Erreur BTCPay: {str(e)}")
            payment.status = "failed"
            payment.save()
            return {"success": False, "error": str(e)}
    
    def _create_couverture_payment(self, payment: Payment, amount: Decimal, user: User, **kwargs) -> Dict[str, Any]:
        """Créer un paiement Couverture"""
        try:
            # Appeler le service Couverture
            result = self.couverture_service.create_payment(amount, user.id, **kwargs)
            
            if result["success"]:
                # Créer l enregistrement Couverture
                couverture_payment = CouverturePayment.objects.create(
                    payment=payment,
                    couverture_payment_id=result["payment_id"],
                    payment_url=result["payment_url"]
                )
                
                return {
                    "success": True,
                    "payment_id": result["payment_id"],
                    "payment_url": result["payment_url"],
                    "order_id": payment.order_id
                }
            else:
                payment.status = "failed"
                payment.save()
                return result
                
        except Exception as e:
            logger.error(f"Erreur Couverture: {str(e)}")
            payment.status = "failed"
            payment.save()
            return {"success": False, "error": str(e)}
    
    def process_webhook(self, provider: str, data: Dict[str, Any]) -> bool:
        """Traiter un webhook selon le provider"""
        try:
            if provider == "btcpay":
                return self.btcpay_service.process_webhook(data)
            elif provider == "couverture":
                return self.couverture_service.process_webhook(data)
            else:
                logger.error(f"Provider webhook non supporté: {provider}")
                return False
                
        except Exception as e:
            logger.error(f"Erreur webhook {provider}: {str(e)}")
            return False
    
    def get_available_providers(self) -> list:
        """Obtenir la liste des providers disponibles"""
        return PaymentMethod.objects.filter(is_active=True).values_list("name", flat=True)
