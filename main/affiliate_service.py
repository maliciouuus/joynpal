import uuid
# Removed: import requests  # Moved to lazy import inside functions
from django.conf import settings


class AffiliateService:
    """Service d'affiliation Django pur avec stockage en base de données"""

    @staticmethod
    def get_ref_code(request):
        """Récupère le code de référence depuis l'URL, le cookie ou la session"""
        # 1. Vérifier l'URL en premier
        ref_code = request.GET.get("ref")
        if ref_code:
            return ref_code

        # 2. Vérifier la session Django
        ref_code = request.session.get("affiliate_code")
        if ref_code:
            return ref_code

        # 3. Vérifier le cookie
        ref_code = request.COOKIES.get("affiliate_ref")
        if ref_code:
            # Mettre à jour la session
            request.session["affiliate_code"] = ref_code
            return ref_code

        return None

    @staticmethod
    def set_ref_cookie(response, ref_code):
        """Définit le cookie d'affiliation de 90 jours"""
        response.set_cookie(
            "affiliate_ref",
            ref_code,
            max_age=90 * 24 * 60 * 60,  # 90 jours en secondes
            httponly=False,
            samesite="Lax",
            secure=True if settings.DEBUG is False else False,
        )
        return response

    @staticmethod
    def clear_ref_cookie(response):
        """Supprime le cookie d'affiliation"""
        response.delete_cookie("affiliate_ref")
        return response

    @staticmethod
    def store_affiliate_data(user, ref_code):
        """Stocke les données d'affiliation en base de données"""
        try:
            from .models import AffiliateTracking, AffiliateConversion

            # Créer ou récupérer le tracking d'affiliation
            affiliate_tracking, created = AffiliateTracking.objects.get_or_create(
                referral_code=ref_code,
                defaults={"ambassador_id": ref_code, "is_active": True},
            )

            # Déterminer le type de conversion
            conversion_type = "signup"
            try:
                if hasattr(user, 'user_profile') and user.user_profile.account_type == "escort":
                    conversion_type = "escort_signup"
                elif hasattr(user, 'user_profile') and user.user_profile.account_type == "agency":
                    conversion_type = "agency_signup"
            except:
                pass  # Fallback to default "signup"

            # Créer la conversion
            conversion = AffiliateConversion.objects.create(
                affiliate_tracking=affiliate_tracking,
                user=user,
                conversion_type=conversion_type,
                api_notification_sent=False,
            )

            print(
                f"✅ Affiliate data stored: {ref_code} -> {user.username} ({conversion_type})"
            )
            return conversion

        except Exception as e:
            print(f"❌ Error storing affiliate data: {str(e)}")
            return None

    @staticmethod
    def notify_lead(user, ref_code):
        """Notifier l'API lors de l'inscription d'un utilisateur"""

        try:
            # 1. Stocker en base de données d'abord
            conversion = AffiliateService.store_affiliate_data(user, ref_code)

            # 2. Notifier l'API externe - LAZY IMPORT
            import requests  # Import only when needed

            API_KEY = getattr(
                settings, "ESCORTDOLLARS_API_KEY", "escortdollars_api_key_2025"
            )
            BASE_URL = getattr(
                settings,
                "ESCORTDOLLARS_BASE_URL",
                "https://escortdollars.com/api/v1/external",
            )
            HEADERS = {
                "Authorization": f"Api-Key {API_KEY}",
                "Content-Type": "application/json",
            }

            # Get account type safely
            account_type = "member"
            try:
                if hasattr(user, 'user_profile'):
                    account_type = user.user_profile.account_type
            except:
                pass
            
            lead_data = {
                "ambassador_referral_code": ref_code,
                "entity_type": "escort",
                "entity_partner_id": f"user_{user.id}",
                "entity_email": user.email,
                "entity_username": user.username,
                "metadata": {
                    "name": user.username,
                    "account_type": account_type,
                    "registration_date": user.date_joined.isoformat(),
                },
            }

            response = requests.post(
                f"{BASE_URL}/notify/lead/", json=lead_data, headers=HEADERS, timeout=30
            )

            if response.status_code == 201:
                print(f"✅ Lead notification successful for user {user.id}")

                # Marquer la notification comme envoyée
                if conversion:
                    conversion.api_notification_sent = True
                    conversion.save()
            else:
                print(
                    f"❌ Lead notification failed: {response.status_code} - {response.text}"
                )

        except Exception as e:
            print(f"❌ Error notifying lead: {str(e)}")

        # Retourner True si au moins le stockage en base a fonctionné
        return conversion is not None

    @staticmethod
    def notify_transaction(user, amount, transaction_type="subscription"):
        """Notifier l'API lors d'un paiement complété"""
        try:
            # 1. Vérifier s'il y a une affiliation pour cet utilisateur
            from .models import AffiliateConversion

            conversion = AffiliateConversion.objects.filter(
                user=user, api_notification_sent=True
            ).first()

            if not conversion:
                print(f"ℹ️ No affiliate conversion found for user {user.id}")
                return False

            # 2. Créer une nouvelle conversion pour la transaction
            transaction_conversion = AffiliateConversion.objects.create(
                affiliate_tracking=conversion.affiliate_tracking,
                user=user,
                conversion_type="premium",
                amount=amount,
                currency="USD",
                api_notification_sent=False,
            )

            # 3. Notifier l'API externe - LAZY IMPORT
            import requests  # Import only when needed

            API_KEY = getattr(
                settings, "ESCORTDOLLARS_API_KEY", "escortdollars_api_key_2025"
            )
            BASE_URL = getattr(
                settings,
                "ESCORTDOLLARS_BASE_URL",
                "https://escortdollars.com/api/v1/external",
            )
            HEADERS = {
                "Authorization": f"Api-Key {API_KEY}",
                "Content-Type": "application/json",
            }

            transaction_data = {
                "entity_partner_id": f"user_{user.id}",
                "entity_type": "escort",
                "transaction_partner_id": f"tx_{uuid.uuid4().hex[:8]}",
                "amount": str(amount),
                "currency": "USD",
                "description": f"{transaction_type} payment for user_{user.id}",
            }

            response = requests.post(
                f"{BASE_URL}/notify/transaction/",
                json=transaction_data,
                headers=HEADERS,
                timeout=30,
            )

            if response.status_code == 201:
                print(f"✅ Transaction notification successful for user {user.id}")
                transaction_conversion.api_notification_sent = True
                transaction_conversion.save()
                return True
            else:
                print(
                    f"❌ Transaction notification failed: {response.status_code} - {response.text}"
                )
                return False

        except Exception as e:
            print(f"❌ Error notifying transaction: {str(e)}")
            return False

    @staticmethod
    def add_ref_to_url(url, ref_code):
        """Ajoute le code ref à une URL Django"""
        from urllib.parse import urlparse, parse_qs, urlencode

        parsed = urlparse(url)
        params = parse_qs(parsed.query)

        # Ajouter le ref code
        params["ref"] = [ref_code]

        # Reconstruire l'URL
        new_query = urlencode(params, doseq=True)
        return f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{new_query}"

    @staticmethod
    def process_affiliate_redirect(request, target_url):
        """Traite une redirection avec le code ref"""
        ref_code = AffiliateService.get_ref_code(request)

        if ref_code:
            # Ajouter le code ref à l'URL de destination
            target_url = AffiliateService.add_ref_to_url(target_url, ref_code)

        return target_url
