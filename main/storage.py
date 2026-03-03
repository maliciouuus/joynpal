"""
Classes de stockage personnalisées.
"""
from django.core.files.storage import FileSystemStorage
from django.conf import settings
import os

class WizardFileStorage(FileSystemStorage):
    """
    Stockage temporaire pour les fichiers du wizard.
    """
    def __init__(self):
        location = os.path.join(settings.MEDIA_ROOT, 'wizard_temp')
        super().__init__(location=location)
        
        # Créer le répertoire s'il n'existe pas
        if not os.path.exists(location):
            os.makedirs(location)