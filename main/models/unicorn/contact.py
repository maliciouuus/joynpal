"""
Unicorn Contact Information Model
Informations de contact pour le profil escort
"""
from django.db import models
from main.models.mixins import TranslatedChoicesMixin
from django.utils.translation import gettext_lazy as _

class UnicornContactInfo(TranslatedChoicesMixin, models.Model):
    """
    📞 Informations de Contact Unicorn
    Gère tous les moyens de contact de l'escort
    """
    
    # Relation avec le profil principal
    profile = models.OneToOneField(
        'UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='contact_info'
    )
    
    # 📞 CONTACT
    country_code = models.CharField(
        max_length=10,
        choices=[
            ('', 'Select Country'),
            ('+972', '🇮🇱 Israel (+972)'),
            ('+1', '🇺🇸 USA (+1)'),
            ('+44', '🇬🇧 UK (+44)'),
            ('+33', '🇫🇷 France (+33)'),
            ('+49', '🇩🇪 Germany (+49)'),
            ('+34', '🇪🇸 Spain (+34)'),
            ('+39', '🇮🇹 Italy (+39)'),
            ('+7', '🇷🇺 Russia (+7)'),
            ('+380', '🇺🇦 Ukraine (+380)'),
            ('+48', '🇵🇱 Poland (+48)'),
            ('+40', '🇷🇴 Romania (+40)'),
            ('+359', '🇧🇬 Bulgaria (+359)'),
            ('+30', '🇬🇷 Greece (+30)'),
            ('+90', '🇹🇷 Turkey (+90)'),
            ('+966', '🇸🇦 Saudi Arabia (+966)'),
            ('+971', '🇦🇪 UAE (+971)'),
            ('+98', '🇮🇷 Iran (+98)'),
            ('+92', '🇵🇰 Pakistan (+92)'),
            ('+91', '🇮🇳 India (+91)'),
            ('+86', '🇨🇳 China (+86)'),
            ('+81', '🇯🇵 Japan (+81)'),
            ('+82', '🇰🇷 South Korea (+82)'),
            ('+66', '🇹🇭 Thailand (+66)'),
            ('+84', '🇻🇳 Vietnam (+84)'),
            ('+63', '🇵🇭 Philippines (+63)'),
            ('+62', '🇮🇩 Indonesia (+62)'),
            ('+60', '🇲🇾 Malaysia (+60)'),
            ('+65', '🇸🇬 Singapore (+65)'),
            ('+61', '🇦🇺 Australia (+61)'),
            ('+1', '🇨🇦 Canada (+1)'),
            ('+55', '🇧🇷 Brazil (+55)'),
            ('+54', '🇦🇷 Argentina (+54)'),
            ('+52', '🇲🇽 Mexico (+52)'),
            ('+57', '🇨🇴 Colombia (+57)'),
            ('+58', '🇻🇪 Venezuela (+58)'),
            ('+56', '🇨🇱 Chile (+56)'),
            ('+51', '🇵🇪 Peru (+51)'),
            ('+593', '🇪🇨 Ecuador (+593)'),
            ('+591', '🇧🇴 Bolivia (+591)'),
            ('+595', '🇵🇾 Paraguay (+595)'),
            ('+598', '🇺🇾 Uruguay (+598)'),
            ('+27', '🇿🇦 South Africa (+27)'),
            ('+20', '🇪🇬 Egypt (+20)'),
            ('+212', '🇲🇦 Morocco (+212)'),
            ('+213', '🇩🇿 Algeria (+213)'),
            ('+216', '🇹🇳 Tunisia (+216)'),
            ('+218', '🇱🇾 Libya (+218)'),
            ('+249', '🇸🇩 Sudan (+249)'),
            ('+251', '🇪🇹 Ethiopia (+251)'),
            ('+254', '🇰🇪 Kenya (+254)'),
            ('+234', '🇳🇬 Nigeria (+234)'),
            ('+233', '🇬🇭 Ghana (+233)'),
            ('+221', '🇸🇳 Senegal (+221)'),
            ('+225', '🇨🇮 Ivory Coast (+225)'),
            ('+237', '🇨🇲 Cameroon (+237)'),
            ('+243', '🇨🇩 Congo (+243)'),
            ('+256', '🇺🇬 Uganda (+256)'),
            ('+255', '🇹🇿 Tanzania (+255)'),
            ('+263', '🇿🇼 Zimbabwe (+263)'),
            ('+267', '🇧🇼 Botswana (+267)'),
            ('+264', '🇳🇦 Namibia (+264)'),
            ('+260', '🇿🇲 Zambia (+260)'),
            ('+265', '🇲🇼 Malawi (+265)'),
            ('+258', '🇲🇿 Mozambique (+258)'),
            ('+244', '🇦🇴 Angola (+244)'),
            ('+261', '🇲🇬 Madagascar (+261)'),
            ('+230', '🇲🇺 Mauritius (+230)'),
            ('+248', '🇸🇨 Seychelles (+248)'),
        ],
        default='+972',
        help_text="Country calling code"
    )
    
    phone = models.CharField(
        max_length=20,
        blank=True,
        default='',
        help_text="Your phone number (without country code)"
    )
    
    # 📱 MESSAGING APPS
    whatsapp = models.BooleanField(default=False, help_text="Available on WhatsApp")
    viber = models.BooleanField(default=False, help_text="Available on Viber")
    telegram = models.BooleanField(default=False, help_text="Available on Telegram")
    line = models.BooleanField(default=False, help_text="Available on Line")
    wechat = models.BooleanField(default=False, help_text="Available on WeChat")
    snapchat = models.BooleanField(default=False, help_text="Available on Snapchat")
    
    # 📞 CONTACT IDS
    telegram_id = models.CharField(
        max_length=50,
        blank=True,
        help_text="Telegram @username"
    )
    line_id = models.CharField(
        max_length=50,
        blank=True,
        help_text="Line ID or username"
    )
    wechat_id = models.CharField(
        max_length=50,
        blank=True,
        help_text="WeChat ID or username"
    )
    snapchat_id = models.CharField(
        max_length=50,
        blank=True,
        help_text="Snapchat username"
    )
    
    # 🌐 ONLINE PRESENCE
    website = models.URLField(
        blank=True,
        help_text="Your website"
    )
    
    class Meta:
        verbose_name = "📞 Unicorn Contact Info"
        verbose_name_plural = "📞 Unicorn Contact Infos"
    
    def __str__(self):
        return f"📞 Contact for {self.profile.escort_name}"
    
    def get_contact_methods(self):
        """Retourne les méthodes de contact disponibles"""
        methods = []
        if self.phone:
            methods.append('Phone')
        if self.whatsapp:
            methods.append('WhatsApp')
        if self.viber:
            methods.append('Viber')
        if self.website:
            methods.append('Website')
        return methods
