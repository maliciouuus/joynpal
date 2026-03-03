"""
Unicorn Services Model
Services offerts par l'escort
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from main.models.mixins import TranslatedChoicesMixin

class UnicornServices(TranslatedChoicesMixin, models.Model):
    """
    🎯 Services Unicorn - World Class Escort Directory
    Services offerts par l'escort - Le plus complet et professionnel au monde
    """
    
    # Relation avec le profil principal
    profile = models.OneToOneField(
        'UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='services'
    )
    
    # 🎯 ORIENTATION & TARGET CLIENTS
    orientation = models.CharField(
        max_length=20,
        choices=[
            ('', 'Select Orientation'),
            ('heterosexual', 'Heterosexual'),
            ('bisexual', 'Bisexual'),
            ('gay', 'Gay'),
        ],
        blank=True,
        help_text="Your sexual orientation"
    )
    
    # 👥 SERVICES OFFERED FOR
    service_for_men = models.BooleanField(default=True, help_text="Services for men")
    service_for_women = models.BooleanField(default=False, help_text="Services for women")
    service_for_couples = models.BooleanField(default=False, help_text="Services for couples")
    service_for_trans = models.BooleanField(default=False, help_text="Services for trans/TV")
    service_for_gays = models.BooleanField(default=False, help_text="Services for gays")
    service_for_groups = models.BooleanField(default=False, help_text="Services for groups (2+)")
    
    # 💋 ORAL SERVICES
    service_oral_with_condom = models.BooleanField(default=False, help_text="Oral with condom")
    service_oral_without_condom = models.BooleanField(default=False, help_text="Oral without condom (OWO)")
    service_deep_throat = models.BooleanField(default=False, help_text="Deep throat")
    service_cum_in_mouth = models.BooleanField(default=False, help_text="Cum in mouth (CIM)")
    service_cum_on_face = models.BooleanField(default=False, help_text="Cum on face (COF)")
    service_cum_on_body = models.BooleanField(default=False, help_text="Cum on body (COB)")
    service_swallow = models.BooleanField(default=False, help_text="Swallow")
    service_french_kissing = models.BooleanField(default=False, help_text="French kissing (DFK)")
    service_69_position = models.BooleanField(default=False, help_text="69 position")
    
    # 🍑 ANAL SERVICES
    service_anal_with_condom = models.BooleanField(default=False, help_text="Anal with condom")
    service_anal_without_condom = models.BooleanField(default=False, help_text="Anal without condom")
    service_anal_rimming = models.BooleanField(default=False, help_text="Anal rimming")
    service_finger_ass = models.BooleanField(default=False, help_text="Finger in ass")
    service_toys_ass = models.BooleanField(default=False, help_text="Toys in ass")
    
    # 🎭 ROLE PLAY & EXPERIENCES
    service_girlfriend_experience = models.BooleanField(default=False, help_text="Girlfriend Experience (GFE)")
    service_pornstar_experience = models.BooleanField(default=False, help_text="Pornstar Experience (PSE)")
    service_roleplay = models.BooleanField(default=False, help_text="Role play services")
    
    # 🔞 SPECIALTY SERVICES
    service_domination = models.BooleanField(default=False, help_text="Domination (Dom)")
    service_submission = models.BooleanField(default=False, help_text="Submission (Sub)")
    service_bondage = models.BooleanField(default=False, help_text="Bondage")
    service_spanking = models.BooleanField(default=False, help_text="Spanking")
    service_rough_sex = models.BooleanField(default=False, help_text="Rough sex")
    service_gentle_lovemaking = models.BooleanField(default=False, help_text="Gentle lovemaking")
    
    # 👥 GROUP SERVICES
    service_couples = models.BooleanField(default=False, help_text="Couples (MF)")
    service_threesome_ffm = models.BooleanField(default=False, help_text="Threesome (FFM)")
    service_threesome_mfm = models.BooleanField(default=False, help_text="Threesome (MFM)")
    service_group_sex = models.BooleanField(default=False, help_text="Group sex (4+)")
    
    # 🎨 FETISH & SPECIAL INTERESTS
    service_foot_fetish = models.BooleanField(default=False, help_text="Foot fetish")
    service_lingerie_fetish = models.BooleanField(default=False, help_text="Lingerie fetish")
    service_high_heels = models.BooleanField(default=False, help_text="High heels")
    service_stockings = models.BooleanField(default=False, help_text="Stockings")
    service_leather = models.BooleanField(default=False, help_text="Leather")
    service_latex = models.BooleanField(default=False, help_text="Latex")
    service_uniform_fetish = models.BooleanField(default=False, help_text="Uniform fetish")
    
    # 💦 WATER SPORTS
    service_golden_shower_give = models.BooleanField(default=False, help_text="Golden shower (give)")
    service_golden_shower_receive = models.BooleanField(default=False, help_text="Golden shower (receive)")
    service_squirting = models.BooleanField(default=False, help_text="Squirting")
    
    # 🎪 SHOW & PERFORMANCE
    service_striptease = models.BooleanField(default=False, help_text="Striptease")
    service_lapdance = models.BooleanField(default=False, help_text="Lap dance")
    service_erotic_massage = models.BooleanField(default=False, help_text="Erotic massage")
    service_sensual_massage = models.BooleanField(default=False, help_text="Sensual massage")
    service_dancing = models.BooleanField(default=False, help_text="Dancing")
    service_singing = models.BooleanField(default=False, help_text="Singing")
    
    # 🔧 TOYS & ACCESSORIES
    service_sex_toys = models.BooleanField(default=False, help_text="Sex toys")
    
    class Meta:
        verbose_name = "🎯 Unicorn Services"
        verbose_name_plural = "🎯 Unicorn Services"
    
    def __str__(self):
        return f"🎯 Services for {self.profile.escort_name}"
    
    def get_active_services(self):
        """Retourne la liste des services activés organisés par catégorie"""
        services = {
            'oral': [],
            'anal': [],
            'roleplay': [],
            'specialty': [],
            'group': [],
            'fetish': [],
            'watersports': [],
            'performance': [],
            'toys': []
        }
        
        # Mapping des services par catégorie
        service_categories = {
            'service_oral_with_condom': 'oral',
            'service_oral_without_condom': 'oral',
            'service_deep_throat': 'oral',
            'service_cum_in_mouth': 'oral',
            'service_cum_on_face': 'oral',
            'service_cum_on_body': 'oral',
            'service_swallow': 'oral',
            'service_french_kissing': 'oral',
            'service_69_position': 'oral',
            
            'service_anal_with_condom': 'anal',
            'service_anal_without_condom': 'anal',
            'service_anal_rimming': 'anal',
            'service_finger_ass': 'anal',
            'service_toys_ass': 'anal',
            
            'service_girlfriend_experience': 'roleplay',
            'service_pornstar_experience': 'roleplay',
            'service_roleplay': 'roleplay',
            
            'service_domination': 'specialty',
            'service_submission': 'specialty',
            'service_bondage': 'specialty',
            'service_spanking': 'specialty',
            'service_rough_sex': 'specialty',
            'service_gentle_lovemaking': 'specialty',
            
            'service_couples': 'group',
            'service_threesome_ffm': 'group',
            'service_threesome_mfm': 'group',
            'service_group_sex': 'group',
            
            'service_foot_fetish': 'fetish',
            'service_lingerie_fetish': 'fetish',
            'service_high_heels': 'fetish',
            'service_stockings': 'fetish',
            'service_leather': 'fetish',
            'service_latex': 'fetish',
            'service_uniform_fetish': 'fetish',
            
            'service_golden_shower_give': 'watersports',
            'service_golden_shower_receive': 'watersports',
            'service_squirting': 'watersports',
            
            'service_striptease': 'performance',
            'service_lapdance': 'performance',
            'service_erotic_massage': 'performance',
            'service_sensual_massage': 'performance',
            'service_dancing': 'performance',
            'service_singing': 'performance',
            
            'service_sex_toys': 'toys'
        }
        
        for field in self._meta.fields:
            if field.name.startswith('service_') and getattr(self, field.name):
                category = service_categories.get(field.name, 'other')
                service_name = field.name.replace('service_', '').replace('_', ' ').title()
                if category in services:
                    services[category].append(service_name)
        
        return services
    
    def get_services_count(self):
        """Retourne le nombre total de services activés"""
        total = 0
        active_services = self.get_active_services()
        for category_services in active_services.values():
            total += len(category_services)
        return total
    
    def get_services_summary(self):
        """Retourne un résumé des services par catégorie"""
        active_services = self.get_active_services()
        summary = {}
        for category, services in active_services.items():
            if services:
                summary[category] = len(services)
        return summary
