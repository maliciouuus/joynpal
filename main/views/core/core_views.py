from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.conf import settings
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from django.utils import translation
from django.template.loader import render_to_string
from django.urls import reverse
from allauth.account.models import EmailConfirmation
from main.templatetags.modular_json_translation import ModularTranslationSystem
from main.services.email_service import send_mail_async
from main.models import UserProfile
import logging

def get_translated_error(key, default_text):
    """Récupère une traduction d'erreur depuis le système de traduction modulaire"""
    try:
        current_language = translation.get_language() or 'en'
        translator = ModularTranslationSystem()
        translated_text = translator.get_translation(
            key,
            "components/signup",
            current_language,
            None
        )
        if translated_text and translated_text != key:
            return translated_text
    except Exception as e:
        print(f"Erreur traduction erreur {key}: {e}")
    return default_text

logger = logging.getLogger(__name__)


def index(request):
    """Home page view - Optimized and clean"""
    # Pas besoin d'escorts sur la nouvelle homepage
    # On garde juste les statistiques de base

    context = {
        # Statistiques peuvent être ajoutées ici si nécessaire
        # 'total_escorts': UnicornEscortProfile.objects.filter(is_active=True).count(),
        # 'total_countries': Country.objects.count(),
        # 'total_cities': City.objects.count(),
    }
    return render(request, "index.html", context)


# Dashboard / Private area


@require_http_methods(["GET", "POST"])
def send_confirmation_email_simple(request, email_address):
    """Envoi simple d'email de confirmation"""
    try:

        # Créer une confirmation
        confirmation = EmailConfirmation.create(email_address)

        # Générer l'URL de confirmation avec le bon domaine
        from django.conf import settings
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
        html_message = render_to_string(
            "account/email/email_confirmation_message.html", context
        )
        subject = render_to_string(
            "account/email/email_confirmation_subject.txt", context
        ).strip()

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

        print(f"📧 Email envoyé avec succès à {email_address.email}")
        return True

    except Exception as e:
        print(f"❌ Erreur envoi email: {str(e)}")
        return False


def ticket_detail(request, ticket_id):
    """Détail d'un ticket avec réponses"""
    # Pour l'instant, rediriger vers la page support
    messages.error(request, "Ticket non trouvé.")
    return redirect("support")


# Add escort profile (formulaire) - age_verification moved below without @login_required



def age_verification_required(view_func):
    """Décorateur pour vérifier l'âge avant d'accéder à une vue"""

    def wrapper(request, *args, **kwargs):
        # Ne plus rediriger, laisser le modal JavaScript gérer
        return view_func(request, *args, **kwargs)

    return wrapper

logger = logging.getLogger(__name__)

MIN_PAYMENT_AMOUNT = 30.00  # Montant minimum en USD


# Legal pages


@login_required
def account_type_selection(request):
    """Page de sélection du type de compte après inscription"""
    return render(request, "signup.html")


@csrf_exempt
def age_verification(request):
    """Vue pour la vérification d'âge"""
    if request.method == "POST":
        try:
            # Si c'est du JSON
            import json
            data = json.loads(request.body)
            age_verified = data.get('age_verified')
            
            if age_verified:
                # Stocker la vérification dans la session
                request.session["age_verified"] = True
                request.session.set_expiry(86400 * 30)  # 30 jours
                
                # ✅ Créer une réponse JSON avec cookie
                response = JsonResponse({
                    'success': True,
                    'reload': True
                })
                
                # ✅ Ajouter un cookie persistant (365 jours)
                response.set_cookie(
                    'age_verified',
                    'true',
                    max_age=365 * 24 * 60 * 60,  # 365 jours
                    secure=True,  # HTTPS only
                    httponly=True,  # Protection XSS
                    samesite='Lax'  # Protection CSRF
                )
                
                return response
            
        except json.JSONDecodeError:
            # Si ce n'est pas du JSON, traiter comme du POST normal
            age_verified = request.POST.get("age_verified") == "true"
            if age_verified:
                request.session["age_verified"] = True
                request.session.set_expiry(86400 * 30)  # 30 jours
                
                # Rediriger vers la page demandée ou l'accueil
                next_url = request.session.get("next_after_verification", "/")
                if "next_after_verification" in request.session:
                    del request.session["next_after_verification"]
                
                # ✅ Créer une réponse redirect avec cookie
                response = redirect(next_url)
                
                # ✅ Ajouter un cookie persistant (365 jours)
                response.set_cookie(
                    'age_verified',
                    'true',
                    max_age=365 * 24 * 60 * 60,  # 365 jours
                    secure=True,  # HTTPS only
                    httponly=True,  # Protection XSS
                    samesite='Lax'  # Protection CSRF
                )
                
                return response

    return JsonResponse({
        'success': False,
        'error': 'Invalid request'
    })


def demo_404_view(request):
    """Vue de démonstration pour afficher la page 404 personnalisée même en mode DEBUG"""
    return render(request, "404.html")


@age_verification_required
# Page d'accueil
def index(request):
    """Home page view - Optimized and clean"""
    # Pas besoin d'escorts sur la nouvelle homepage
    # On garde juste les statistiques de base

    context = {
        # Statistiques peuvent être ajoutées ici si nécessaire
        # 'total_escorts': UnicornEscortProfile.objects.filter(is_active=True).count(),
        # 'total_countries': Country.objects.count(),
        # 'total_cities': City.objects.count(),
    }
    return render(request, "index.html", context)


