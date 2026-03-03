"""
🌍 MIDDLEWARE DE TRADUCTION INTELLIGENT
Gestion avancée des langues pour startup 10M$
"""

from django.utils import translation
from django.utils.deprecation import MiddlewareMixin
from django.conf import settings
import re

class IntelligentTranslationMiddleware(MiddlewareMixin):
    """
    Middleware intelligent pour la gestion des langues avec:
    - Détection automatique depuis URL
    - Persistance en session
    - Fallback intelligent
    - Support A/B testing
    """
    
    def process_request(self, request):
        """
        Traiter la requête pour détecter et définir la langue
        """
        # 1. Détection depuis l'URL (priorité maximale)
        language = self._detect_language_from_url(request)
        
        # 2. Détection depuis les paramètres GET
        if not language and 'lang' in request.GET:
            language = request.GET['lang']
        
        # 3. Détection depuis la session
        if not language and hasattr(request, 'session'):
            language = request.session.get('django_language')
        
        # 4. Détection depuis les cookies
        if not language:
            language = request.COOKIES.get('django_language')
        
        # 5. Détection depuis Accept-Language header
        if not language:
            language = self._detect_language_from_header(request)
        
        # 6. Fallback vers la langue par défaut
        if not language:
            language = settings.LANGUAGE_CODE
        
        # Normaliser le code de langue
        normalized_language = self._normalize_language_code(language)
        
        # Vérifier que la langue est supportée
        supported_languages = [lang[0] for lang in settings.LANGUAGES]
        if normalized_language not in supported_languages:
            normalized_language = settings.LANGUAGE_CODE.split('-')[0]
        
        # Activer la langue dans Django
        translation.activate(normalized_language)
        request.LANGUAGE_CODE = normalized_language
        
        # Sauvegarder en session pour persistance
        if hasattr(request, 'session'):
            request.session['django_language'] = normalized_language
        
        return None
    
    def _detect_language_from_url(self, request):
        """
        Détecter la langue depuis l'URL
        Ex: /fr/escorts/ -> 'fr'
        """
        path = request.path_info
        
        # Pattern pour détecter /langue/ au début de l'URL
        pattern = r'^/([a-z]{2})(?:/|$)'
        match = re.match(pattern, path)
        
        if match:
            return match.group(1)
        
        return None
    
    def _detect_language_from_header(self, request):
        """
        Détecter la langue depuis l'header Accept-Language
        """
        accept_language = request.META.get('HTTP_ACCEPT_LANGUAGE', '')
        
        if accept_language:
            # Parser l'header Accept-Language
            languages = []
            for lang in accept_language.split(','):
                lang = lang.strip().split(';')[0].split('-')[0].lower()
                languages.append(lang)
            
            # Vérifier les langues supportées
            supported_languages = [lang[0] for lang in settings.LANGUAGES]
            for lang in languages:
                if lang in supported_languages:
                    return lang
        
        return None
    
    def _normalize_language_code(self, language_code):
        """
        Normaliser le code de langue
        en-us -> en, fr-FR -> fr, etc.
        """
        if not language_code:
            return settings.LANGUAGE_CODE.split('-')[0]
        
        # Extraire le code principal
        main_code = language_code.split('-')[0].split('_')[0].lower()
        
        # Vérifier que c'est supporté
        supported_languages = [lang[0] for lang in settings.LANGUAGES]
        if main_code in supported_languages:
            return main_code
        
        return settings.LANGUAGE_CODE.split('-')[0]
    
    def process_response(self, request, response):
        """
        Traiter la réponse pour ajouter des headers de langue
        """
        if hasattr(request, 'LANGUAGE_CODE'):
            response['Content-Language'] = request.LANGUAGE_CODE
        
        return response
