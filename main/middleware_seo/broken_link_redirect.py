
"""
Middleware pour rediriger les URLs cassées vers des pages valides
"""
from django.http import HttpResponsePermanentRedirect, Http404
from django.urls import reverse
from main.models import UnicornEscortProfile
import logging

logger = logging.getLogger(__name__)

class BrokenLinkRedirectMiddleware:
    """Redirige les URLs cassées vers des pages valides"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        path = request.path
        
        # Rediriger /escorts/creators/ vers /escorts/ (supprimé)
        if path.startswith('/escorts/creators/'):
            return HttpResponsePermanentRedirect('/escorts/')
        
        # Rediriger /escorts/pornstars/ vers /escorts/ (legacy)
        if path.startswith('/escorts/pornstars/'):
            return HttpResponsePermanentRedirect('/escorts/')
        
        # Rediriger les anciennes URLs vers les nouvelles
        redirects = {
            '/password-reset/': '/private-area/password-reset/',
            '/login/': '/private-area/login/',
            '/signup/': '/private-area/signup/',
            '/girls/': '/escorts/girls/',
            '/contact/': '/private-area/support/',
        }
        
        if path in redirects:
            return HttpResponsePermanentRedirect(redirects[path])
        
        # 🎯 SEO: Corriger les URLs avec préfixes de langue invalides
        # Ex: /en/en/escorts/ -> /en/escorts/ ou /escorts/
        supported_languages = ['en', 'ru', 'he', 'ar', 'fr', 'es', 'de', 'it']
        
        # Détecter les doubles préfixes de langue
        for lang1 in supported_languages:
            for lang2 in supported_languages:
                if path.startswith(f'/{lang1}/{lang2}/'):
                    # Double préfixe détecté, corriger
                    corrected_path = path.replace(f'/{lang1}/{lang2}/', f'/{lang2}/')
                    return HttpResponsePermanentRedirect(corrected_path)
        
        # Détecter les préfixes de langue invalides (langues non supportées)
        path_parts = path.strip('/').split('/')
        if len(path_parts) > 0:
            first_part = path_parts[0]
            # Si le premier segment ressemble à un code de langue mais n'est pas supporté
            if len(first_part) == 2 and first_part not in supported_languages:
                # Vérifier si c'est un code de langue invalide
                # Rediriger vers la version sans préfixe (anglais par défaut)
                corrected_path = '/' + '/'.join(path_parts[1:]) if len(path_parts) > 1 else '/'
                if not corrected_path.endswith('/') and corrected_path != '/':
                    corrected_path += '/'
                return HttpResponsePermanentRedirect(corrected_path)
        
        # Traiter la requête normalement
        response = self.get_response(request)
        
        # Si 404, essayer de rediriger les profils escort invalides
        if response.status_code == 404:
            # Rediriger les profils escort invalides vers /videos/
            if path.startswith('/escort/'):
                slug = path.replace('/escort/', '').strip('/')
                if slug:
                    try:
                        profile = UnicornEscortProfile.objects.get(slug=slug, is_active=True)
                        # Le profil existe, laisser Django gérer normalement
                        pass
                    except (UnicornEscortProfile.DoesNotExist, UnicornEscortProfile.MultipleObjectsReturned):
                        # Profil non trouvé ou erreur, rediriger vers /videos/
                        try:
                            return HttpResponsePermanentRedirect(reverse('main:video_gallery'))
                        except Exception:
                            pass
            
            # Rediriger les URLs avec paramètres GET vers la version propre
            if '?' in path:
                clean_path = path.split('?')[0]
                # Ne rediriger que si le chemin propre est différent
                if clean_path != path:
                    try:
                        # Vérifier que le chemin propre existe
                        from django.urls import resolve
                        resolve(clean_path)
                        return HttpResponsePermanentRedirect(clean_path)
                    except:
                        pass
            
            # Rediriger les URLs avec trailing slash manquant (si nécessaire)
            if not path.endswith('/') and path != '/':
                # Vérifier si la version avec trailing slash existe
                try:
                    from django.urls import resolve
                    resolve(path + '/')
                    return HttpResponsePermanentRedirect(path + '/')
                except:
                    pass
        
        return response
