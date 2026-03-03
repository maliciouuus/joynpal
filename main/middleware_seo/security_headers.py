"""
Middleware pour ajouter les headers de sécurité SEO
- Content-Security-Policy
- Referrer-Policy
"""
from django.utils.deprecation import MiddlewareMixin


class SecurityHeadersMiddleware(MiddlewareMixin):
    """Ajoute les headers de sécurité pour SEO et protection"""
    
    def process_response(self, request, response):
        # Content-Security-Policy - Politique stricte mais flexible pour le site
        # Permet les ressources nécessaires tout en bloquant les XSS
        csp_policy = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://js.hcaptcha.com https://cdnjs.cloudflare.com https://fonts.googleapis.com; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com; "
            "img-src 'self' data: https: blob:; "
            "font-src 'self' https://fonts.gstatic.com https://cdnjs.cloudflare.com data:; "
            "connect-src 'self' https://api.supabase.co https://*.supabase.co https://hcaptcha.com; "
            "frame-src 'self' https://js.hcaptcha.com; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            "frame-ancestors 'self'; "
            "upgrade-insecure-requests;"
        )
        response['Content-Security-Policy'] = csp_policy
        
        # Referrer-Policy - Strict pour éviter les fuites de données
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        return response

