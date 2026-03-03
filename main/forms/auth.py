from django import forms
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from allauth.account.forms import LoginForm, SignupForm

class CustomLoginForm(LoginForm):
    """Formulaire de connexion personnalisé"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Personnaliser les champs
        self.fields['login'].widget.attrs.update({
            'class': 'unicorn-input',
            'placeholder': _('Email ou nom d\'utilisateur')
        })
        self.fields['password'].widget.attrs.update({
            'class': 'unicorn-input',
            'placeholder': _('Mot de passe')
        })
        if 'remember' in self.fields:
            self.fields['remember'].widget.attrs.update({
                'class': 'unicorn-checkbox'
            })

class CustomSignupForm(SignupForm):
    """
    Formulaire d'inscription simplifié.
    Hérite de allauth.account.forms.SignupForm pour garder les fonctionnalités de base.
    """
    
    # Champs personnalisés
    account_type = forms.ChoiceField(
        choices=[
            ('member', _('Membre')),
            ('escort', _('Escort')),
            ('agency', _('Agence')),
        ],
        widget=forms.RadioSelect(attrs={
            'class': 'account-type-radio',
            'data-validation': 'required'
        }),
        label=_("Type de compte"),
        help_text=_("Choisissez le type de compte que vous souhaitez créer")
    )
    
    terms = forms.BooleanField(
        required=True,
        label=_("J'accepte les conditions d'utilisation"),
        widget=forms.CheckboxInput(attrs={
            'class': 'terms-checkbox',
            'data-validation': 'required'
        })
    )
    
    age_verification = forms.BooleanField(
        required=True,
        label=_("Je confirme avoir plus de 18 ans"),
        widget=forms.CheckboxInput(attrs={
            'class': 'age-checkbox',
            'data-validation': 'required'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Personnaliser les champs existants
        self.fields['email'].widget.attrs.update({
            'class': 'form-control unicorn-input',
            'placeholder': _('Votre adresse email'),
            'data-validation': 'required|email'
        })
        
        self.fields['username'].widget.attrs.update({
            'class': 'form-control unicorn-input',
            'placeholder': _('Choisissez un nom d\'utilisateur'),
            'data-validation': 'required|min:3|max:30'
        })
        
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control unicorn-input',
            'placeholder': _('Choisissez un mot de passe'),
            'data-validation': 'required|min:8'
        })
        
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control unicorn-input',
            'placeholder': _('Confirmez le mot de passe'),
            'data-validation': 'required|match:password1'
        })    
    def save(self, request):
        """Sauvegarde l'utilisateur et crée son profil"""
        user = super().save(request)
        
        # Créer le UserProfile avec le type de compte choisi
        from main.models import UserProfile
        UserProfile.objects.create(
            user=user,
            account_type=self.cleaned_data['account_type']
        )
        
        return user

