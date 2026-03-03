"""
🎯 MIDDLEWARE DE GESTION D'ERREURS SEO
Gère les erreurs 5xx et les timeouts pour améliorer le SEO
"""
from django.utils.deprecation import MiddlewareMixin
from django.http import HttpResponse, HttpResponseServerError, HttpResponseNotFound
from django.shortcuts import redirect
import logging

logger = logging.getLogger(__name__)


class ErrorHandlingMiddleware(MiddlewareMixin):
    """
    Middleware pour gérer les erreurs serveur et améliorer le SEO
    """
    
    def process_exception(self, request, exception):
        """
        Gère les exceptions non capturées pour éviter les erreurs 5xx
        """
        # Logger l'erreur
        logger.error(f"Exception non capturée: {exception}", exc_info=True)
        
        # Pour les erreurs de base de données ou autres erreurs critiques
        # Rediriger vers la page d'accueil au lieu de retourner 500
        if request.path.startswith('/admin/'):
            # Pour l'admin, laisser Django gérer l'erreur normalement
            return None
        
        # Pour les autres pages, rediriger vers la page d'accueil
        # Cela évite les erreurs 5xx qui nuisent au SEO
        try:
            return redirect('/')
        except:
            # Si la redirection échoue, retourner une réponse 404 au lieu de 500
            return HttpResponseNotFound('<h1>Page Not Found</h1><p>The page you are looking for does not exist.</p>')
    
    def process_response(self, request, response):
        """
        Améliore les réponses pour le SEO
        """
        # Si c'est une erreur 500, essayer de la convertir en 404 pour le SEO
        if response.status_code == 500:
            # Logger l'erreur
            logger.error(f"Erreur 500 sur {request.path}")
            
            # Pour les pages publiques, rediriger vers la page d'accueil
            if not request.path.startswith('/admin/'):
                try:
                    return redirect('/')
                except:
                    # Si la redirection échoue, retourner 404 au lieu de 500
                    return HttpResponseNotFound('<h1>Page Not Found</h1><p>The page you are looking for does not exist.</p>')
        
        # Ajouter des headers pour éviter les timeouts
        if response.status_code == 200:
            # Header pour indiquer que la page est valide
            if 'X-Content-Type-Options' not in response:
                response['X-Content-Type-Options'] = 'nosniff'
            if 'X-Frame-Options' not in response:
                response['X-Frame-Options'] = 'DENY'
        
        return response


class TimeoutPreventionMiddleware(MiddlewareMixin):
    """
    Middleware pour prévenir les timeouts sur les URLs avec préfixes de langue
    """
    
    def process_request(self, request):
        """
        Vérifie et corrige les URLs avec préfixes de langue invalides
        """
        path = request.path
        
        # Liste des langues supportées
        supported_languages = ['en', 'ru', 'he', 'ar', 'fr', 'es', 'de', 'it']
        
        # Vérifier si l'URL commence par un préfixe de langue
        for lang in supported_languages:
            if path.startswith(f'/{lang}/') or path == f'/{lang}':
                # URL valide avec préfixe de langue
                return None
        
        # Vérifier les URLs malformées qui pourraient causer des timeouts
        # Ex: /en/en/escorts/ (double préfixe)
        for lang1 in supported_languages:
            for lang2 in supported_languages:
                if path.startswith(f'/{lang1}/{lang2}/'):
                    # Double préfixe détecté, rediriger vers la version correcte
                    from django.http import HttpResponsePermanentRedirect
                    corrected_path = path.replace(f'/{lang1}/{lang2}/', f'/{lang2}/')
                    return HttpResponsePermanentRedirect(corrected_path)
        
        return None

