from django import forms
from django.forms.widgets import Widget
from phonenumber_field.formfields import PhoneNumberField
from ...models import AgencyProfile, Country, City
from django.utils import translation
from ...templatetags.modular_json_translation import ModularTranslationSystem

def get_translated_placeholder(field_key, default_text):
    """
    Obtient le placeholder traduit pour un champ donné
    """
    try:
        current_language = translation.get_language()
        translator = ModularTranslationSystem()
        
        # Essayer de récupérer la traduction
        translated_text = translator.get_translation(
            f"ENTER_{field_key.upper()}", 
            "components/agency_profile", 
            current_language, 
            None
        )
        
        # Si la traduction existe et n'est pas la clé elle-même
        if translated_text and translated_text != f"ENTER_{field_key.upper()}":
            return translated_text
            
    except Exception as e:
        print(f"Erreur lors de la récupération de la traduction pour {field_key}: {e}")
    
    # Fallback vers le texte par défaut
    return default_text

def get_translated_empty_label(field_key, default_text):
    """
    Obtient le label vide traduit pour un champ donné
    """
    try:
        current_language = translation.get_language()
        translator = ModularTranslationSystem()
        
        # Essayer de récupérer la traduction
        translated_text = translator.get_translation(
            f"SELECT_{field_key.upper()}", 
            "components/agency_profile", 
            current_language, 
            None
        )
        
        # Si la traduction existe et n'est pas la clé elle-même
        if translated_text and translated_text != f"SELECT_{field_key.upper()}":
            return translated_text
            
    except Exception as e:
        print(f"Erreur lors de la récupération de la traduction pour {field_key}: {e}")
    
    # Fallback vers le texte par défaut
    return default_text

