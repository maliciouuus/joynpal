from django.conf import settings
from django.http import HttpResponsePermanentRedirect
from django.shortcuts import redirect
from django.utils import timezone

from main.views.core.age_verification import is_search_engine_bot


class AgeVerificationMiddleware:
    """Middleware pour vérifier l'âge avant d'accéder aux pages protégées"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        
        # URLs exemptées de la vérification d'âge
        self.exempt_patterns = [
            '/age-verification/',
            '/admin/',
            '/static/',
            '/media/',
            '/favicon.ico',
            '/robots.txt',
            '/sitemap.xml',
            '/accounts/',
            '/api/',
        ]
        
        # URLs protégées nécessitant une vérification d'âge
        self.protected_patterns = [
            '/',
            '/escorts/',
            '/agencies/',
            '/videos/',
            '/reviews/',
            '/contact/',
            '/faq/',
            '/terms-of-service/',
            '/privacy-policy/',
            '/dispute-abuse/',
            '/human-trafficking-report/',
        ]

    def __call__(self, request):
        # Bypass complet pour les bots des moteurs de recherche (Google Search Console, etc.)
        if is_search_engine_bot(request):
            request.session['age_verified'] = True
            request.session['age_verified_at'] = timezone.now().isoformat()
            request.is_search_engine_bot = True
            return self.get_response(request)
        
        # Vérifier si l'URL nécessite une vérification d'âge
        path = request.path
        
        # Vérifier si c'est une URL exemptée
        if any(path.startswith(pattern) for pattern in self.exempt_patterns):
            return self.get_response(request)
        
        # ✅ Vérifier le cookie en plus de la session
        age_verified_cookie = request.COOKIES.get('age_verified') == 'true'
        age_verified_session = request.session.get('age_verified', False)
        
        # Si le cookie existe mais pas la session, restaurer la session
        if age_verified_cookie and not age_verified_session:
            request.session['age_verified'] = True
            request.session.set_expiry(86400 * 30)  # 30 jours
        
        # Vérifier si c'est une URL protégée
        if any(path.startswith(pattern) for pattern in self.protected_patterns):
            # Vérifier si l'âge a été vérifié (cookie OU session)
            if not (age_verified_cookie or age_verified_session):
                # Ne plus rediriger, laisser le modal JavaScript gérer
                pass
        
        return self.get_response(request)


class ListEscortsRedirectMiddleware:
    """
    🔁 Redirige toutes les anciennes URLs /list-escorts/ vers /escorts/ (301)
    pour conserver la valeur SEO des backlinks existants.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.excluded_prefixes = (
            '/static/',
            '/media/',
            '/admin/',
            '/api/',
            '/favicon',
            '/robots.txt',
        )

    def __call__(self, request):
        path = request.path

        if 'list-escorts' in path and not path.startswith(self.excluded_prefixes):
            keyword_index = path.find('list-escorts')
            prefix = path[:keyword_index].rstrip('/')

            # Exemple:
            # /list-escorts/massage-girls/   -> /escorts/
            # /en/list-escorts/tel-aviv/     -> /en/escorts/
            if prefix:
                new_path = f"{prefix}/escorts/"
            else:
                new_path = "/escorts/"

            query_string = request.META.get('QUERY_STRING', '')
            if query_string:
                new_path = f"{new_path}?{query_string}"

            target_url = request.build_absolute_uri(new_path)
            return HttpResponsePermanentRedirect(target_url)

        return self.get_response(request)
