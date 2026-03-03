"""
🎯 Affiliate Middleware - Capture automatique des codes de référence
Capture ?ref=XXX sur n'importe quelle page et le stocke en session + cookie
"""
from django.utils.deprecation import MiddlewareMixin
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class AffiliateTrackingMiddleware(MiddlewareMixin):
    """
    Middleware pour capturer automatiquement les codes d'affiliation
    Fonctionne sur TOUTES les pages du site
    """
    
    def process_request(self, request):
        """
        Capture le code ref depuis l'URL et le stocke en session
        """
        # Récupérer le code ref depuis l'URL
        ref_code = request.GET.get('ref')
        
        if ref_code:
            # Nettoyer le code (enlever espaces, caractères spéciaux)
            ref_code = ref_code.strip()
            
            # Valider le code (alphanumerique + underscore/tiret uniquement)
            # Enlever les underscores et tirets pour validation
            clean_code = ref_code.replace('_', '').replace('-', '')
            if ref_code and clean_code.isalnum() and len(clean_code) > 0:
                # Stocker en session Django
                request.session['affiliate_code'] = ref_code
                request.session['affiliate_referral_code'] = ref_code  # Compatibility
                
                logger.info(f"🎯 Affiliate code captured: {ref_code} from {request.path}")
                
                # Le cookie sera défini dans process_response
                request._affiliate_ref_code = ref_code
            else:
                logger.warning(f"⚠️ Invalid affiliate code format: {ref_code}")
        
        # Si pas de ref dans l'URL, vérifier le cookie
        elif not request.session.get('affiliate_code'):
            cookie_ref = request.COOKIES.get('affiliate_ref')
            if cookie_ref:
                # Restaurer en session depuis le cookie
                request.session['affiliate_code'] = cookie_ref
                request.session['affiliate_referral_code'] = cookie_ref
                logger.debug(f"🔄 Affiliate code restored from cookie: {cookie_ref}")
        
        return None
    
    def process_response(self, request, response):
        """
        Définit le cookie d'affiliation si un code a été capturé
        """
        # Vérifier si un nouveau code ref a été capturé
        if hasattr(request, '_affiliate_ref_code'):
            ref_code = request._affiliate_ref_code
            
            # Définir le cookie (90 jours)
            response.set_cookie(
                'affiliate_ref',
                ref_code,
                max_age=90 * 24 * 60 * 60,  # 90 jours en secondes
                httponly=False,  # Accessible en JavaScript si besoin
                samesite='Lax',
                secure=not settings.DEBUG,  # HTTPS uniquement en production
                domain=None  # Utilise le domaine actuel
            )
            
            logger.info(f"✅ Affiliate cookie set: {ref_code} (90 days)")
        
        return response


class AffiliateDebugMiddleware(MiddlewareMixin):
    """
    Middleware de debug pour afficher les infos d'affiliation (DEV ONLY)
    """
    
    def process_request(self, request):
        """
        Log les infos d'affiliation pour debug
        """
        if settings.DEBUG and request.GET.get('debug_affiliate'):
            ref_url = request.GET.get('ref')
            ref_session = request.session.get('affiliate_code')
            ref_cookie = request.COOKIES.get('affiliate_ref')
            
            logger.info("=" * 60)
            logger.info("🔍 AFFILIATE DEBUG INFO")
            logger.info(f"URL: {request.path}")
            logger.info(f"?ref= parameter: {ref_url or 'None'}")
            logger.info(f"Session affiliate_code: {ref_session or 'None'}")
            logger.info(f"Cookie affiliate_ref: {ref_cookie or 'None'}")
            logger.info("=" * 60)
        
        return None

