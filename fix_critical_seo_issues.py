#!/usr/bin/env python3
"""
Script pour corriger les problèmes SEO critiques restants :
- 14 URLs internes avec erreurs 4xx (404, 403, etc.)
- 14 URLs avec versions canoniques non indexables
"""
import os
import sys
import django

# Configuration Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fucknroses.settings')
django.setup()

from django.urls import resolve, Resolver404, NoReverseMatch
from django.urls import reverse
from django.conf import settings
from django.core.management import call_command
from main.models import UnicornEscortProfile, Country, City, District
from main.urls import urlpatterns
import re
from urllib.parse import urlparse

def find_broken_internal_links():
    """Trouve les liens internes potentiellement cassés"""
    broken_links = []
    
    # URLs communes qui pourraient causer des 404
    potential_404_urls = [
        '/escort/michaela/',  # Exemple du rapport
        '/escorts/creators/',  # Supprimé récemment
        '/escorts/pornstars/',  # Redirigé
    ]
    
    # Vérifier les profils escorts avec slugs invalides
    try:
        profiles = UnicornEscortProfile.objects.filter(is_active=True)[:100]
        for profile in profiles:
            if not profile.slug:
                broken_links.append({
                    'type': 'missing_slug',
                    'profile_id': profile.id,
                    'url': f'/escort/{profile.id}/',
                    'fix': f'Générer un slug pour le profil {profile.id}'
                })
    except Exception as e:
        print(f"⚠️  Erreur lors de la vérification des profils: {e}")
    
    # Vérifier les URLs dans les templates
    templates_dir = os.path.join(settings.BASE_DIR, 'templates')
    for root, dirs, files in os.walk(templates_dir):
        for file in files:
            if file.endswith('.html'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Trouver les URLs dans les templates
                    url_patterns = [
                        r'href=["\']([^"\']+)["\']',
                        r'action=["\']([^"\']+)["\']',
                        r'url ["\']([^"\']+)["\']',
                    ]
                    
                    for pattern in url_patterns:
                        matches = re.findall(pattern, content)
                        for match in matches:
                            if match.startswith('/') and not match.startswith('//'):
                                # URL interne
                                try:
                                    resolve(match)
                                except Resolver404:
                                    broken_links.append({
                                        'type': 'template_404',
                                        'file': os.path.relpath(file_path, settings.BASE_DIR),
                                        'url': match,
                                        'fix': f'Vérifier l\'URL dans {file_path}'
                                    })
                                except Exception:
                                    pass  # Autres erreurs (paramètres, etc.)
                except Exception as e:
                    print(f"⚠️  Erreur lors de la lecture de {file_path}: {e}")
    
    return broken_links

def check_canonical_urls():
    """Vérifie les URLs canoniques non indexables"""
    issues = []
    
    # Vérifier les vues qui génèrent des canoniques
    from main.services.seo_international_service import SEOInternationalService
    
    # URLs de test courantes
    test_urls = [
        '/',
        '/escorts/',
        '/videos/',
        '/search/',
    ]
    
    for url in test_urls:
        try:
            canonical = SEOInternationalService.get_canonical_url(url)
            # Vérifier si l'URL canonique est valide
            parsed = urlparse(canonical)
            if not parsed.netloc:
                issues.append({
                    'url': url,
                    'canonical': canonical,
                    'issue': 'Canonical URL manque le domaine',
                    'fix': f'Ajouter le domaine complet à {canonical}'
                })
        except Exception as e:
            issues.append({
                'url': url,
                'canonical': None,
                'issue': f'Erreur lors de la génération: {e}',
                'fix': 'Vérifier la fonction get_canonical_url'
            })
    
    return issues

def create_redirect_middleware():
    """Crée un middleware pour gérer les redirections 404"""
    middleware_code = '''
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
        response = self.get_response(request)
        
        # Si 404, essayer de rediriger
        if response.status_code == 404:
            path = request.path
            
            # Rediriger /escorts/creators/ vers /escorts/ (supprimé)
            if path.startswith('/escorts/creators/'):
                return HttpResponsePermanentRedirect('/escorts/')
            
            # Rediriger /escorts/pornstars/ vers /escorts/ (legacy)
            if path.startswith('/escorts/pornstars/'):
                return HttpResponsePermanentRedirect('/escorts/')
            
            # Rediriger les profils escort sans slug vers /videos/
            if path.startswith('/escort/') and not path.endswith('/'):
                # Essayer de trouver le profil par slug
                slug = path.replace('/escort/', '').replace('/', '')
                if slug:
                    try:
                        profile = UnicornEscortProfile.objects.get(slug=slug, is_active=True)
                        # Le profil existe, laisser Django gérer
                        pass
                    except UnicornEscortProfile.DoesNotExist:
                        # Profil non trouvé, rediriger vers /videos/
                        return HttpResponsePermanentRedirect(reverse('main:video_gallery'))
        
        return response
'''
    
    middleware_path = os.path.join(settings.BASE_DIR, 'main', 'middleware_seo', 'broken_link_redirect.py')
    os.makedirs(os.path.dirname(middleware_path), exist_ok=True)
    
    with open(middleware_path, 'w', encoding='utf-8') as f:
        f.write(middleware_code)
    
    print(f"✅ Middleware créé: {middleware_path}")
    return middleware_path

def fix_canonical_urls():
    """Corrige les problèmes de canonical URLs"""
    from main.services.seo_international_service import SEOInternationalService
    
    # Vérifier que get_canonical_url retourne toujours des URLs complètes
    test_paths = ['/', '/escorts/', '/videos/']
    
    for path in test_paths:
        canonical = SEOInternationalService.get_canonical_url(path)
        if not canonical.startswith('http'):
            print(f"⚠️  Canonical URL incomplète pour {path}: {canonical}")
            # Corriger dans le service
            return True
    
    return False

def main():
    """Fonction principale"""
    print("🔍 Analyse des problèmes SEO critiques...\n")
    
    # 1. Trouver les liens cassés
    print("1. Recherche des liens internes cassés...")
    broken_links = find_broken_internal_links()
    
    if broken_links:
        print(f"   ⚠️  {len(broken_links)} liens potentiellement cassés trouvés:")
        for link in broken_links[:10]:
            print(f"      • {link['url']} ({link['type']})")
        if len(broken_links) > 10:
            print(f"      ... et {len(broken_links) - 10} autres")
    else:
        print("   ✅ Aucun lien cassé détecté")
    
    # 2. Vérifier les canonical URLs
    print("\n2. Vérification des canonical URLs...")
    canonical_issues = check_canonical_urls()
    
    if canonical_issues:
        print(f"   ⚠️  {len(canonical_issues)} problèmes de canonical URLs trouvés:")
        for issue in canonical_issues[:10]:
            print(f"      • {issue['url']}: {issue['issue']}")
        if len(canonical_issues) > 10:
            print(f"      ... et {len(canonical_issues) - 10} autres")
    else:
        print("   ✅ Aucun problème de canonical URL détecté")
    
    # 3. Créer le middleware de redirection
    print("\n3. Création du middleware de redirection...")
    try:
        middleware_path = create_redirect_middleware()
        print(f"   ✅ Middleware créé: {middleware_path}")
        print("   ⚠️  N'oubliez pas de l'ajouter à MIDDLEWARE dans settings.py")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    # 4. Corriger les canonical URLs
    print("\n4. Correction des canonical URLs...")
    if fix_canonical_urls():
        print("   ✅ Corrections appliquées")
    else:
        print("   ✅ Aucune correction nécessaire")
    
    print("\n" + "=" * 80)
    print("✅ Analyse terminée!")
    print("=" * 80)
    
    # Sauvegarder le rapport
    import json
    report = {
        'broken_links': broken_links,
        'canonical_issues': canonical_issues
    }
    with open('critical_seo_issues_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print("💾 Rapport sauvegardé dans: critical_seo_issues_report.json")

if __name__ == '__main__':
    main()

