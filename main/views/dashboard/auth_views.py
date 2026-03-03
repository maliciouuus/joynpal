from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.contrib.auth import logout, login
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordResetForm
from allauth.account.models import EmailAddress, EmailConfirmation
from datetime import timedelta
from django.conf import settings

from main.forms import CustomSignupForm
from main.models import UserProfile, AffiliateTracking, AffiliateConversion
from main.affiliate_service import AffiliateService
from main.services.email_service import send_mail_async

import logging
import traceback

logger = logging.getLogger(__name__)

def login_view(request):
    """Vue de login qui redirige vers allauth"""
    return redirect('/accounts/login/')

def signup_view(request):
    """Vue de signup qui redirige vers allauth"""
    return redirect('/accounts/signup/')

def logout_view(request):
    """Vue de logout"""
    logout(request)
    return redirect('index')

def confirm_email_custom(request, key):
    """Vue personnalisée pour confirmer l'email"""
    try:
        # Chercher la confirmation par la clé
        confirmation = EmailConfirmation.objects.get(key=key)

        # Si c'est une requête POST, traiter la confirmation
        if request.method == "POST":
            # Vérifier si l'email est déjà vérifié
            if confirmation.email_address.verified:
                messages.info(request, "Cette adresse email est déjà vérifiée.")
                return redirect("account_login")

            # Confirmer l'email
            confirmation.confirm(request)

            # Marquer l'email comme vérifié
            email_address = confirmation.email_address
            email_address.verified = True
            email_address.save()

            # Supprimer la confirmation
            confirmation.delete()

            # Ne pas afficher de message de succès sur la page login
            # Rediriger directement vers login
            return redirect("account_login")

        # Si c'est une requête GET, afficher le template de confirmation
        else:
            # Vérifier si l'email est déjà vérifié
            if confirmation.email_address.verified:
                messages.info(request, "Cette adresse email est déjà vérifiée.")
                return redirect("account_login")

            # Afficher le template de confirmation
            return render(request, "account/email_confirm.html", {
                "confirmation": confirmation
            })

    except EmailConfirmation.DoesNotExist:
        messages.error(request, "Lien de confirmation invalide ou expiré.")
        return redirect("account_login")
    except Exception as e:
        messages.error(request, f"Erreur lors de la confirmation: {str(e)}")
        return redirect("account_login")

@require_http_methods(["GET", "POST"])
def custom_signup_view(request):
    """Vue personnalisée pour l'inscription"""
    if request.method == "POST":
        form = CustomSignupForm(request.POST)

        if form.is_valid():
            try:
                # Sauvegarder l'utilisateur et son profil
                user = form.save(request)

                # Traiter l'affiliation si un code est présent
                referral_code = request.session.get("affiliate_referral_code") or request.session.get("affiliate_code")
                if referral_code:
                    try:
                        # ✅ FIX: Utiliser la méthode statique notify_lead
                        from main.affiliate_service import AffiliateService
                        AffiliateService.notify_lead(user, referral_code)
                        
                        # Nettoyer les codes ref de la session après utilisation
                        if 'affiliate_referral_code' in request.session:
                            del request.session['affiliate_referral_code']
                        if 'affiliate_code' in request.session:
                            del request.session['affiliate_code']

                    except Exception as e:
                        # Log l'erreur mais ne pas bloquer l'inscription
                        import logging
                        logger = logging.getLogger(__name__)
                        logger.warning(f"⚠️ Failed to notify affiliate: {str(e)}")

            except Exception as e:
                traceback.print_exc()
                form.add_error(None, f"Une erreur est survenue lors de l'inscription: {str(e)}")
    else:
        form = CustomSignupForm()

    # Récupérer le type de compte depuis l'URL ou le POST
    account_type = request.POST.get("account_type") or request.GET.get("type", "member")
    if account_type not in ["escort", "agency", "member"]:
        account_type = "member"

    # Pré-remplir le champ caché du type de compte
    if not form.is_bound:  # Seulement si le formulaire n'a pas été soumis
        form.initial["account_type"] = account_type

    return render(request, "account/signup.html", {"form": form, "account_type": account_type})

@require_http_methods(["GET", "POST"])
def signup_escort_view(request):
    """Vue pour l'inscription des escorts"""
    if request.method == "POST":
        # Créer une copie des données POST avec le type de compte
        post_data = request.POST.copy()
        post_data["account_type"] = "escort"
        
        form = CustomSignupForm(post_data)

        if form.is_valid():
            # Stocker le type de compte dans la session pour l'adapter
            request.session["account_type"] = "escort"
            request.session.save()

            # Sauvegarder l'utilisateur (cela va appeler l'adapter)
            form.save(request)

            # Afficher le message de succès
            return render(request, "account/signup_escort.html", {
                "form": CustomSignupForm(initial={"account_type": "escort"}),
                "registration_success": True,
            })
    else:
        form = CustomSignupForm(initial={"account_type": "escort"})

    return render(request, "account/signup_escort.html", {"form": form})

@require_http_methods(["GET", "POST"])
def signup_member_view(request):
    """Vue pour l'inscription des membres"""
    if request.method == "POST":
        # Créer une copie des données POST avec le type de compte
        post_data = request.POST.copy()
        post_data["account_type"] = "member"
        
        form = CustomSignupForm(post_data)

        if form.is_valid():
            # Stocker le type de compte dans la session pour l'adapter
            request.session["account_type"] = "member"
            request.session.save()

            # Sauvegarder l'utilisateur (cela va appeler l'adapter)
            form.save(request)

            # Afficher le message de succès
            return render(request, "account/signup_member.html", {
                "form": CustomSignupForm(initial={"account_type": "member"}),
                "registration_success": True,
            })
    else:
        form = CustomSignupForm(initial={"account_type": "member"})

    return render(request, "account/signup_member.html", {"form": form})

