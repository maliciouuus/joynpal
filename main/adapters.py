from allauth.account.adapter import DefaultAccountAdapter
from django.urls import reverse
from django.conf import settings
from allauth.account.models import EmailAddress


class CustomAccountAdapter(DefaultAccountAdapter):
    def get_login_redirect_url(self, request):
        """Redirige vers la page appropriée en fonction du type de compte"""
        try:
            # Vérifier si l'email est vérifié de manière sécurisée
            try:
                email_verified = EmailAddress.objects.filter(user=request.user, verified=True).exists()
            except Exception:
                email_verified = False
            
            if not email_verified:
                # Stocker l'email dans la session pour la page de vérification
                request.session['verification_email'] = request.user.email
                redirect_url = reverse("verification_sent")
                return redirect_url

            # Récupérer le type de compte de manière sécurisée
            try:
                user_profile = request.user.userprofile
                account_type = user_profile.account_type
            except Exception:
                # Fallback: vérifier si c'est une escort via UnicornProfile
                try:
                    from main.models import UnicornProfile
                    if UnicornProfile.objects.filter(user=request.user).exists():
                        account_type = "escort"
                    else:
                        account_type = "member"
                except Exception:
                    account_type = "member"

            # Rediriger vers le dashboard approprié
            redirect_url = reverse("main:private_area")  # URL par défaut
            return redirect_url

        except Exception:
            # Fallback par défaut en cas d'erreur
            return reverse("main:private_area")

    def get_email_confirmation_url(self, request, emailconfirmation):
        """Override to use correct domain in confirmation URLs"""
        url = reverse("account_confirm_email", args=[emailconfirmation.key])
        protocol = getattr(settings, "PROTOCOL", "https")
        domain = getattr(settings, "SITE_DOMAIN", request.get_host())
        return f"{protocol}://{domain}{url}"

    def save_user(self, request, user, form, commit=True):
        """Override to ensure proper user creation with affiliation"""
        try:
            user = super().save_user(request, user, form, commit=False)

            if commit:
                user.save()
                
                # Créer l'adresse email non vérifiée
                EmailAddress.objects.get_or_create(
                    user=user,
                    email=user.email,
                    defaults={"primary": True, "verified": False}
                )

                # Stocker l'email dans la session pour la page de vérification
                request.session['verification_email'] = user.email
                request.session.save()

                return user

        except Exception:
            raise


class RedirectAfterSignup(Exception):
    """Exception pour forcer une redirection après l'inscription"""
    def __init__(self, redirect_url):
        self.redirect_url = redirect_url
        super().__init__(f"Redirect to {redirect_url}")
