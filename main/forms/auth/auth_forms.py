from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import get_user_model
from allauth.account.forms import SignupForm, LoginForm
from main.models import UserProfile
from hcaptcha.fields import hCaptchaField
from django.utils import translation
from main.templatetags.modular_json_translation import ModularTranslationSystem
from main.services.email_service import send_message_async

User = get_user_model()

def get_translated_error(key, default_text):
    """
    Récupère une traduction d'erreur depuis le système de traduction modulaire
    """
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

class CustomSignupForm(SignupForm):
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            "placeholder": "Username",
            "class": "form-control"
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'Email',
            'class': 'form-control'
        })
    )
    
    password1 = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Password',
            'class': 'form-control'
        })
    )
    
    password2 = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Confirm Password',
            'class': 'form-control'
        })
    )
    
    account_type = forms.ChoiceField(
        choices=[
            ('member', 'Member'),
            ('escort', 'Escort'),
            ('agency', 'Agency')
        ],
        required=True,
        widget=forms.HiddenInput()
    )

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError(get_translated_error("username_taken", "This username is already taken."))
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError(get_translated_error("email_already_used", "This email address is already in use."))
        return email

    def clean(self):
        cleaned_data = super().clean()
        # Vérifier que cleaned_data existe
        if cleaned_data is None:
            return None
        
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            raise ValidationError(get_translated_error("passwords_dont_match", "Passwords do not match."))

        # Vérifier que password1 n'est pas None avant de valider
        if password1 is not None:
            try:
                validate_password(password1)
            except ValidationError as e:
                raise ValidationError(e.messages)

        return cleaned_data

    def save(self, request):
        try:
            from django.contrib.auth import get_user_model
            
            User = get_user_model()
            email = self.cleaned_data.get('email')
            username = self.cleaned_data.get('username')
            password = self.cleaned_data.get('password1')
            
            # Vérifier si l'utilisateur existe déjà
            try:
                user = User.objects.get(email=email)
                print(f"👤 User already exists: {user.username}")
                
                # Si l'utilisateur existe déjà, retourner une erreur
                raise ValidationError(get_translated_error("account_already_exists", "An account with this email already exists. Please use another email or sign in."))
                
            except User.DoesNotExist:
                # Créer un nouvel utilisateur directement
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )
                print(f"👤 New user created: {user.username}")
                
                # Créer EmailAddress pour allauth
                from allauth.account.models import EmailAddress
                EmailAddress.objects.create(
                    user=user,
                    email=email,
                    verified=False,
                    primary=True
                )
                print(f"📧 Created EmailAddress for {email}")
            
            # Créer ou mettre à jour UserProfile
            account_type = self.cleaned_data.get('account_type', 'member')
            print(f"🔍 DEBUG: account_type from form = {account_type}")
            
            user_profile, created = UserProfile.objects.get_or_create(
                user=user,
                defaults={'account_type': account_type}
            )
            
            if not created:
                # Mettre à jour le type de compte si l'utilisateur existe déjà
                user_profile.account_type = account_type
                user_profile.save()
                print(f"👤 Updated UserProfile for {user.username} with account_type: {account_type}")
            else:
                print(f"👤 Created UserProfile for {user.username} with account_type: {account_type}")
            
            # Store email in session for verification page

            # ========== AFFILIATION ==========
            # Notifier l'API d'affiliation si un code ref existe
            try:
                from main.affiliate_service import AffiliateService
                ref_code = AffiliateService.get_ref_code(request)
                if ref_code:
                    print(f"🎯 Affiliate code found: {ref_code}")
                    AffiliateService.notify_lead(user, ref_code)
                    # Nettoyer le code ref de la session après utilisation
                    if 'affiliate_code' in request.session:
                        del request.session['affiliate_code']
                    print(f"✅ Affiliate notification sent for {user.username}")
                else:
                    print("ℹ️ No affiliate code found")
            except Exception as affiliate_error:
                print(f"❌ Error processing affiliate: {affiliate_error}")
            # ========== END AFFILIATION ==========
            request.session['verification_email'] = self.cleaned_data['email']
            
            # ========== EMAIL HTML ==========
            # Envoyer l'email HTML de vérification
            try:
                from django.core.mail import EmailMultiAlternatives
                from django.template.loader import render_to_string
                from django.conf import settings
                from django.urls import reverse
                from allauth.account.models import EmailAddress, EmailConfirmation
                
                # Attendre un peu que allauth termine
                import time
                time.sleep(0.2)
                
                # Créer l'EmailAddress si elle n'existe pas
                email_address, created_email = EmailAddress.objects.get_or_create(
                    user=user,
                    email=user.email,
                    defaults={"primary": True, "verified": False}
                )
                
                # Créer un EmailConfirmation pour générer l'URL
                from django.utils import timezone
                email_confirmation = EmailConfirmation.create(email_address)
                email_confirmation.sent = timezone.now()  # Définir la date d'envoi
                email_confirmation.save()
                
                # Générer l'URL de confirmation avec le bon domaine
                protocol = getattr(settings, 'PROTOCOL', 'https')
                domain = getattr(settings, 'SITE_DOMAIN', 'fucknroses.com')
                activate_url = f"{protocol}://{domain}{reverse('account_confirm_email', args=[email_confirmation.key])}"
                
                # Contexte pour le template
                context = {
                    'user': user,
                    'activate_url': activate_url,
                    'key': email_confirmation.key,
                }
                
                # Render le template HTML
                html_content = render_to_string('account/email/email_confirmation_message.html', context)
                
                # Créer l'email
                subject = "Verify Your Email - FuckNRoses"
                text_content = f"Hi {user.username}, please verify your email: {activate_url}"
                
                msg = EmailMultiAlternatives(
                    subject,
                    text_content,
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email]
                )
                msg.attach_alternative(html_content, "text/html")
                
                # ✅ FIX: Envoi asynchrone avec timeout pour éviter blocage
                # fail_silently=True pour ne pas bloquer l'inscription si email échoue
                send_message_async(msg, fail_silently=False)
                print(f"✅ EMAIL HTML (async) envoyé à {user.email} avec URL: {activate_url}")
                
            except Exception as email_error:
                print(f"❌ Erreur envoi email depuis le form: {email_error}")
                # Ne pas afficher le traceback complet en production
                # import traceback
                # traceback.print_exc()
            # ========== END EMAIL HTML ==========
            
            # Return the user object
            return user
            
        except Exception as e:
            error_msg = get_translated_error("registration_error", "An error occurred during registration")
            raise ValidationError(f"{error_msg}: {str(e)}")

