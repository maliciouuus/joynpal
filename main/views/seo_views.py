"""
🎯 SEO VIEWS - Google Optimization
"""
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_GET
from django.views.decorators.cache import cache_page
from django.contrib.sitemaps.views import sitemap as django_sitemap
from django.contrib.sitemaps.views import index as django_sitemap_index
from django.conf import settings
from main.sitemaps import sitemaps
import json
import re


@require_GET
@cache_page(60 * 60 * 24)  # Cache 24h
def security_txt(request):
    """
    /.well-known/security.txt
    Standard de sécurité pour signaler les vulnérabilités
    """
    content = """Contact: mailto:security@fucknroses.com
Expires: 2026-12-31T23:59:59.000Z
Preferred-Languages: en, ru, fr
Canonical: https://fucknroses.com/.well-known/security.txt
Policy: https://fucknroses.com/security-policy/
Acknowledgments: https://fucknroses.com/security-acknowledgments/
"""
    return HttpResponse(content, content_type='text/plain')


@require_GET
@cache_page(60 * 60)  # Cache 1h
def ads_txt(request):
    """
    /ads.txt
    Pour monétisation programmatique (si tu veux ajouter de la pub plus tard)
    """
    content = """# FuckNRoses - Ads.txt
# Updated: 2025-11-07
# Contact: ads@fucknroses.com

# Placeholder - À remplir si tu ajoutes Google AdSense ou autres
"""
    return HttpResponse(content, content_type='text/plain')


@require_GET
def manifest_json(request):
    """
    /manifest.json
    Progressive Web App manifest optimisé pour iOS et Android
    """
    from django.conf import settings
    
    # Utiliser le domaine du site
    site_url = getattr(settings, 'SITE_URL', 'https://fucknroses.com')
    if site_url.startswith('http://127.0.0.1') or site_url.startswith('http://localhost'):
        # En développement, utiliser l'URL de la requête
        protocol = 'https' if request.is_secure() else 'http'
        base_url = f"{protocol}://{request.get_host()}"
    else:
        base_url = site_url.rstrip('/')
    
    manifest = {
        "name": "FuckNRoses - Premium Escort Directory",
        "short_name": "FuckNRoses",
        "description": "Discover verified premium escorts worldwide. 5000+ profiles, real reviews.",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "display_override": ["standalone", "fullscreen"],
        "background_color": "#0a080b",
        "theme_color": "#FE94D3",
        "orientation": "any",
        "dir": "ltr",
        "lang": "en",
        "icons": [
            {
                "src": f"{base_url}/static/images/apple-touch-icon.png",
                "sizes": "180x180",
                "type": "image/png",
                "purpose": "any"
            },
            {
                "src": f"{base_url}/static/images/favicon-32x32.png",
                "sizes": "32x32",
                "type": "image/png",
                "purpose": "any"
            },
            {
                "src": f"{base_url}/static/images/apple-touch-icon.png",
                "sizes": "192x192",
                "type": "image/png",
                "purpose": "any maskable"
            },
            {
                "src": f"{base_url}/static/images/apple-touch-icon.png",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "any maskable"
            }
        ],
        "categories": ["lifestyle", "entertainment", "social"],
        "prefer_related_applications": False,
        "shortcuts": [
            {
                "name": "Dashboard",
                "short_name": "Dashboard",
                "description": "Accéder à votre tableau de bord",
                "url": "/private-area/",
                "icons": [{"src": f"{base_url}/static/images/apple-touch-icon.png", "sizes": "192x192"}]
            },
            {
                "name": "Browse Escorts",
                "short_name": "Browse",
                "description": "Browse all verified escorts",
                "url": "/escorts/",
                "icons": [{"src": f"{base_url}/static/images/apple-touch-icon.png", "sizes": "192x192"}]
            }
        ]
    }
    return JsonResponse(manifest, json_dumps_params={'indent': 2})


@require_GET
@cache_page(60 * 60 * 24 * 7)  # Cache 7 jours
def browserconfig_xml(request):
    """
    /browserconfig.xml
    Pour Microsoft Edge/IE
    """
    content = """<?xml version="1.0" encoding="utf-8"?>
<browserconfig>
    <msapplication>
        <tile>
            <square150x150logo src="/static/images/ms-tile-150x150.png"/>
            <square310x310logo src="/static/images/ms-tile-310x310.png"/>
            <wide310x150logo src="/static/images/ms-tile-310x150.png"/>
            <TileColor>#ff1493</TileColor>
        </tile>
    </msapplication>
</browserconfig>
"""
    return HttpResponse(content, content_type='application/xml')


