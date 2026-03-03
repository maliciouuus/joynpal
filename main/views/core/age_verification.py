from datetime import datetime, timedelta
from functools import wraps

from django.http import JsonResponse, HttpResponseRedirect
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST


SEARCH_ENGINE_SIGNATURES = (
    'googlebot',
    'google-inspectiontool',
    'google-structured-data-testing-tool',
    'google page speed insights',
    'google search console',
    'google site verification',
    'mediapartners-google',
    'adsbot-google',
    'apis-google',
    'bingbot',
    'duckduckbot',
    'baiduspider',
    'yandexbot',
    'facebookexternalhit',
)


def is_search_engine_bot(request):
    """Détecte si la requête provient d'un bot/outil d'inspection connu."""
    user_agent = (request.META.get('HTTP_USER_AGENT') or '').lower()
    if not user_agent:
        return False
    return any(signature in user_agent for signature in SEARCH_ENGINE_SIGNATURES)

def age_verification_required(view_func):
    """Décorateur pour vérifier l'âge avant d'accéder à une vue"""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        # Laisser passer les bots (Google Search Console, crawlers SEO, etc.)
        if is_search_engine_bot(request):
            request.session['age_verified'] = True
            request.session['age_verified_at'] = timezone.now().isoformat()
            return view_func(request, *args, **kwargs)
        
        # Vérifier si l'âge a été vérifié (cookie persistant)
        age_verified_cookie = request.COOKIES.get('age_verified')
        if not age_verified_cookie:
            # Rediriger vers la page de vérification d'âge
            return HttpResponseRedirect(reverse('main:age_verification'))
        
        # Si l'âge a été vérifié, continuer vers la vue
        return view_func(request, *args, **kwargs)
    return _wrapped_view

@require_POST
@ensure_csrf_cookie
def age_verification(request):
    """Vue pour gérer la vérification d'âge avec cookie persistant"""
    # Créer une réponse JSON
    response = JsonResponse({
        'success': True,
        'message': 'Age verification successful',
        'reload': False  # Pas besoin de reload, le cookie sera géré côté client
    })
    
    # Créer un cookie persistant qui expire dans 1 an (365 jours)
    expiration_date = datetime.now() + timedelta(days=365)
    response.set_cookie(
        'age_verified',
        'true',
        expires=expiration_date,
        httponly=False,  # Permettre l'accès JavaScript
        samesite='Lax',
        secure=False  # Mettre à True en production avec HTTPS
    )
    
    # Stocker aussi dans la session pour compatibilité
    request.session['age_verified'] = True
    request.session['age_verified_at'] = timezone.now().isoformat()
    
    return response