class CustomLoginForm(LoginForm):
    """Custom login form"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['login'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Username or Email'
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Password'
        })

class SimpleSignupForm(forms.Form):
    """
    Formulaire d'inscription simple qui fonctionne avec allauth
    """
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Username',
            'class': 'form-control'
        })
    )
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'Email',
            'class': 'form-control'
        })
    )
    
    password1 = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Password',
            'class': 'form-control'
        })
    )
    
    password2 = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Confirm Password',
            'class': 'form-control'
        })
    )
    
    account_type = forms.ChoiceField(
        choices=[
            ('member', 'Member'),
            ('escort', 'Escort'),
            ('agency', 'Agency')
        ],
        required=True,
        widget=forms.HiddenInput()
    )

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError(get_translated_error("username_taken", "This username is already taken."))
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError(get_translated_error("email_already_used", "This email address is already in use."))
        return email

    def clean(self):
        cleaned_data = super().clean()
        # Vérifier que cleaned_data existe
        if cleaned_data is None:
            return None
        
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            raise ValidationError(get_translated_error("passwords_dont_match", "Passwords do not match."))

        if password1 is not None:
            try:
                validate_password(password1)
            except ValidationError as e:
                raise ValidationError(e.messages)

        return cleaned_data

    def save(self, request):
        try:
            # Créer l'utilisateur avec allauth
            from allauth.account.utils import send_email_confirmation
            from allauth.account.models import EmailAddress
            
            user = User.objects.create_user(
                username=self.cleaned_data['username'],
                email=self.cleaned_data['email'],
                password=self.cleaned_data['password1']
            )
            
            # Créer UserProfile
            UserProfile.objects.create(
                user=user,
                account_type=self.cleaned_data['account_type']
            )
            
            # Envoyer l'email de vérification
            send_email_confirmation(request, user)
            
            return user
        except Exception as e:
            error_msg = get_translated_error("account_creation_error", "Error creating account")
            raise ValidationError(f"{error_msg}: {str(e)}") 