@require_GET
@cache_page(60 * 60)  # Cache 1h
def humans_txt(request):
    """
    /humans.txt
    Crédits équipe (cool pour SEO et transparence)
    """
    content = """/* TEAM */
Developer: Sacha
Contact: dev@fucknroses.com
Location: Worldwide

/* SITE */
Last update: 2025-11-07
Standards: HTML5, CSS3, JavaScript ES6+
Components: Django 4.2, PostgreSQL, Redis
Software: Python 3.10, Gunicorn, Caddy

/* THANKS */
Framework: Django
Icons: Font Awesome
Fonts: Google Fonts
Hosting: VPS

Built with ❤️ and 🔥
"""
    return HttpResponse(content, content_type='text/plain')


def _force_sitemap_response(request, renderer, *args, **kwargs):
    """Force domain/protocol + nettoie les URLs dans le sitemap."""
    site_domain = 'fucknroses.com'
    forced_secure = True
    
    original_meta = {
        'HTTP_HOST': request.META.get('HTTP_HOST', ''),
        'wsgi.url_scheme': request.META.get('wsgi.url_scheme', 'http'),
        'SERVER_NAME': request.META.get('SERVER_NAME', ''),
        'SERVER_PORT': request.META.get('SERVER_PORT', ''),
    }
    
    request.META['HTTP_HOST'] = site_domain
    request.META['wsgi.url_scheme'] = 'https'
    request.META['SERVER_NAME'] = site_domain
    request.META['SERVER_PORT'] = '443'
    
    class SitemapRequestWrapper:
        """Wrapper pour forcer domaine/protocole sans toucher au request original."""
        def __init__(self, original_request, forced_host, forced_secure):
            self._original = original_request
            self._forced_host = forced_host
            self._forced_secure = forced_secure
        
        def __getattr__(self, item):
            return getattr(self._original, item)
        
        def get_host(self):
            return self._forced_host
        
        def is_secure(self):
            return self._forced_secure
        
        def build_absolute_uri(self, location=None):
            if location is None:
                location = self._original.get_full_path()
            if location.startswith('http'):
                return location
            protocol = 'https' if self._forced_secure else 'http'
            return f"{protocol}://{self._forced_host}{location}"
        
        @property
        def scheme(self):
            return 'https' if self._forced_secure else 'http'
        
        @property
        def META(self):
            return self._original.META
    
    wrapped_request = SitemapRequestWrapper(request, site_domain, forced_secure)
    
    try:
        response = renderer(wrapped_request, sitemaps, *args, **kwargs)
        if hasattr(response, 'render'):
            response.render()
        
        content = None
        if hasattr(response, 'content'):
            content = response.content
        elif hasattr(response, 'streaming_content'):
            content = b''.join(response.streaming_content)
        
        if content is None:
            return response
        
        if isinstance(content, str):
            content = content.encode('utf-8')
        
        original_content = content
        replacements = [
            (rb'https?://localhost(?::\d+)?', b'https://fucknroses.com'),
            (rb'localhost:\d+', b'fucknroses.com'),
            (rb'(<loc>https?://)localhost(/[^<]*</loc>)', rb'\1fucknroses.com\2'),
            (rb'(<loc>https?://)localhost(</loc>)', rb'\1fucknroses.com\2'),
        ]
        for pattern, repl in replacements:
            content = re.sub(pattern, repl, content)
        
        if content == original_content and b'localhost' in content:
            content = content.replace(b'https://localhost:8000', b'https://fucknroses.com')
            content = content.replace(b'http://localhost:8000', b'https://fucknroses.com')
            content = content.replace(b'localhost:8000', b'fucknroses.com')
            content = content.replace(b'localhost', b'fucknroses.com')
        
        new_response = HttpResponse(
            content,
            content_type=response.get('Content-Type', 'application/xml; charset=utf-8')
        )
        for header, value in response.items():
            new_response[header] = value
        return new_response
    finally:
        for key, value in original_meta.items():
            request.META[key] = value


@require_GET
def sitemap_index_view(request):
    """Expose un sitemap index qui liste chaque section."""
    return _force_sitemap_response(
        request,
        django_sitemap_index,
        sitemap_url_name='sitemap-section'
    )


@require_GET
def sitemap_section_view(request, section):
    """Expose un sitemap individuel pour chaque section."""
    return _force_sitemap_response(
        request,
        django_sitemap,
        section=section
    )

