"""
Widgets personnalisés pour les formulaires.
"""
from django import forms
from django.utils.translation import gettext_lazy as _
import json

class MultipleFileInput(forms.ClearableFileInput):
    """
    Widget pour l'upload multiple de fichiers.
    """
    allow_multiple_selected = True
    template_name = 'widgets/multiple_file_input.html'

    def __init__(self, attrs=None):
        super().__init__(attrs)
        if attrs is not None:
            self.attrs.update(attrs)
        self.attrs['multiple'] = True

class MultipleImageInput(MultipleFileInput):
    """
    Widget pour l'upload multiple d'images.
    """
    template_name = 'widgets/multiple_image_input.html'

class MultipleVideoInput(MultipleFileInput):
    """
    Widget pour l'upload multiple de vidéos.
    """
    template_name = 'widgets/multiple_video_input.html'

class JSONInput(forms.Textarea):
    """
    Widget pour les champs JSON.
    """
    def format_value(self, value):
        """
        Formate la valeur pour l'affichage.
        """
        if value is None:
            return ''
        return json.dumps(value, indent=2)

    def value_from_datadict(self, data, files, name):
        """
        Convertit la valeur du formulaire en JSON.
        """
        value = super().value_from_datadict(data, files, name)
        if value in (None, ''):
            return None
        try:
            return json.loads(value)
        except (ValueError, TypeError):
            return None