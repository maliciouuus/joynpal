"""
💰 CHAT COMMISSION SERVICE
Gère automatiquement la distribution des revenus (70% modèle, 30% plateforme)
"""

import logging
from decimal import Decimal
from typing import Dict, Any
from django.contrib.auth.models import User
from payments.services.wallet_service import WalletService
from payments.models import WalletTransaction

logger = logging.getLogger(__name__)


class ChatCommissionService:
    """
    Service pour gérer les commissions du chat
    Distribution automatique : 70% modèle, 30% plateforme
    """
    
    # Taux de commission (configurable)
    MODEL_COMMISSION_RATE = Decimal('0.70')  # 70% pour le modèle
    PLATFORM_COMMISSION_RATE = Decimal('0.30')  # 30% pour la plateforme
    
    def __init__(self):
        self.logger = logger
        self.wallet_service = WalletService()
    
    def distribute_revenue(
        self,
        model_user: User,
        amount: Decimal,
        transaction_type: str,
        description: str = ""
    ) -> Dict[str, Any]:
        """
        Distribue les revenus entre le modèle et la plateforme
        
        Args:
            model_user: L'utilisateur modèle qui reçoit
            amount: Montant total
            transaction_type: Type de transaction (unlock_media, gift, deal)
            description: Description de la transaction
        
        Returns:
            Dict avec les détails de la distribution
        """
        try:
            model_amount = amount * self.MODEL_COMMISSION_RATE
            platform_amount = amount * self.PLATFORM_COMMISSION_RATE
            
            # Ajouter les fonds au wallet du modèle
            model_wallet = self.wallet_service.get_or_create_wallet(model_user)
            model_wallet.add_funds(model_amount)
            
            # Créer la transaction pour le modèle
            WalletTransaction.objects.create(
                user=model_user,
                wallet=model_wallet,
                transaction_type='deposit',
                amount=model_amount,
                description=f"{description} - Commission modèle ({self.MODEL_COMMISSION_RATE * 100}%)",
                provider='internal',
                status='completed'
            )
            
            # TODO: Ajouter les fonds au wallet plateforme (ou compte admin)
            # platform_wallet = self.wallet_service.get_or_create_wallet(platform_user)
            # platform_wallet.add_funds(platform_amount)
            
            self.logger.info(
                f"Revenue distribué: ${amount} → "
                f"Modèle: ${model_amount} ({self.MODEL_COMMISSION_RATE * 100}%), "
                f"Plateforme: ${platform_amount} ({self.PLATFORM_COMMISSION_RATE * 100}%)"
            )
            
            return {
                'success': True,
                'total_amount': str(amount),
                'model_amount': str(model_amount),
                'platform_amount': str(platform_amount),
                'model_commission_rate': str(self.MODEL_COMMISSION_RATE * 100),
                'platform_commission_rate': str(self.PLATFORM_COMMISSION_RATE * 100),
            }
            
        except Exception as e:
            self.logger.error(f"Erreur distribution revenue: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def process_unlock_media_payment(
        self,
        model_user: User,
        amount: Decimal,
        message_id: int
    ) -> Dict[str, Any]:
        """Traite le paiement pour déverrouiller un média"""
        return self.distribute_revenue(
            model_user=model_user,
            amount=amount,
            transaction_type='unlock_media',
            description=f"Déverrouillage média chat - Message #{message_id}"
        )
    
    def process_gift_payment(
        self,
        model_user: User,
        amount: Decimal,
        gift_id: int
    ) -> Dict[str, Any]:
        """Traite le paiement d'un cadeau"""
        return self.distribute_revenue(
            model_user=model_user,
            amount=amount,
            transaction_type='gift',
            description=f"Cadeau chat - Gift #{gift_id}"
        )
    
    def process_deal_payment(
        self,
        model_user: User,
        amount: Decimal,
        deal_id: int
    ) -> Dict[str, Any]:
        """Traite le paiement d'un deal"""
        return self.distribute_revenue(
            model_user=model_user,
            amount=amount,
            transaction_type='deal',
            description=f"Paiement deal - Deal #{deal_id}"
        )

