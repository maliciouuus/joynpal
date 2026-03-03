"""
Configuration du wizard de création/édition de profil d'escort.
"""
from django.utils.translation import gettext_lazy as _

from ..forms.escort.simple_basic_info import SimpleBasicInfoForm
from ..forms.escort.appearance import EscortAppearanceForm
from ..forms.escort.services import EscortServicesForm
from ..forms.escort.pricing import EscortPricingForm
from ..forms.escort.location import EscortLocationForm
from ..forms.escort.contact import EscortContactForm
from ..forms.escort.media import PhotoUploadForm, VideoUploadForm
from ..forms.escort.creator import EscortCreatorForm
from ..forms.escort.verification import EscortVerificationForm

# Configuration des formulaires du wizard
WIZARD_FORMS = {
    'basic_info': SimpleBasicInfoForm,
    'appearance': EscortAppearanceForm,
    'services': EscortServicesForm,
    'pricing': EscortPricingForm,
    'location': EscortLocationForm,
    'contact': EscortContactForm,
    'media_photos': PhotoUploadForm,
    'media_videos': VideoUploadForm,
    'creator': EscortCreatorForm,
    'verification': EscortVerificationForm,
}

# Configuration des templates du wizard
WIZARD_TEMPLATES = {
    'basic_info': 'escort_wizard/smart_basic_info.html',
    'appearance': 'escort_wizard/appearance.html',
    'services': 'escort_wizard/services.html',
    'pricing': 'escort_wizard/pricing.html',
    'location': 'escort_wizard/location.html',
    'contact': 'escort_wizard/contact.html',
    'media_photos': 'escort_wizard/media_photos.html',
    'media_videos': 'escort_wizard/media_videos.html',
    'creator': 'escort_wizard/creator.html',
    'verification': 'escort_wizard/verification.html',
}

# Configuration des sections du wizard
WIZARD_SECTIONS = {
    'basic_info': {
        'name': _("Informations de base"),
        'description': _("Vos informations personnelles et votre présentation"),
        'icon': 'user',
        'required': True,
        'order': 1,
        'weight': 2.0,
    },
    'appearance': {
        'name': _("Apparence"),
        'description': _("Vos caractéristiques physiques"),
        'icon': 'venus-mars',
        'required': True,
        'order': 2,
        'weight': 1.5,
    },
    'services': {
        'name': _("Services"),
        'description': _("Les services que vous proposez"),
        'icon': 'handshake',
        'required': True,
        'order': 3,
        'weight': 2.0,
    },
    'pricing': {
        'name': _("Tarifs"),
        'description': _("Vos tarifs et conditions"),
        'icon': 'dollar-sign',
        'required': True,
        'order': 4,
        'weight': 1.5,
    },
    'location': {
        'name': _("Localisation"),
        'description': _("Où vous recevez et vous déplacez"),
        'icon': 'map-marker-alt',
        'required': True,
        'order': 5,
        'weight': 1.0,
    },
    'contact': {
        'name': _("Contact"),
        'description': _("Comment vous contacter"),
        'icon': 'phone',
        'required': True,
        'order': 6,
        'weight': 1.0,
    },
    'media_photos': {
        'name': _("Photos"),
        'description': _("Vos photos"),
        'icon': 'camera',
        'required': True,
        'order': 7,
        'weight': 2.0,
    },
    'media_videos': {
        'name': _("Vidéos"),
        'description': _("Vos vidéos"),
        'icon': 'video',
        'required': False,
        'order': 8,
        'weight': 1.0,
    },
    'creator': {
        'name': _("Créateur"),
        'description': _("Options avancées de personnalisation"),
        'icon': 'paint-brush',
        'required': False,
        'order': 9,
        'weight': 0.5,
    },
    'verification': {
        'name': _("Vérification"),
        'description': _("Vérification de votre identité"),
        'icon': 'check-circle',
        'required': True,
        'order': 10,
        'weight': 2.0,
    },
}