INDICATIFS = [
    ('+1', '🇺🇸 +1'), ('+7', '🇷🇺 +7'), ('+20', '🇪🇬 +20'), ('+27', '🇿🇦 +27'),
    ('+30', '🇬🇷 +30'), ('+31', '🇳🇱 +31'), ('+32', '🇧🇪 +32'), ('+33', '🇫🇷 +33'),
    ('+34', '🇪🇸 +34'), ('+36', '🇭🇺 +36'), ('+39', '🇮🇹 +39'), ('+40', '🇷🇴 +40'),
    ('+41', '🇨🇭 +41'), ('+43', '🇦🇹 +43'), ('+44', '🇬🇧 +44'), ('+45', '🇩🇰 +45'),
    ('+46', '🇸🇪 +46'), ('+47', '🇳🇴 +47'), ('+48', '🇵🇱 +48'), ('+49', '🇩🇪 +49'),
    ('+51', '🇵🇪 +51'), ('+52', '🇲🇽 +52'), ('+53', '🇨🇺 +53'), ('+54', '🇦🇷 +54'),
    ('+55', '🇧🇷 +55'), ('+56', '🇨🇱 +56'), ('+57', '🇨🇴 +57'), ('+58', '🇻🇪 +58'),
    ('+60', '🇲🇾 +60'), ('+61', '🇦🇺 +61'), ('+62', '🇮🇩 +62'), ('+63', '🇵🇭 +63'),
    ('+64', '🇳🇿 +64'), ('+65', '🇸🇬 +65'), ('+66', '🇹🇭 +66'), ('+81', '🇯🇵 +81'),
    ('+82', '🇰🇷 +82'), ('+84', '🇻🇳 +84'), ('+86', '🇨🇳 +86'), ('+90', '🇹🇷 +90'),
    ('+91', '🇮🇳 +91'), ('+92', '🇵🇰 +92'), ('+93', '🇦🇫 +93'), ('+94', '🇱🇰 +94'),
    ('+95', '🇲🇲 +95'), ('+98', '🇮🇷 +98'), ('+211', '🇸🇹 +211'), ('+212', '🇲🇦 +212'),
    ('+213', '🇩🇿 +213'), ('+216', '🇹🇳 +216'), ('+218', '🇱🇾 +218'), ('+220', '🇬🇲 +220'),
    ('+221', '🇸🇳 +221'), ('+222', '🇲🇷 +222'), ('+223', '🇲🇱 +223'), ('+224', '🇬🇳 +224'),
    ('+225', '🇨🇮 +225'), ('+226', '🇧🇫 +226'), ('+227', '🇳🇪 +227'), ('+228', '🇹🇬 +228'),
    ('+229', '🇧🇯 +229'), ('+230', '🇲🇺 +230'), ('+231', '🇱🇷 +231'), ('+232', '🇸🇱 +232'),
    ('+233', '🇬🇭 +233'), ('+234', '🇳🇬 +234'), ('+235', '🇹🇩 +235'), ('+236', '🇨🇫 +236'),
    ('+237', '🇨🇲 +237'), ('+238', '🇨🇻 +238'), ('+239', '🇸🇹 +239'), ('+240', '🇬🇶 +240'),
    ('+241', '🇬🇦 +241'), ('+242', '🇨🇬 +242'), ('+243', '🇨🇩 +243'), ('+244', '🇦🇴 +244'),
    ('+245', '🇬🇼 +245'), ('+246', '🇮🇴 +246'), ('+247', '🇦🇨 +247'), ('+248', '🇸🇨 +248'),
    ('+249', '🇸🇩 +249'), ('+250', '🇷🇼 +250'), ('+251', '🇪🇹 +251'), ('+252', '🇸🇴 +252'),
    ('+253', '🇩🇯 +253'), ('+254', '🇰🇪 +254'), ('+255', '🇹🇿 +255'), ('+256', '🇺🇬 +256'),
    ('+257', '🇧🇮 +257'), ('+258', '🇲🇿 +258'), ('+260', '🇿🇲 +260'), ('+261', '🇲🇬 +261'),
    ('+262', '🇷🇪 +262'), ('+263', '🇿🇼 +263'), ('+264', '🇳🇦 +264'), ('+265', '🇲🇼 +265'),
    ('+266', '🇱🇸 +266'), ('+267', '🇧🇼 +267'), ('+268', '🇸🇿 +268'), ('+269', '🇰🇲 +269'),
    ('+290', '🇸🇭 +290'), ('+291', '🇪🇷 +291'), ('+297', '🇦🇼 +297'), ('+298', '🇫🇴 +298'),
    ('+299', '🇬🇱 +299'), ('+350', '🇬🇮 +350'), ('+351', '🇵🇹 +351'), ('+352', '🇱🇺 +352'),
    ('+353', '🇮🇪 +353'), ('+354', '🇮🇸 +354'), ('+355', '🇦🇱 +355'), ('+356', '🇲🇹 +356'),
    ('+357', '🇨🇾 +357'), ('+358', '🇫🇮 +358'), ('+359', '🇧🇬 +359'), ('+370', '🇱🇹 +370'),
    ('+371', '🇱🇻 +371'), ('+372', '🇪🇪 +372'), ('+373', '🇲🇩 +373'), ('+374', '🇦🇲 +374'),
    ('+375', '🇧🇾 +375'), ('+376', '🇦🇩 +376'), ('+377', '🇲🇨 +377'), ('+378', '🇸🇲 +378'),
    ('+380', '🇺🇦 +380'), ('+381', '🇷🇸 +381'), ('+382', '🇲🇪 +382'), ('+383', '🇽🇰 +383'),
    ('+385', '🇭🇷 +385'), ('+386', '🇸🇮 +386'), ('+387', '🇧🇦 +387'), ('+389', '🇲🇰 +389'),
    ('+420', '🇨🇿 +420'), ('+421', '🇸🇰 +421'), ('+423', '🇱🇮 +423'), ('+500', '🇫🇰 +500'),
    ('+501', '🇧🇿 +501'), ('+502', '🇬🇹 +502'), ('+503', '🇸🇻 +503'), ('+504', '🇭🇳 +504'),
    ('+505', '🇳🇮 +505'), ('+506', '🇨🇷 +506'), ('+507', '🇵🇦 +507'), ('+508', '🇵🇲 +508'),
    ('+509', '🇭🇹 +509'), ('+590', '🇬🇵 +590'), ('+591', '🇧🇴 +591'), ('+592', '🇬🇾 +592'),
    ('+593', '🇪🇨 +593'), ('+594', '🇬🇫 +594'), ('+595', '🇵🇾 +595'), ('+596', '🇲🇶 +596'),
    ('+597', '🇸🇷 +597'), ('+598', '🇺🇾 +598'), ('+599', '🇨🇼 +599'), ('+670', '🇹🇱 +670'),
    ('+672', '🇳🇫 +672'), ('+673', '🇧🇳 +673'), ('+674', '🇳🇷 +674'), ('+675', '🇵🇬 +675'),
    ('+676', '🇹🇴 +676'), ('+677', '🇸🇧 +677'), ('+678', '🇻🇺 +678'), ('+679', '🇫🇯 +679'),
    ('+680', '🇵🇼 +680'), ('+681', '🇼🇫 +681'), ('+682', '🇨🇰 +682'), ('+683', '🇳🇺 +683'),
    ('+685', '🇼🇸 +685'), ('+686', '🇰🇮 +686'), ('+687', '🇳🇨 +687'), ('+688', '🇹🇻 +688'),
    ('+689', '🇵🇫 +689'), ('+690', '🇹🇰 +690'), ('+691', '🇫🇲 +691'), ('+692', '🇲🇭 +692'),
    ('+800', '+800'), ('+808', '+808'), ('+850', '🇰🇵 +850'), ('+852', '🇭🇰 +852'),
    ('+853', '🇲🇴 +853'), ('+855', '🇰🇭 +855'), ('+856', '🇱🇦 +856'), ('+870', '+870'),
    ('+878', '+878'), ('+880', '🇧🇩 +880'), ('+881', '+881'), ('+882', '+882'),
    ('+883', '+883'), ('+886', '🇹🇼 +886'), ('+888', '+888'), ('+960', '🇲🇻 +960'),
    ('+961', '🇱🇧 +961'), ('+962', '🇯🇴 +962'), ('+963', '🇸🇾 +963'), ('+964', '🇮🇶 +964'),
    ('+965', '🇰🇼 +965'), ('+966', '🇸🇦 +966'), ('+967', '🇾🇪 +967'), ('+968', '🇴🇲 +968'),
    ('+970', '🇵🇸 +970'), ('+971', '🇦🇪 +971'), ('+972', '🇮🇱 +972'), ('+973', '🇧🇭 +973'),
    ('+974', '🇶🇦 +974'), ('+975', '🇧🇹 +975'), ('+976', '🇲🇳 +976'), ('+977', '🇳🇵 +977'),
    ('+979', '+979'), ('+992', '🇹🇯 +992'), ('+993', '🇹🇲 +993'), ('+994', '🇦🇿 +994'),
    ('+995', '🇬🇪 +995'), ('+996', '🇰🇬 +996'), ('+998', '🇺🇿 +998'),
]