def signup_agency_view(request):
    """Vue pour l'inscription des agences"""
    if request.method == "POST":
        # Créer une copie des données POST avec le type de compte
        post_data = request.POST.copy()
        post_data["account_type"] = "agency"
        
        form = CustomSignupForm(post_data)

        if form.is_valid():
            # Stocker le type de compte dans la session pour l'adapter
            request.session["account_type"] = "agency"
            request.session.save()

            # Sauvegarder l'utilisateur (cela va appeler l'adapter)
            form.save(request)

            # Afficher le message de succès
            return render(request, "account/signup_agency.html", {
                "form": CustomSignupForm(initial={"account_type": "agency"}),
                "registration_success": True,
            })
    else:
        form = CustomSignupForm(initial={"account_type": "agency"})

    return render(request, "account/signup_agency.html", {"form": form})

def email_verify(request, key):
    """Vue de vérification d'email"""
    try:
        # Clear any existing messages to avoid duplicates
        storage = messages.get_messages(request)
        storage.used = True

        # Get the email confirmation
        email_confirmation = EmailConfirmation.objects.get_from_key(key)
        if not email_confirmation:
            messages.error(request, "Ce lien de confirmation est invalide ou a expiré.")
            return redirect("account_login")

        # Check if already confirmed
        if email_confirmation.email_address.verified:
            messages.info(request, "Cet email a déjà été confirmé.")
            return redirect("account_login")

        # On GET request, show confirmation page
        if request.method == "GET":
            ctx = {
                "email": email_confirmation.email_address.email,
                "key": key,
            }
            return render(request, "account/email_confirm.html", ctx)

        # On POST request, confirm the email
        if request.method == "POST":
            email_confirmation.confirm(request)

            # Get the user
            user = email_confirmation.email_address.user

            # Log the user in
            user.backend = "django.contrib.auth.backends.ModelBackend"
            login(request, user)

            # Ne pas afficher de message de confirmation, rediriger directement
            return redirect("main:private_area")

        return redirect("account_login")

    except EmailConfirmation.DoesNotExist:
        messages.error(request, "Ce lien de confirmation est invalide ou a expiré.")
        return redirect("account_login")
    except Exception as e:
        messages.error(request, f"Une erreur est survenue lors de la confirmation: {str(e)}")
        return redirect("account_login")

def email_verification_required(request):
    """Page affichée quand la vérification email est requise"""
    return render(request, "account/email_verification_required.html")

def verification_sent_view(request):
    """Page affichée après l'envoi de l'email de vérification"""
    email = request.session.get("verification_email", "")
    return render(request, "account/verification_sent.html", {"email": email})

@require_http_methods(["GET", "POST"])
def send_confirmation_email_simple(request, email_address):
    """Envoi simple d'email de confirmation"""
    try:
        # Créer une confirmation
        confirmation = EmailConfirmation.create(email_address)

        # Générer l'URL de confirmation avec le bon domaine
        protocol = getattr(settings, 'PROTOCOL', 'https')
        domain = getattr(settings, 'SITE_DOMAIN', 'fucknroses.com')
        confirmation_url = f"{protocol}://{domain}{reverse('account_confirm_email', args=[confirmation.key])}"

        # Contexte pour le template
        context = {
            "user": email_address.user,
            "activate_url": confirmation_url,
            "key": confirmation.key,
        }

        # Rendre le template personnalisé
        html_message = render_to_string("account/email/email_confirmation_message.html", context)
        subject = render_to_string("account/email/email_confirmation_subject.txt", context).strip()

        # Envoyer l'email
        send_mail_async(
            subject=subject,
            message="",  # Version texte vide
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email_address.email],
            html_message=html_message,
            fail_silently=False,
        )

        # Mettre à jour la date d'envoi
        confirmation.sent = timezone.now()
        confirmation.save()

        return True

    except Exception:
        return False

def resend_confirmation_email(request):
    """Vue pour renvoyer l'email de confirmation"""
    if request.method == "POST":
        email = request.session.get("verification_email")
        if email:
            try:
                email_address = EmailAddress.objects.get(email=email)
                if not email_address.verified:
                    if send_confirmation_email_simple(request, email_address):
                        messages.success(request, "Un nouvel email de confirmation vous a été envoyé.")
                    else:
                        messages.error(request, "Erreur lors de l'envoi de l'email de confirmation.")
                else:
                    messages.info(request, "Cette adresse email est déjà vérifiée.")
            except EmailAddress.DoesNotExist:
                messages.error(request, "Aucun compte trouvé avec cet email.")
        else:
            messages.error(request, "Email requis.")
    return redirect("verification_sent")

def password_reset(request):
    """Vue de réinitialisation de mot de passe"""
    if request.method == "POST":
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            form.save(
                request=request,
                use_https=request.is_secure(),
                email_template_name="password_reset_email.html",
            )
            messages.success(request, "Un email de réinitialisation a été envoyé.")
            return redirect("login")
    else:
        form = PasswordResetForm()
    
    # 🎯 SEO: Meta tags optimisés
    context = {
        'form': form,
        'meta_title': 'Password Reset - Recover Your Account | FuckNRoses.com',
        'meta_description': 'Reset your FuckNRoses account password securely. Recover access to your premium escort directory account with our secure password reset system. Fast, safe, and reliable account recovery.',
    }
    return render(request, "password_reset.html", context) 