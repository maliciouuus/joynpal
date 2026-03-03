from django import forms
from django.utils.translation import gettext_lazy as _
from ..models import AgencyProfile

class AgencyProfileForm(forms.ModelForm):
    """
    Formulaire complet pour le profil d'une agence.
    """
    class Meta:
        model = AgencyProfile
        fields = [
            'agency_name',
            'description',
            'website',
            'phone_number',
            'whatsapp_number',
            'telegram_username',
            'country',
            'city',
            'address',
            'logo',
            'cover_photo',
            'working_hours',
            'languages',
            'payment_methods',
            'verification_documents'
        ]
        widgets = {
            'agency_name': forms.TextInput(attrs={
                'class': 'form-control unicorn-input',
                'placeholder': _("Nom de l'agence"),
                'data-validation': 'required|min:3'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control unicorn-textarea',
                'rows': 5,
                'placeholder': _("Description de votre agence")
            }),
            'website': forms.URLInput(attrs={
                'class': 'form-control unicorn-input',
                'placeholder': _("Site web (optionnel)")
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control unicorn-input',
                'placeholder': _("Numéro de téléphone"),
                'data-validation': 'required|phone'
            }),
            'whatsapp_number': forms.TextInput(attrs={
                'class': 'form-control unicorn-input',
                'placeholder': _("Numéro WhatsApp (optionnel)")
            }),
            'telegram_username': forms.TextInput(attrs={
                'class': 'form-control unicorn-input',
                'placeholder': _("Nom d'utilisateur Telegram (optionnel)")
            }),
            'country': forms.Select(attrs={
                'class': 'form-control unicorn-select',
                'data-validation': 'required'
            }),
            'city': forms.Select(attrs={
                'class': 'form-control unicorn-select',
                'data-validation': 'required'
            }),
            'address': forms.TextInput(attrs={
                'class': 'form-control unicorn-input',
                'placeholder': _("Adresse"),
                'data-validation': 'required'
            }),
            'logo': forms.FileInput(attrs={
                'class': 'form-control unicorn-file',
                'accept': 'image/*'
            }),
            'cover_photo': forms.FileInput(attrs={
                'class': 'form-control unicorn-file',
                'accept': 'image/*'
            }),
            'working_hours': forms.Textarea(attrs={
                'class': 'form-control unicorn-textarea',
                'rows': 3,
                'placeholder': _("Horaires d'ouverture")
            }),
            'languages': forms.SelectMultiple(attrs={
                'class': 'form-control unicorn-select',
                'data-validation': 'required'
            }),
            'payment_methods': forms.SelectMultiple(attrs={
                'class': 'form-control unicorn-select',
                'data-validation': 'required'
            }),
            'verification_documents': forms.FileInput(attrs={
                'class': 'form-control unicorn-file',
                'accept': '.pdf,.jpg,.jpeg,.png',
                'multiple': True
            })
        }

class AgencyProfileFormSimplified(forms.ModelForm):
    """
    Version simplifiée du formulaire pour les mises à jour rapides.
    """
    class Meta:
        model = AgencyProfile
        fields = [
            'agency_name',
            'description',
            'phone_number',
            'country',
            'city',
            'working_hours'
        ]
        widgets = {
            'agency_name': forms.TextInput(attrs={
                'class': 'form-control unicorn-input',
                'placeholder': _("Nom de l'agence"),
                'data-validation': 'required|min:3'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control unicorn-textarea',
                'rows': 3,
                'placeholder': _("Description de votre agence")
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control unicorn-input',
                'placeholder': _("Numéro de téléphone"),
                'data-validation': 'required|phone'
            }),
            'country': forms.Select(attrs={
                'class': 'form-control unicorn-select',
                'data-validation': 'required'
            }),
            'city': forms.Select(attrs={
                'class': 'form-control unicorn-select',
                'data-validation': 'required'
            }),
            'working_hours': forms.Textarea(attrs={
                'class': 'form-control unicorn-textarea',
                'rows': 2,
                'placeholder': _("Horaires d'ouverture")
            })
        }
