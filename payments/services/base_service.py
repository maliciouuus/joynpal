from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class BasePaymentService(ABC):
    """Service de base pour tous les providers de paiement"""
    
    def __init__(self):
        self.logger = logger
    
    @abstractmethod
    def create_payment(self, amount: Decimal, user_id: int, **kwargs) -> Dict[str, Any]:
        """Créer un nouveau paiement"""
        pass
    
    @abstractmethod
    def check_payment_status(self, payment_id: str) -> Dict[str, Any]:
        """Vérifier le statut d un paiement"""
        pass
    
    @abstractmethod
    def process_webhook(self, data: Dict[str, Any]) -> bool:
        """Traiter un webhook de paiement"""
        pass
    
    def validate_amount(self, amount: Decimal) -> bool:
        """Valider le montant du paiement"""
        min_amount = Decimal("10.00")
        max_amount = Decimal("10000.00")
        return min_amount <= amount <= max_amount
    
    def generate_order_id(self, user_id: int) -> str:
        """Générer un ID de commande unique"""
        import uuid
        return f"order_{user_id}_{uuid.uuid4().hex[:8]}"
    
    def log_payment_event(self, event: str, payment_id: str, **kwargs):
        """Logger les événements de paiement"""
        self.logger.info(f"Payment Event: {event} - Payment ID: {payment_id} - {kwargs}")
