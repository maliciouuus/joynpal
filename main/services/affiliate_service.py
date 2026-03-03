import uuid
# Removed: import requests  # Moved to lazy import inside functions
from django.conf import settings
from django.utils import timezone


class AffiliateService:
    """Service pour gérer les notifications d'affiliation"""

    API_KEY = settings.ESCORTDOLLARS_API_KEY
    BASE_URL = "http://escortdollars.com/api/v1/external"

    @classmethod
    def notify_escort_signup(cls, user, referral_code=None):
        """Notifie le serveur d'affiliation qu'une escort s'est inscrite"""
        if not referral_code:
            return

        try:
            import requests  # Lazy import

            headers = {
                "Authorization": f"Api-Key {cls.API_KEY}",
                "Content-Type": "application/json",
            }

            # Créer un ID unique pour l'escort
            escort_id = f"escort_{uuid.uuid4().hex[:8]}"

            # Préparer les données
            lead_data = {
                "ambassador_referral_code": referral_code,
                "entity_type": "escort",
                "entity_partner_id": escort_id,
                "entity_email": user.email,
                "entity_username": user.username,
                "metadata": {
                    "name": user.username,
                    "registration_date": timezone.now().isoformat(),
                },
            }

            # Envoyer la notification
            response = requests.post(
                f"{cls.BASE_URL}/notify/lead/",
                json=lead_data,
                headers=headers,
                timeout=10,
            )

            if response.status_code == 201:
                print(f"✅ Escort signup notified: {user.username}")
            else:
                print(f"❌ Failed to notify signup: {response.status_code}")

        except Exception as e:
            print(f"❌ Error notifying escort signup: {str(e)}")