class AgencyProfileForm(forms.ModelForm):
    # Champ personnalisé pour l'upload de photo
    photo = forms.FileField(required=False, widget=forms.FileInput(attrs={"class": "form-control"}))
    indicatif = forms.ChoiceField(choices=INDICATIFS, widget=forms.Select(attrs={'class': 'form-select'}))
    phone_number = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    country = forms.ModelChoiceField(
        queryset=Country.objects.filter(active=True).order_by('code'),
        widget=forms.Select(attrs={'class': 'form-select'}),
        required=False,
        empty_label="Select a country"
    )
    city = forms.ModelChoiceField(
        queryset=City.objects.none(),  # Queryset vide par défaut
        widget=forms.Select(attrs={'class': 'form-select'}),
        required=False,
        empty_label="Select a city"
    )
    
    class Meta:
        model = AgencyProfile
        fields = ['agency_name', 'description', 'website', 'photo', 'indicatif', 'phone_number', 'country', 'city', 'whatsapp', 'viber', 'telegram', 'line', 'wechat', 'telegram_id', 'line_id', 'wechat_id']

class AgencyProfileFormSimplified(forms.ModelForm):
    """Formulaire simplifié pour l'agence - avec champ photo et sans indicatif redondant"""
    
    # 🖼️ CHAMP PHOTO AJOUTÉ
    photo = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*',
            'style': 'display: none;'  # Caché car géré par JavaScript
        }),
        help_text="Upload agency photo"
    )
    
    phone_number = PhoneNumberField(
        required=False, 
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': '+33123456789'
        }),
        help_text="Include country code (e.g., +33123456789)"
    )
    country = forms.ModelChoiceField(
        queryset=Country.objects.filter(active=True).order_by('code'),
        widget=forms.Select(attrs={'class': 'agency-select'}),
        required=False,
        empty_label="Select a country"
    )
    city = forms.ModelChoiceField(
        queryset=City.objects.none(),  # Sera ajusté dynamiquement
        widget=forms.Select(attrs={'class': 'agency-select'}),
        required=False,
        empty_label="Select a city"
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Ajuster le queryset du champ city si un pays est fourni dans les données
        if args and args[0]:  # Si des données POST sont fournies
            country_id = args[0].get('country')
            if country_id:
                self.fields['city'].queryset = City.objects.filter(country_id=country_id).order_by('code')
        
        # Ajuster le queryset si l'instance a déjà un pays
        elif self.instance and self.instance.country:
            self.fields['city'].queryset = City.objects.filter(country=self.instance.country).order_by('code')
        
        # Configuration dynamique des placeholders et labels
        self._configure_dynamic_translations()
    
    def _configure_dynamic_translations(self):
        """
        Configure les placeholders et labels de manière dynamique selon la langue
        """
        # Configuration des placeholders
        self.fields['agency_name'].widget.attrs['placeholder'] = get_translated_placeholder(
            'agency_name', 'Enter agency name'
        )
        self.fields['description'].widget.attrs['placeholder'] = get_translated_placeholder(
            'description', 'Describe your agency services...'
        )
        self.fields['website'].widget.attrs['placeholder'] = get_translated_placeholder(
            'website', 'https://yourwebsite.com'
        )
        self.fields['telegram_id'].widget.attrs['placeholder'] = get_translated_placeholder(
            'telegram_id', '@username'
        )
        self.fields['line_id'].widget.attrs['placeholder'] = get_translated_placeholder(
            'line_id', 'Line ID'
        )
        self.fields['wechat_id'].widget.attrs['placeholder'] = get_translated_placeholder(
            'wechat_id', 'WeChat ID'
        )
        
        # Configuration des labels vides
        self.fields['country'].empty_label = get_translated_empty_label(
            'country', 'Select a country'
        )
        self.fields['city'].empty_label = get_translated_empty_label(
            'city', 'Select a city'
        )
    
    class Meta:
        model = AgencyProfile
        fields = ['agency_name', 'description', 'website', 'photo', 'phone_number', 'country', 'city', 'whatsapp', 'viber', 'telegram', 'line', 'wechat', 'telegram_id', 'line_id', 'wechat_id']
        widgets = {
            'agency_name': forms.TextInput(attrs={'class': 'agency-input', 'placeholder': 'Enter agency name'}),
            'description': forms.Textarea(attrs={'class': 'agency-textarea', 'rows': 4, 'placeholder': 'Describe your agency services...'}),
            'website': forms.URLInput(attrs={'class': 'agency-input', 'placeholder': 'https://yourwebsite.com'}),
            'whatsapp': forms.CheckboxInput(attrs={'class': 'messenger-checkbox'}),
            'viber': forms.CheckboxInput(attrs={'class': 'messenger-checkbox'}),
            'telegram': forms.CheckboxInput(attrs={'class': 'messenger-checkbox'}),
            'line': forms.CheckboxInput(attrs={'class': 'messenger-checkbox'}),
            'wechat': forms.CheckboxInput(attrs={'class': 'messenger-checkbox'}),
            'telegram_id': forms.TextInput(attrs={'class': 'messenger-input', 'placeholder': '@username'}),
            'line_id': forms.TextInput(attrs={'class': 'messenger-input', 'placeholder': 'Line ID'}),
            'wechat_id': forms.TextInput(attrs={'class': 'messenger-input', 'placeholder': 'WeChat ID'}),
        } 