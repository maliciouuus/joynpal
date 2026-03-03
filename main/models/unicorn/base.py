"""
Base Unicorn Escort Profile Model
Modèle principal avec les informations de base
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.utils.text import slugify
import uuid
from main.models.mixins import TranslatedChoicesMixin

class UnicornEscortProfile(TranslatedChoicesMixin, models.Model):
    """
    Modèle Principal Unicorn Escort Profile
    Contient les informations de base et fait le lien avec les autres modules
    """
    
    # Relation avec l'utilisateur
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE,
        related_name='unicorn_profile'
    )
    
    # 👤 BASIC INFO
    escort_name = models.CharField(
        max_length=50, 
        help_text="Your escort name (will be publicly shown)"
    )
    
    gender = models.CharField(
        max_length=15,
        choices=[
            ('female', 'Female'),
            ('male', 'Male'),
            ('transsexual', 'Transsexual'),
        ],
        help_text="Your gender"
    )
    
    # 🌍 ETHNICITY & NATIONALITY
    ethnicity = models.CharField(
        max_length=20,
        choices=[
            ('', 'Select Ethnicity'),
            ('caucasian', 'Caucasian'),
            ('black', 'Black'),
            ('asian', 'Asian'),
            ('latin', 'Latin'),
            ('indian', 'Indian'),
            ('arabic', 'Arabic'),
            ('mixed', 'Mixed'),
            ('other', 'Other'),
        ],
        blank=True,
        help_text="Your ethnicity"
    )
    
    nationality = models.CharField(
        max_length=50,
        choices=[
            ('', 'Select Nationality'),
            # 🌍 Europe
            ('albanian', 'Albanian'),
            ('andorran', 'Andorran'),
            ('armenian', 'Armenian'),
            ('austrian', 'Austrian'),
            ('azerbaijani', 'Azerbaijani'),
            ('belarusian', 'Belarusian'),
            ('belgian', 'Belgian'),
            ('bosnian', 'Bosnian'),
            ('british', 'British'),
            ('bulgarian', 'Bulgarian'),
            ('croatian', 'Croatian'),
            ('cypriot', 'Cypriot'),
            ('czech', 'Czech'),
            ('danish', 'Danish'),
            ('dutch', 'Dutch'),
            ('estonian', 'Estonian'),
            ('finnish', 'Finnish'),
            ('french', 'French'),
            ('georgian', 'Georgian'),
            ('german', 'German'),
            ('greek', 'Greek'),
            ('hungarian', 'Hungarian'),
            ('icelandic', 'Icelandic'),
            ('irish', 'Irish'),
            ('italian', 'Italian'),
            ('kazakhstani', 'Kazakhstani'),
            ('kosovan', 'Kosovan'),
            ('latvian', 'Latvian'),
            ('lithuanian', 'Lithuanian'),
            ('luxembourgish', 'Luxembourgish'),
            ('macedonian', 'Macedonian'),
            ('maltese', 'Maltese'),
            ('moldovan', 'Moldovan'),
            ('montenegrin', 'Montenegrin'),
            ('norwegian', 'Norwegian'),
            ('polish', 'Polish'),
            ('portuguese', 'Portuguese'),
            ('romanian', 'Romanian'),
            ('russian', 'Russian'),
            ('serbian', 'Serbian'),
            ('slovak', 'Slovak'),
            ('slovenian', 'Slovenian'),
            ('spanish', 'Spanish'),
            ('swedish', 'Swedish'),
            ('swiss', 'Swiss'),
            ('turkish', 'Turkish'),
            ('ukrainian', 'Ukrainian'),
            # 🌏 Asia
            ('afghan', 'Afghan'),
            ('bangladeshi', 'Bangladeshi'),
            ('bhutanese', 'Bhutanese'),
            ('bruneian', 'Bruneian'),
            ('burmese', 'Burmese'),
            ('cambodian', 'Cambodian'),
            ('chinese', 'Chinese'),
            ('indian', 'Indian'),
            ('indonesian', 'Indonesian'),
            ('iranian', 'Iranian'),
            ('iraqi', 'Iraqi'),
            ('israeli', 'Israeli'),
            ('japanese', 'Japanese'),
            ('jordanian', 'Jordanian'),
            ('korean', 'Korean'),
            ('kuwaiti', 'Kuwaiti'),
            ('kyrgyzstani', 'Kyrgyzstani'),
            ('laotian', 'Laotian'),
            ('lebanese', 'Lebanese'),
            ('malaysian', 'Malaysian'),
            ('maldivian', 'Maldivian'),
            ('mongolian', 'Mongolian'),
            ('nepalese', 'Nepalese'),
            ('omani', 'Omani'),
            ('pakistani', 'Pakistani'),
            ('palestinian', 'Palestinian'),
            ('filipino', 'Filipino'),
            ('qatari', 'Qatari'),
            ('saudi', 'Saudi'),
            ('singaporean', 'Singaporean'),
            ('sri_lankan', 'Sri Lankan'),
            ('syrian', 'Syrian'),
            ('taiwanese', 'Taiwanese'),
            ('tajikistani', 'Tajikistani'),
            ('thai', 'Thai'),
            ('timorese', 'Timorese'),
            ('turkmen', 'Turkmen'),
            ('emirati', 'Emirati'),
            ('uzbekistani', 'Uzbekistani'),
            ('vietnamese', 'Vietnamese'),
            ('yemeni', 'Yemeni'),
            # 🌍 Africa
            ('algerian', 'Algerian'),
            ('angolan', 'Angolan'),
            ('beninese', 'Beninese'),
            ('botswanan', 'Botswanan'),
            ('burkinabe', 'Burkinabe'),
            ('burundian', 'Burundian'),
            ('cameroonian', 'Cameroonian'),
            ('cape_verdean', 'Cape Verdean'),
            ('chadian', 'Chadian'),
            ('comorian', 'Comorian'),
            ('congolese', 'Congolese'),
            ('djiboutian', 'Djiboutian'),
            ('egyptian', 'Egyptian'),
            ('equatorial_guinean', 'Equatorial Guinean'),
            ('eritrean', 'Eritrean'),
            ('ethiopian', 'Ethiopian'),
            ('gabonese', 'Gabonese'),
            ('gambian', 'Gambian'),
            ('ghanaian', 'Ghanaian'),
            ('guinean', 'Guinean'),
            ('ivorian', 'Ivorian'),
            ('kenyan', 'Kenyan'),
            ('lesotho', 'Lesotho'),
            ('liberian', 'Liberian'),
            ('libyan', 'Libyan'),
            ('madagascan', 'Madagascan'),
            ('malawian', 'Malawian'),
            ('malian', 'Malian'),
            ('mauritanian', 'Mauritanian'),
            ('mauritian', 'Mauritian'),
            ('moroccan', 'Moroccan'),
            ('mozambican', 'Mozambican'),
            ('namibian', 'Namibian'),
            ('nigerien', 'Nigerien'),
            ('nigerian', 'Nigerian'),
            ('rwandan', 'Rwandan'),
            ('senegalese', 'Senegalese'),
            ('seychellois', 'Seychellois'),
            ('sierra_leonean', 'Sierra Leonean'),
            ('somali', 'Somali'),
            ('south_african', 'South African'),
            ('south_sudanese', 'South Sudanese'),
            ('sudanese', 'Sudanese'),
            ('tanzanian', 'Tanzanian'),
            ('togolese', 'Togolese'),
            ('tunisian', 'Tunisian'),
            ('ugandan', 'Ugandan'),
            ('zambian', 'Zambian'),
            ('zimbabwean', 'Zimbabwean'),
            # 🌎 Americas
            ('american', 'American'),
            ('argentine', 'Argentine'),
            ('bahamian', 'Bahamian'),
            ('barbadian', 'Barbadian'),
            ('belizean', 'Belizean'),
            ('bolivian', 'Bolivian'),
            ('brazilian', 'Brazilian'),
            ('canadian', 'Canadian'),
            ('chilean', 'Chilean'),
            ('colombian', 'Colombian'),
            ('costa_rican', 'Costa Rican'),
            ('cuban', 'Cuban'),
            ('dominican', 'Dominican'),
            ('ecuadorian', 'Ecuadorian'),
            ('salvadoran', 'Salvadoran'),
            ('guatemalan', 'Guatemalan'),
            ('guyanese', 'Guyanese'),
            ('haitian', 'Haitian'),
            ('honduran', 'Honduran'),
            ('jamaican', 'Jamaican'),
            ('mexican', 'Mexican'),
            ('nicaraguan', 'Nicaraguan'),
            ('panamanian', 'Panamanian'),
            ('paraguayan', 'Paraguayan'),
            ('peruvian', 'Peruvian'),
            ('puerto_rican', 'Puerto Rican'),
            ('surinamese', 'Surinamese'),
            ('trinidadian', 'Trinidadian'),
            ('uruguayan', 'Uruguayan'),
            ('venezuelan', 'Venezuelan'),
            # 🌏 Oceania
            ('australian', 'Australian'),
            ('fijian', 'Fijian'),
            ('new_zealander', 'New Zealander'),
            ('papuan', 'Papuan'),
            ('samoan', 'Samoan'),
            ('tongan', 'Tongan'),
            # 🌍 Other
            ('other', 'Other'),
        ],
        blank=True,
        help_text="Your nationality"
    )
    
    # 💇‍♀️ HAIR & EYES
    hair_color = models.CharField(
        max_length=20,
        choices=[
            ('', 'Select Hair Color'),
            ('black', 'Black'),
            ('brown', 'Brown'),
            ('blonde', 'Blonde'),
            ('red', 'Red'),
            ('grey', 'Grey'),
            ('white', 'White'),
            ('other', 'Other'),
        ],
        blank=True,
        help_text="Your hair color"
    )
    
    hair_length = models.CharField(
        max_length=20,
        choices=[
            ('', 'Select Hair Length'),
            ('short', 'Short'),
            ('medium', 'Medium'),
            ('long', 'Long'),
            ('very_long', 'Very Long'),
        ],
        blank=True,
        help_text="Your hair length"
    )
    
    eye_color = models.CharField(
        max_length=20,
        choices=[
            ('', 'Select Eye Color'),
            ('brown', 'Brown'),
            ('blue', 'Blue'),
            ('green', 'Green'),
            ('hazel', 'Hazel'),
            ('grey', 'Grey'),
            ('amber', 'Amber'),
            ('other', 'Other'),
        ],
        blank=True,
        help_text="Your eye color"
    )
    
    # 📏 BODY MEASUREMENTS
    height = models.IntegerField(
        blank=True,
        null=True,
        help_text="Height in cm (e.g., 170)"
    )
    
    weight = models.IntegerField(
        blank=True,
        null=True,
        help_text="Weight in kg (e.g., 60)"
    )
    
    # 💪 BODY TYPE
    body_type = models.CharField(
        max_length=20,
        choices=[
            ('', 'Select Body Type'),
            ('slim', 'Slim'),
            ('athletic', 'Athletic'),
            ('average', 'Average'),
            ('curvy', 'Curvy'),
            ('voluptuous', 'Voluptuous'),
            ('bbw', 'BBW'),
            ('muscular', 'Muscular'),
        ],
        blank=True,
        help_text="Body type/silhouette"
    )
    
    # 💄 BUST CHARACTERISTICS
    bust_type = models.CharField(
        max_length=20,
        choices=[
            ('', 'Select Bust Type'),
            ('natural', 'Natural'),
            ('silicone', 'Silicone'),
        ],
        blank=True,
        help_text="Bust type"
    )
    
    breast_size = models.CharField(
        max_length=10,
        choices=[
            ('', 'Select Cup Size'),
            ('A', 'A Cup'),
            ('B', 'B Cup'),
            ('C', 'C Cup'),
            ('D', 'D Cup'),
            ('DD', 'DD Cup'),
            ('E', 'E Cup'),
            ('F', 'F Cup'),
            ('G', 'G Cup'),
            ('G+', 'G+ Cup'),
        ],
        blank=True,
        help_text="Breast/cup size"
    )
    
    # 🪒 PERSONAL CARE
    pubic_hair = models.CharField(
        max_length=20,
        choices=[
            ('natural', 'Natural'),
            ('trimmed', 'Trimmed'),
            ('shaved', 'Shaved'),
            ('waxed', 'Waxed'),
        ],
        blank=True,
        help_text="Pubic hair style"
    )
    
    has_tattoos = models.BooleanField(
        default=False,
        help_text="Do you have tattoos?"
    )
    
    has_piercings = models.BooleanField(
        default=False,
        help_text="Do you have piercings?"
    )
    
    # 📅 AGE
    age = models.IntegerField(
        default=18,
        help_text="Your age (18-99)"
    )
    
    # 🌍 LOCATION - Supprimé car géré par UnicornLocation
    
    # 📝 DESCRIPTION
    about_me = models.TextField(
        max_length=1000,
        default="",
        help_text="About the escort (html code will be removed)"
    )
    
    # 📸 PHOTO
    photo = models.ImageField(
        upload_to='unicorn_escorts/',
        null=True,
        blank=True,
        help_text="Your main photo"
    )
    
    # 🏢 RELATION AVEC AgencyProfile (pour les agences)
    agency = models.ForeignKey(
        'main.AgencyProfile',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='unicorn_profiles',
        help_text="Agence qui gère ce profil (si applicable)"
    )
    
    # 🔗 SEO & URL
    slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True,
        help_text="SEO-friendly URL slug (auto-generated)"
    )
    
    # 📊 STATUTS SIMPLES
    is_complete = models.BooleanField(default=False, help_text="Profile is complete")
    is_active = models.BooleanField(default=False, help_text="Profile is active")
    verified_id = models.BooleanField(default=False, help_text="ID verified by admin")
    creator_certified = models.BooleanField(default=False, help_text="Creator certified by admin")
    
    # 🛡️ SYSTÈME DE MODÉRATION SIMPLIFIÉ (Adapté pour grosses agences)
    MODERATION_STATUS_CHOICES = [
        ('ACTIVE', 'Active - Visible on site'),
        ('PENDING_MODERATION', 'Pending Moderation'),
        ('REJECTED', 'Rejected - Hidden'),
        ('SUSPENDED', 'Suspended by Admin'),
    ]
    
    moderation_status = models.CharField(
        max_length=20,
        choices=MODERATION_STATUS_CHOICES,
        default='PENDING_MODERATION',
        db_index=True,
        help_text="Current moderation status of the profile"
    )
    
    last_approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_unicorn_profiles',
        help_text="Admin who approved the profile"
    )
    
    last_approved_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the profile was last approved"
    )
    
    rejection_reason = models.TextField(
        blank=True,
        help_text="Reason for rejection (sent to escort via email)"
    )
    
    admin_notes = models.TextField(
        blank=True,
        help_text="Internal admin notes (not sent to escort)"
    )
    
    moderation_history = models.JSONField(
        default=list,
        blank=True,
        help_text="History of moderation decisions"
    )
    
    is_first_approval = models.BooleanField(
        default=True,
        help_text="True if profile has never been approved before"
    )
    
    last_modified_by_escort_at = models.DateTimeField(
        auto_now=True,
        help_text="Last time escort modified the profile"
    )
    
    # 🚨 MODERATION & BAN
    is_banned = models.BooleanField(default=False, help_text="Account is banned")
    ban_reason = models.TextField(blank=True, help_text="Reason for ban")
    banned_at = models.DateTimeField(null=True, blank=True, help_text="When account was banned")
    ban_expires_at = models.DateTimeField(null=True, blank=True, help_text="When ban expires (null = permanent)")
    suspension_reason = models.TextField(blank=True, help_text="Reason for suspension")
    suspended_at = models.DateTimeField(null=True, blank=True, help_text="When profile was suspended")
    
    # 🗑️ SOFT DELETE FIELDS
    deleted_at = models.DateTimeField(null=True, blank=True, help_text="When profile was deleted (soft delete)")
    deleted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='deleted_profiles',
        help_text="User who deleted this profile"
    )
    
    # 🕐 TIMESTAMPS
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Unicorn Escort Profile"
        verbose_name_plural = "Unicorn Escort Profiles"
        ordering = ['-created_at']
    
    def __str__(self):
        city_name = ""
        if hasattr(self, 'location') and self.location and self.location.city:
            city_name = self.location.city.get_name()
        return f"{self.escort_name} ({city_name})" if city_name else f"{self.escort_name}"
 
    @property
    def primary_photo(self):
        """Return the main active photo for this profile (prefers primary flag).
        🔒 SÉCURITÉ: EXCLUT ABSOLUMENT les photos de vérification (carte d'identité).
        """
        if hasattr(self, '_cached_primary_photo'):
            return self._cached_primary_photo

        photo = (
            self.media_files.filter(
                media_type='photo', 
                is_active=True
            )
            .exclude(photo_type='verification')  # 🔒 EXCLURE les photos de vérification
            .order_by('-is_primary', 'display_order', '-created_at')
            .first()
        )
        self._cached_primary_photo = photo
        return photo

    @property
    def primary_photo_url(self):
        photo = self.primary_photo
        return photo.supabase_url if photo else None

    def generate_slug(self):
        """Génère un slug unique basé sur le nom et l'ID"""
        if not self.slug:
            base_slug = slugify(self.escort_name) if self.escort_name else f"escort-{uuid.uuid4().hex[:8]}"
            slug = base_slug
            counter = 1
            
            # S'assurer que le slug est unique
            while UnicornEscortProfile.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            
            self.slug = slug
    
    def get_absolute_url(self):
        """Retourne l'URL du profil"""
        from django.urls import reverse
        return reverse('main:unicorn_escort_detail', kwargs={'slug': self.slug})
    
    def save(self, *args, **kwargs):
        """Sauvegarde avec synchronisation automatique"""
        # Générer le slug si nécessaire
        if not self.slug:
            self.generate_slug()
        
        # Vérifier si le profil est complet
        self.is_complete = self.check_completeness()
        
        # Sauvegarder
        super().save(*args, **kwargs)
    
    def check_completeness(self):
        """Vérifie si le profil est complet - UNICORN SYSTEM"""
        # Vérifications de base
        if not self.escort_name or not self.age or not self.gender:
            return False
        
        # Vérifier la location (city via UnicornLocation)
        if not hasattr(self, 'location') or not self.location or not self.location.city:
            return False
        
        # Vérifier le téléphone (via UnicornContactInfo)
        if not hasattr(self, 'contact_info') or not self.contact_info or not self.contact_info.phone:
            return False
        
        # Vérifier about_me
        if not self.about_me:
            return False
        
        # Vérifier les photos (au moins 3 via UnicornMedia)
        if not hasattr(self, 'media_files'):
            return False
        
        photo_count = self.media_files.filter(media_type='photo', is_active=True).count()
        if photo_count < 3:
            return False
        
        return True
    
    
    def get_city_object(self):
        """Récupère l'objet City pour la synchronisation depuis UnicornLocation"""
        try:
            if hasattr(self, 'location') and self.location:
                return self.location.city
            return None
        except:
            return None
    
    @property
    def phone(self):
        """Récupère le numéro de téléphone depuis contact_info"""
        try:
            return self.contact_info.phone
        except:
            return None
    
    @property
    def completion_percentage(self):
        """Calcule le pourcentage de complétion - UNICORN SYSTEM"""
        if self.is_complete:
            return 100
        
        total_checks = 6
        filled = 0
        
        # 1. Informations de base
        if self.escort_name and self.age and self.gender:
            filled += 1
        
        # 2. Location (city via UnicornLocation)
        if hasattr(self, 'location') and self.location and self.location.city:
            filled += 1
        
        # 3. Contact (phone via UnicornContactInfo)
        if hasattr(self, 'contact_info') and self.contact_info and self.contact_info.phone:
            filled += 1
        
        # 4. About me
        if self.about_me:
            filled += 1
        
        # 5. Photos (au moins 3)
        if hasattr(self, 'media_files'):
            photo_count = self.media_files.filter(media_type='photo', is_active=True).count()
            if photo_count >= 3:
                filled += 1
        
        # 6. Services ou Pricing
        if (hasattr(self, 'services') and self.services) or (hasattr(self, 'pricing') and self.pricing):
            filled += 1
        
        return int((filled / total_checks) * 100)
    
    def get_missing_fields(self):
        """Retourne les champs manquants - UNICORN SYSTEM"""
        missing = []
        
        if not self.escort_name or not self.age or not self.gender:
            missing.append('basic_info')
        
        if not hasattr(self, 'location') or not self.location or not self.location.city:
            missing.append('location')
        
        if not hasattr(self, 'contact_info') or not self.contact_info or not self.contact_info.phone:
            missing.append('contact')
        
        if not self.about_me:
            missing.append('about_me')
        
        if hasattr(self, 'media_files'):
            photo_count = self.media_files.filter(media_type='photo', is_active=True).count()
            if photo_count < 3:
                missing.append('photos')
        else:
            missing.append('photos')
        
        if not ((hasattr(self, 'services') and self.services) or (hasattr(self, 'pricing') and self.pricing)):
            missing.append('services_or_pricing')
        
        return missing
    
    def activate_profile(self):
        """Active le profil (le rend visible)"""
        if self.is_complete:
            self.is_active = True
            self.save(update_fields=['is_active'])
    
    def soft_delete(self, user=None):
        """
        🗑️ Soft delete - Marque le profil comme supprimé sans le supprimer réellement
        Les données restent 30 jours avant suppression définitive
        """
        self.deleted_at = timezone.now()
        self.deleted_by = user
        self.is_active = False
        self.save(update_fields=['deleted_at', 'deleted_by', 'is_active'])
    
    def restore_from_deletion(self):
        """
        ♻️ Restaure un profil soft-deleted
        """
        self.deleted_at = None
        self.deleted_by = None
        self.save(update_fields=['deleted_at', 'deleted_by'])
    
    def is_deleted(self):
        """
        Vérifie si le profil est soft-deleted
        """
        return self.deleted_at is not None
    
    def check_ban_expiration(self):
        """
        🔓 Vérifie si le ban a expiré et déban automatiquement si nécessaire
        Retourne True si le profil a été débanné
        """
        if self.is_banned and self.ban_expires_at:
            if timezone.now() > self.ban_expires_at:
                self.is_banned = False
                self.ban_reason = ""
                self.ban_expires_at = None
                self.save(update_fields=['is_banned', 'ban_reason', 'ban_expires_at'])
                return True
        return False
    
    # ========================================
    # 🛡️ MÉTHODES DE MODÉRATION
    # ========================================
    
    def is_visible_on_site(self):
        """
        Un profil est visible seulement si ACTIVE et is_active=True
        """
        return self.moderation_status == 'ACTIVE' and self.is_active
    
    def approve(self, approved_by, notes=''):
        """
        ✅ Approuve le profil et le rend visible
        ENVOIE UN EMAIL DE CONFIRMATION (seul email envoyé!)
        """
        from django.utils import timezone
        
        self._admin_action = True  # Flag pour skip le signal
        
        # Ajouter à l'historique
        history_entry = {
            'action': 'APPROVED',
            'by': approved_by.username,
            'by_id': approved_by.id,
            'at': timezone.now().isoformat(),
            'notes': notes,
            'was_first_approval': self.is_first_approval
        }
        if not isinstance(self.moderation_history, list):
            self.moderation_history = []
        self.moderation_history.append(history_entry)
        
        self.moderation_status = 'ACTIVE'
        self.last_approved_by = approved_by
        self.last_approved_at = timezone.now()
        self.is_first_approval = False
        self.rejection_reason = ''
        self.is_active = True  # Active automatiquement
        if notes:
            self.admin_notes = notes
        
        self.save(update_fields=[
            'moderation_status', 'last_approved_by', 'last_approved_at',
            'is_first_approval', 'rejection_reason', 'is_active', 'admin_notes',
            'moderation_history', 'updated_at'
        ])
        
        # ✅ Email de confirmation (SEULEMENT ICI)
        self._send_approval_email()
    
    def reject(self, reason, rejected_by, notes=''):
        """
        ❌ Rejette le profil avec une raison
        ENVOIE UN EMAIL avec la raison du rejet
        """
        from django.utils import timezone
        
        self._admin_action = True
        
        # Ajouter à l'historique
        history_entry = {
            'action': 'REJECTED',
            'by': rejected_by.username,
            'by_id': rejected_by.id,
            'at': timezone.now().isoformat(),
            'reason': reason,
            'notes': notes
        }
        if not isinstance(self.moderation_history, list):
            self.moderation_history = []
        self.moderation_history.append(history_entry)
        
        self.moderation_status = 'REJECTED'
        self.rejection_reason = reason
        self.is_active = False
        if notes:
            self.admin_notes = notes
        
        self.save(update_fields=[
            'moderation_status', 'rejection_reason', 'is_active', 'admin_notes',
            'moderation_history', 'updated_at'
        ])
        
        # Email de rejet avec raison
        self._send_rejection_email(reason)
    
    def request_moderation(self):
        """
        ⏳ Met le profil en pending moderation
        PAS D'EMAIL ENVOYÉ (pour éviter le spam!)
        """
        if self.moderation_status == 'ACTIVE':
            self.moderation_status = 'PENDING_MODERATION'
            self.last_modified_by_escort_at = timezone.now()
            self.is_active = False  # Masquer le profil
            self.save(update_fields=[
                'moderation_status', 'last_modified_by_escort_at', 
                'is_active', 'updated_at'
            ])
    
    def _send_approval_email(self):
        """
        📧 Envoie email de confirmation d'approbation
        """
        from django.core.mail import send_mail
        from django.conf import settings
        
        try:
            profile_url = f"{settings.PROTOCOL}://{settings.SITE_DOMAIN}{self.get_absolute_url()}"
            
            send_mail(
                subject='✅ Your FuckNRoses profile is now LIVE!',
                message=f'''Hi {self.escort_name},

Great news! Your profile has been approved and is now LIVE on FuckNRoses.com! 🎉

Your profile is visible to thousands of potential clients.

View your profile: {profile_url}

Best regards,
The FuckNRoses Team''',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[self.user.email],
                fail_silently=True
            )
            print(f"✅ Approval email sent to {self.user.email}")
        except Exception as e:
            print(f"❌ Error sending approval email: {e}")
    
    def _send_rejection_email(self, reason):
        """
        📧 Sends rejection email (English)
        """
        from django.core.mail import send_mail
        from django.conf import settings
        
        try:
            send_mail(
                subject='❌ Your FuckNRoses listing has been rejected',
                message=f'''Hi {self.escort_name},

Your listing on FuckNRoses.com has been rejected by our moderation team.

Reason: {reason}

What to do now?
1. Log in to your account
2. Edit your profile (photos, description, information)
3. Save the changes
→ Your profile will be automatically re-submitted for review

Need help? Contact us: support@fucknroses.com

Best regards,
The FuckNRoses Team''',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[self.user.email],
                fail_silently=True
            )
            print(f"✅ Rejection email sent to {self.user.email}")
        except Exception as e:
            print(f"❌ Error sending rejection email: {e}")
    
    def get_dashboard_data(self):
        """Retourne les données pour le dashboard"""
        # Récupérer la ville depuis location si disponible
        city_obj = self.get_city_object()
        if city_obj:
            try:
                city_name = city_obj.get_name()
            except:
                city_name = str(city_obj) if hasattr(city_obj, '__str__') else None
        else:
            city_name = None
        
        return {
            'name': self.escort_name,
            'age': self.age,
            'gender': self.get_gender_display(),
            'city': city_name,
            'completion': self.completion_percentage,
            'is_complete': self.is_complete,
            'is_active': self.is_active,
            'missing_fields': self.get_missing_fields(),
        }
