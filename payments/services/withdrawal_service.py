"""
Service pour gérer les retraits de Roses
- Vérification KYC obligatoire
- Calcul des frais
- Traitement des retraits (IBAN ou Crypto)
"""
import logging
from decimal import Decimal
from typing import Dict, Any, Optional
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from django.db import models
from ..models.rose_credit import RoseCredit, RoseWithdrawal, RoseTransaction
from ..models.account_verification import AccountVerification, PayoutAccount, CommissionSettings

logger = logging.getLogger(__name__)


class WithdrawalService:
    """Service pour gérer les retraits de Roses"""
    
    def __init__(self):
        self.logger = logger
    
    def can_request_withdrawal(self, user: User) -> Dict[str, Any]:
        """
        Vérifier si l'utilisateur peut demander un retrait
        Doit avoir: KYC vérifié + PayoutAccount configuré + Solde suffisant
        """
        try:
            # Vérifier KYC
            try:
                kyc = user.account_verification
                if not kyc.is_verified():
                    return {
                        "can_withdraw": False,
                        "reason": "kyc_not_verified",
                        "message": "Votre compte doit être vérifié (KYC) avant de pouvoir retirer"
                    }
            except AccountVerification.DoesNotExist:
                return {
                    "can_withdraw": False,
                    "reason": "kyc_not_started",
                    "message": "Vous devez compléter la vérification de votre compte (KYC)"
                }
            
            # Vérifier PayoutAccount
            try:
                payout = user.payout_account
                if not payout.is_active or not payout.is_verified:
                    return {
                        "can_withdraw": False,
                        "reason": "payout_not_configured",
                        "message": "Vous devez configurer votre compte de retrait"
                    }
            except PayoutAccount.DoesNotExist:
                return {
                    "can_withdraw": False,
                    "reason": "payout_not_setup",
                    "message": "Vous devez configurer votre compte de retrait (IBAN ou Crypto)"
                }
            
            # Vérifier solde minimum dans my_wallet (USD)
            from ..models import UserWallet
            from ..services.wallet_service import WalletService
            wallet_service = WalletService()
            wallet = wallet_service.get_or_create_wallet(user)
            settings = CommissionSettings.get_active()
            
            # Convertir le minimum de roses en USD
            min_usd = Decimal(str(settings.min_withdrawal_roses)) * settings.rose_to_usd_rate
            
            if wallet.balance < min_usd:
                return {
                    "can_withdraw": False,
                    "reason": "insufficient_balance",
                    "message": f"Solde minimum requis: ${min_usd} (équivalent à {settings.min_withdrawal_roses} Roses)",
                    "balance": wallet.balance,
                    "minimum": min_usd
                }
            
            return {
                "can_withdraw": True,
                "balance": float(wallet.balance),
                "minimum": float(min_usd),
                "minimum_roses": settings.min_withdrawal_roses
            }
            
        except Exception as e:
            self.logger.error(f"Erreur vérification retrait: {str(e)}")
            return {
                "can_withdraw": False,
                "reason": "error",
                "message": str(e)
            }
    
    def request_withdrawal(
        self,
        user: User,
        roses_amount: int
    ) -> Dict[str, Any]:
        """
        Fille demande un retrait de Roses
        Crée une demande de retrait en attente de traitement admin
        """
        try:
            # Vérifier les conditions
            check = self.can_request_withdrawal(user)
            if not check["can_withdraw"]:
                return {
                    "success": False,
                    "error": check.get("message", "Cannot withdraw")
                }
            
            # Vérifier le solde dans my_wallet (USD)
            from ..models import UserWallet
            from ..services.wallet_service import WalletService
            wallet_service = WalletService()
            wallet = wallet_service.get_or_create_wallet(user)
            
            # Convertir roses_amount en USD (pour compatibilité avec l'interface)
            settings = CommissionSettings.get_active()
            conversion_rate = settings.rose_to_usd_rate
            usd_amount = Decimal(str(roses_amount)) * conversion_rate
            
            if wallet.balance < usd_amount:
                return {
                    "success": False,
                    "error": "Solde insuffisant dans votre wallet",
                    "balance": float(wallet.balance),
                    "requested": float(usd_amount)
                }
            
            # Calculer les frais
            fee_percent = (usd_amount * settings.withdrawal_fee_percent) / Decimal("100.00")
            fee_fixed = settings.withdrawal_fee_fixed
            total_fee = fee_percent + fee_fixed
            net_usd = usd_amount - total_fee
            
            # Récupérer le PayoutAccount
            payout = user.payout_account
            
            # Créer la demande de retrait
            withdrawal = RoseWithdrawal.objects.create(
                user=user,
                roses_amount=roses_amount,  # Gardé pour référence/historique
                conversion_rate=conversion_rate,
                gross_usd_amount=usd_amount,
                withdrawal_fee=total_fee,
                net_usd_amount=net_usd,
                status="pending",
                account_verified=True,
                payout_account=user.account_verification,
                processor_type=payout.payment_method
            )
            
            # Déduire directement du wallet USD
            wallet.deduct_funds(usd_amount)
            
            # Créer transaction wallet
            from ..models import WalletTransaction
            WalletTransaction.objects.create(
                user=user,
                wallet=wallet,
                transaction_type="withdrawal",
                amount=usd_amount,
                status="pending",
                description=f"Withdrawal request #{withdrawal.id}: ${usd_amount} (net: ${net_usd} after fees)",
                provider="internal"
            )
            
            self.logger.info(f"✅ Demande de retrait créée: {user.username} - {roses_amount} roses → ${net_usd}")
            
            return {
                "success": True,
                "withdrawal_id": withdrawal.id,
                "roses_amount": roses_amount,
                "gross_usd": float(gross_usd),
                "fee": float(total_fee),
                "net_usd": float(net_usd),
                "status": "pending"
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erreur demande retrait: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def process_withdrawal(
        self,
        withdrawal_id: int,
        admin_user: User,
        transfer_reference: str = "",
        transfer_confirmation: str = ""
    ) -> Dict[str, Any]:
        """
        Admin traite un retrait
        Marque comme complété après avoir effectué le transfert (IBAN ou Crypto)
        """
        try:
            withdrawal = RoseWithdrawal.objects.get(id=withdrawal_id, status="pending")
            
            # Mettre à jour le retrait
            withdrawal.status = "completed"
            withdrawal.processed_at = timezone.now()
            withdrawal.processed_by = admin_user
            withdrawal.transfer_reference = transfer_reference
            withdrawal.transfer_confirmation = transfer_confirmation
            
            # Générer un ID de transaction
            if not withdrawal.processor_payment_id:
                withdrawal.processor_payment_id = f"payout_{withdrawal.id}_{int(timezone.now().timestamp())}"
            
            withdrawal.save()
            
            # Mettre à jour la transaction
            trans = RoseTransaction.objects.filter(
                user=withdrawal.user,
                transaction_type="withdrawal",
                order_id=f"withdrawal_{withdrawal.id}"
            ).first()
            
            if trans:
                trans.status = "completed"
                trans.description = f"Withdrawal completed: {transfer_reference}"
                trans.save()
            
            self.logger.info(f"✅ Retrait traité: {withdrawal.user.username} - ${withdrawal.net_usd_amount} - Ref: {transfer_reference}")
            
            return {
                "success": True,
                "withdrawal_id": withdrawal.id,
                "status": "completed"
            }
            
        except RoseWithdrawal.DoesNotExist:
            return {"success": False, "error": "Withdrawal not found"}
        except Exception as e:
            self.logger.error(f"❌ Erreur traitement retrait: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_withdrawal_details(self, withdrawal_id: int) -> Optional[Dict[str, Any]]:
        """Obtenir les détails d'un retrait pour l'admin"""
        try:
            withdrawal = RoseWithdrawal.objects.get(id=withdrawal_id)
            payout = withdrawal.user.payout_account
            
            details = {
                "id": withdrawal.id,
                "user": withdrawal.user.username,
                "roses_amount": withdrawal.roses_amount,
                "gross_usd": float(withdrawal.gross_usd_amount),
                "fee": float(withdrawal.withdrawal_fee),
                "net_usd": float(withdrawal.net_usd_amount),
                "status": withdrawal.status,
                "payment_method": payout.get_payment_method_display(),
                "created_at": withdrawal.created_at.isoformat(),
            }
            
            # Ajouter les détails selon la méthode
            if payout.payment_method == "bank_transfer":
                details["bank_details"] = {
                    "account_holder": payout.bank_account_holder,
                    "iban": payout.bank_iban,
                    "swift": payout.bank_swift,
                    "bank_name": payout.bank_name,
                    "bank_country": payout.bank_country,
                }
            elif payout.payment_method == "crypto":
                details["crypto_details"] = {
                    "wallet_address": payout.crypto_wallet_address,
                    "crypto_type": payout.get_crypto_type_display(),
                    "network": payout.get_crypto_network_display(),
                }
            
            if withdrawal.status == "completed":
                details["transfer_reference"] = withdrawal.transfer_reference
                details["processed_at"] = withdrawal.processed_at.isoformat() if withdrawal.processed_at else None
            
            return details
            
        except RoseWithdrawal.DoesNotExist:
            return None

