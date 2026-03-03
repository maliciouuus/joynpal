"""
🎯 SEO MIDDLEWARE - Google Optimization
"""
from django.utils.deprecation import MiddlewareMixin
import re


class SEOMiddleware(MiddlewareMixin):
    """
    Middleware pour optimisations SEO automatiques
    """
    
    def process_response(self, request, response):
        """
        Ajoute des headers SEO critiques
        """
        # Ajouter X-Robots-Tag pour pages spécifiques
        if request.path.startswith('/admin/') or \
           request.path.startswith('/dashboard/') or \
           request.path.startswith('/private-area/'):
            response['X-Robots-Tag'] = 'noindex, nofollow'
        
        # Ajouter header pour les pages publiques
        if response.status_code == 200 and not request.path.startswith('/admin/'):
            # Link header pour preconnect (améliore performance)
            response['Link'] = '<https://fonts.googleapis.com>; rel=preconnect, <https://fonts.gstatic.com>; rel=preconnect'
        
        # Ajouter Content-Language header
        if hasattr(request, 'LANGUAGE_CODE'):
            response['Content-Language'] = request.LANGUAGE_CODE
        
        return response


class TrailingSlashMiddleware(MiddlewareMixin):
    """
    Force trailing slash pour cohérence SEO
    Évite duplicate content /page vs /page/
    """
    
    def process_request(self, request):
        """
        Redirige vers URL avec trailing slash si nécessaire
        """
        from django.http import HttpResponsePermanentRedirect
        from django.conf import settings
        
        # Skip pour certains paths
        skip_paths = ['/robots.txt', '/sitemap.xml', '/manifest.json', '/ads.txt', '/humans.txt', '/browserconfig.xml', '/.well-known/security.txt']
        if request.path in skip_paths:
            return None
        
        # Skip pour fichiers statiques/media
        if request.path.startswith(settings.STATIC_URL) or request.path.startswith(settings.MEDIA_URL):
            return None
        
        # Skip si déjà avec trailing slash
        if request.path.endswith('/'):
            return None
        
        # Skip pour fichiers avec extension
        if '.' in request.path.split('/')[-1]:
            return None
        
        # Redirection 301 vers URL avec trailing slash
        new_path = request.path + '/'
        if request.META.get('QUERY_STRING'):
            new_path += '?' + request.META['QUERY_STRING']
        
        return HttpResponsePermanentRedirect(new_path)


class CanonicalURLMiddleware(MiddlewareMixin):
    """
    Assure que les URLs canoniques sont cohérentes
    """
    
    def process_response(self, request, response):
        """
        Ajoute Link header avec URL canonique
        """
        if response.status_code == 200 and hasattr(request, 'path'):
            # Construire URL canonique
            scheme = 'https' if request.is_secure() else 'http'
            host = request.get_host()
            canonical = f"{scheme}://{host}{request.path}"
            
            # Ajouter comme Link header (utile pour crawlers)
            if 'Link' in response:
                response['Link'] += f', <{canonical}>; rel="canonical"'
            else:
                response['Link'] = f'<{canonical}>; rel="canonical"'
        
        return response