# Dashboard / Private area


def test_404_view(request):
    """Vue de test pour déclencher une erreur 404"""
    raise Http404("This is a test 404 error to see the custom error page")


def test_carousel(request):
    """
    Test page for carousel debugging
    """
    return render(request, "test_carousel.html")


def test_filters_view(request):
    """
    Test page for filters development - isolated environment
    """
    return render(request, "test_filters.html")


def test_profile_view(request):
    # Get all escort profiles from the database
    profiles = (
        UnicornEscortProfile.objects.select_related("user", "location__country", "location__city")
        .prefetch_related("media_files")
        .filter(
            is_active=True,
            moderation_status='ACTIVE'  # ✅ Seulement les profils approuvés
        )
        .order_by("-id")[:20]
    )  # Limit to 20 profiles for testing

    # Debug information
    print(f"Found {profiles.count()} profiles")

    context = {
        "profiles": profiles,
    }
    return render(request, "test_profile.html", context)


def debug_affiliate_view(request):
    """Vue de debug pour vérifier le stockage du code ref"""
    debug_info = {
        "session_affiliate_code": request.session.get("affiliate_code"),
        "cookie_affiliate_ref": request.COOKIES.get("affiliate_ref"),
        "url_ref_param": request.GET.get("ref"),
        "all_cookies": dict(request.COOKIES),
        "session_data": dict(request.session),
        "user_agent": request.META.get("HTTP_USER_AGENT", ""),
        "ip_address": request.META.get("REMOTE_ADDR", ""),
    }

    return JsonResponse(debug_info, json_dumps_params={"indent": 2})


def locations_page(request):
    """Page pour explorer la taxonomie des pays et villes"""
    from django.db import models
    from main.models import Country, City

    countries = Country.objects.annotate(city_count=models.Count("cities")).order_by(
        "name"
    )

    selected_country = None
    cities = []

    # Si un pays est sélectionné
    country_id = request.GET.get("country")
    if country_id:
        try:
            selected_country = Country.objects.get(id=country_id)
            cities = selected_country.cities.filter(active=True).order_by("code")
        except Country.DoesNotExist:
            pass

    context = {
        "countries": countries,
        "selected_country": selected_country,
        "cities": cities,
        "total_countries": countries.count(),
        "total_cities": City.objects.count(),
    }

    return render(request, "locations.html", context)


def custom_register(request):
    """Vue de register custom qui marche à coup sûr"""
    if request.method == "POST":
        try:
            # Récupérer les données
            email = request.POST.get("email")
            username = request.POST.get("username")
            password1 = request.POST.get("password1")
            password2 = request.POST.get("password2")

            print(f"🔥 REGISTER ATTEMPT: {username} / {email}")

            # Validations basiques
            errors = []
            if not email or not username or not password1 or not password2:
                errors.append(get_translated_error("all_fields_required", "All fields are required"))
            if password1 != password2:
                errors.append(get_translated_error("passwords_dont_match", "Passwords do not match"))
            if len(password1) < 6:
                errors.append(get_translated_error("password_min_length", "Password must be at least 6 characters"))
            if User.objects.filter(username=username).exists():
                errors.append(get_translated_error("username_taken", "This username is already taken"))
            if User.objects.filter(email=email).exists():
                errors.append(get_translated_error("email_already_used", "This email address is already in use"))

            if errors:
                print(f"❌ REGISTER ERRORS: {errors}")
                return render(
                    request,
                    "account/custom_signup.html",
                    {"errors": errors, "email": email, "username": username},
                )

            # Créer l'utilisateur
            user = User.objects.create_user(
                username=username, email=email, password=password1
            )
            print(f"✅ USER CREATED: {user.username}")

            # Créer le UserProfile
            from main.models import UserProfile

            profile = UserProfile.objects.create(user=user, account_type="member")
            print(f"✅ PROFILE CREATED: {profile.account_type}")

            # Connecter automatiquement
            login(request, user)
            print(f"✅ USER LOGGED IN: {user.username}")

            # Rediriger
            success_msg = get_translated_error("account_created_success", "Account created successfully! Welcome")
            messages.success(
                request, f"🎉 {success_msg} {username}!"
            )
            return redirect("/private-area/")

        except Exception as e:
            print(f"💥 REGISTER EXCEPTION: {e}")
            import traceback

            traceback.print_exc()
            error_msg = get_translated_error("registration_error", "An error occurred during registration")
            return render(
                request,
                "account/custom_signup.html",
                {
                    "errors": [f"{error_msg}: {str(e)}"],
                    "email": request.POST.get("email", ""),
                    "username": request.POST.get("username", ""),
                },
            )

    # GET request - afficher le formulaire
    return render(request, "account/custom_signup.html")


def custom_404_view(request, exception=None):
    """Vue personnalisée pour les erreurs 404"""
    return render(request, "404.html", status=404)


def custom_500_view(request):
    """Vue personnalisée pour les erreurs 500"""
    return render(request, "500.html", status=500)

@login_required
def wallet_redirect(request):
    """Redirection vers la nouvelle URL du wallet"""
    return redirect("payments:my_wallet")
