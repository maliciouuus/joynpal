"""fucknroses URL Configuration"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns
from django.views.generic import TemplateView
from main.sitemaps import sitemaps
from main.views import seo_views

# URLs sans préfixe de langue (admin uniquement)
urlpatterns = [
    path('admin/', admin.site.urls),
    path('i18n/', include('django.conf.urls.i18n')),  # Pour le sélecteur de langue
    
    # 🤖 SEO - robots.txt
    path('robots.txt', TemplateView.as_view(
        template_name='robots.txt',
        content_type='text/plain'
    ), name='robots'),
    
    # 🗺️ SEO - Sitemaps (index + sections) - Domaine forcé à fucknroses.com
    path('sitemap.xml', seo_views.sitemap_index_view, name='sitemap-index'),
    path('sitemap-<str:section>.xml', seo_views.sitemap_section_view, name='sitemap-section'),
    
    # 🎯 SEO - Fichiers additionnels
    path('.well-known/security.txt', seo_views.security_txt, name='security_txt'),
    path('ads.txt', seo_views.ads_txt, name='ads_txt'),
    path('manifest.json', seo_views.manifest_json, name='manifest'),
    path('browserconfig.xml', seo_views.browserconfig_xml, name='browserconfig'),
    path('humans.txt', seo_views.humans_txt, name='humans'),
    
    # 🚀 PWA - Service Worker
    path('service-worker.js', TemplateView.as_view(
        template_name='service-worker.js',
        content_type='application/javascript'
    ), name='service-worker'),
]

# URLs avec préfixe de langue (ex: /fr/, /en/, /ru/, etc.)
urlpatterns += i18n_patterns(
    # Auth
    path('accounts/', include('allauth.urls')),
    
    # Main app
    path('', include('main.urls', namespace='main')),
    
    # Payments app
    path('', include(('payments.urls', 'payments'), namespace='payments')),
    
    # Si aucun préfixe de langue n'est spécifié, utiliser l'anglais
    prefix_default_language=False
)

# Servir les fichiers media en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)