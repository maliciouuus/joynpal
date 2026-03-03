import uuid
import requests
import logging
from datetime import datetime
import random
import string
from django.conf import settings

logger = logging.getLogger(__name__)

class EscortDollarsService:
    def __init__(self):
        self.api_key = getattr(settings, "ESCORTDOLLARS_API_KEY", "escortdollars_api_key_2025")
        self.base_url = "https://escortdollars.com"
        self.headers = {
            "Authorization": f"Api-Key {self.api_key}",
            "Content-Type": "application/json"
        }

    def generate_random_id(self, prefix="", length=8):
        """Génère un ID aléatoire"""
        random_str = ''.join(random.choices(string.ascii_letters + string.digits, k=length))
        return f"{prefix}_{random_str}" if prefix else random_str

    def notify_signup(self, user, referral_code):
        """Notifie EscortDollars d'une nouvelle inscription"""
        try:
            # Données du lead
            # Get account type safely
            account_type = "member"
            try:
                if hasattr(user, 'user_profile'):
                    account_type = user.user_profile.account_type
            except:
                pass
            
            lead_data = {
                "ambassador_referral_code": referral_code,
                "entity_type": "escort",
                "entity_partner_id": f"user_{user.id}",
                "entity_email": user.email,
                "timestamp": datetime.utcnow().isoformat(),
                "metadata": {
                    "name": user.username,
                    "account_type": account_type,
                    "registration_date": user.date_joined.isoformat()
                }
            }
            
            logger.info(f"Creating escort {user.username}...")
            response = requests.post(
                f"{self.base_url}/api/v1/external/notify/lead/",
                json=lead_data,
                headers=self.headers
            )
            
            if response.status_code == 201:
                logger.info(f"Escort {user.username} created successfully")
                return response.json()
            else:
                logger.error(f"Failed to create escort {user.username}: {response.text}")
                return None

        except requests.exceptions.RequestException as e:
            logger.error(f"API request error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred: {str(e)}")
            return None

    def notify_transaction(self, user, amount, currency, description):
        """Notifie EscortDollars d'une nouvelle transaction"""
        try:
            # Données de la transaction
            transaction_data = {
                "entity_partner_id": f"user_{user.id}",
                "entity_type": "escort",
                "transaction_partner_id": self.generate_random_id("txn"),
                "amount": str(amount),
                "currency": currency,
                "description": description,
                "timestamp": datetime.utcnow().isoformat(),
                "metadata": {
                    "payment_method": "test",
                    "test": True
                }
            }
            
            logger.info(f"Creating transaction for {user.username}...")
            response = requests.post(
                f"{self.base_url}/api/v1/external/notify/transaction/",
                json=transaction_data,
                headers=self.headers
            )
            
            if response.status_code == 201:
                logger.info(f"Transaction of {amount} {currency} created successfully for {user.username}")
                logger.info(f"Response: {response.json()}")
                return response.json()
            else:
                logger.error(f"Failed to create transaction for {user.username}: {response.text}")
                return None

        except requests.exceptions.RequestException as e:
            logger.error(f"API request error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred: {str(e)}")
            return None

# Instance globale du service
escortdollars_service = EscortDollarsService() 