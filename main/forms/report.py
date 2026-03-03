"""
🚨 Report Forms - Formulaires de signalement
"""
from django import forms
from django.utils.translation import gettext_lazy as _
from main.models import ProfileReport


class ProfileReportForm(forms.ModelForm):
    """
    Formulaire de signalement de profil
    """
    
    reporter_email = forms.EmailField(
        required=False,
        label=_("Your email (optional)"),
        help_text=_("We may contact you for additional information"),
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@example.com'
        })
    )
    
    class Meta:
        model = ProfileReport
        fields = ['reason', 'description', 'reporter_email']
        widgets = {
            'reason': forms.Select(attrs={
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': _('Please provide detailed information about why you are reporting this profile...')
            }),
        }
        labels = {
            'reason': _('Reason for report'),
            'description': _('Description'),
        }
    
    def clean_description(self):
        """Validation de la description"""
        description = self.cleaned_data.get('description', '')
        
        if len(description) < 20:
            raise forms.ValidationError(
                _('Please provide more details (minimum 20 characters)')
            )
        
        if len(description) > 2000:
            raise forms.ValidationError(
                _('Description is too long (maximum 2000 characters)')
            )
        
        return description

