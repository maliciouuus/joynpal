from django import forms
from hcaptcha.fields import hCaptchaField

class BlacklistForm(forms.Form):
    phone_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+33 6 12 34 56 78'
        })
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Threat details...',
            'rows': 4
        })
    )
    hcaptcha = hCaptchaField(theme='dark') 
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ajouter le champ username s'il n'existe pas
        if 'username' not in self.fields:
            self.fields['username'] = forms.CharField(
                max_length=150,
                required=True,
                widget=forms.TextInput(attrs={
                    'placeholder': 'Username',
                    'class': 'form-control'
                })
            ) 