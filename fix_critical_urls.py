#!/usr/bin/env python3
"""
Script pour identifier et corriger les problèmes critiques d'URLs :
- 14 URLs internes avec erreurs 4xx (404, 403, etc.)
- 14 URLs avec versions canoniques non indexables
"""
import os
import sys
import django
import re
from pathlib import Path

# Configuration Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fucknroses.settings')
django.setup()

from django.urls import resolve, Resolver404, NoReverseMatch
from django.urls import reverse
from django.conf import settings
from main.models import UnicornEscortProfile, Country, City, District
from main.services.seo_international_service import SEOInternationalService

def find_broken_urls_in_templates():
    """Trouve les URLs potentiellement cassées dans les templates"""
    broken_urls = []
    templates_dir = Path('templates')
    
    # Patterns d'URLs qui pourraient causer des 404
    problematic_patterns = [
        r'url\s+[\'"]main:creators_list[\'"]',  # URL supprimée
        r'url\s+[\'"]main:pornstars_list[\'"]',  # URL redirigée
        r'/escorts/creators/',  # URL supprimée
        r'/escorts/pornstars/',  # URL redirigée
        r'href=["\']/escorts/creators/',  # Lien direct
        r'href=["\']/escorts/pornstars/',  # Lien direct
    ]
    
    for html_file in templates_dir.rglob('*.html'):
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            relative_path = str(html_file.relative_to(templates_dir))
            
            for pattern in problematic_patterns:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    broken_urls.append({
                        'file': relative_path,
                        'line': content[:match.start()].count('\n') + 1,
                        'pattern': pattern,
                        'match': match.group(0)
                    })
        except Exception as e:
            print(f"⚠️  Erreur lecture {html_file}: {e}")
    
    return broken_urls

def check_canonical_urls():
    """Vérifie les URLs canoniques pour s'assurer qu'elles sont indexables"""
    issues = []
    
    # Vérifier les URLs canoniques générées par le service SEO
    test_paths = [
        '/',
        '/escorts/',
        '/videos/',
        '/trending/',
        '/search/',
    ]
    
    base_url = 'https://fucknroses.com'
    
    for path in test_paths:
        canonical = SEOInternationalService.get_canonical_url(path, base_url)
        
        # Vérifier que l'URL canonique est valide
        if not canonical.startswith('http'):
            issues.append({
                'path': path,
                'canonical': canonical,
                'issue': 'URL canonique invalide (ne commence pas par http)'
            })
        
        # Vérifier qu'il n'y a pas de paramètres GET dans l'URL canonique
        if '?' in canonical:
            issues.append({
                'path': path,
                'canonical': canonical,
                'issue': 'URL canonique contient des paramètres GET'
            })
    
    return issues

def fix_broken_urls_in_templates():
    """Corrige les URLs cassées dans les templates"""
    fixed_count = 0
    templates_dir = Path('templates')
    
    # Remplacements à effectuer
    replacements = [
        # Supprimer les références à creators_list
        (r'url\s+[\'"]main:creators_list[\'"]', 'url \'main:escorts_list\''),
        (r'href=["\']{%\s+url\s+[\'"]main:creators_list[\'"]\s+%}["\']', 'href="{% url \'main:escorts_list\' %}"'),
        (r'/escorts/creators/', '/escorts/'),
        (r'href=["\']/escorts/creators/', 'href="/escorts/'),
        
        # Rediriger pornstars vers escorts
        (r'url\s+[\'"]main:pornstars_list[\'"]', 'url \'main:escorts_list\''),
        (r'href=["\']{%\s+url\s+[\'"]main:pornstars_list[\'"]\s+%}["\']', 'href="{% url \'main:escorts_list\' %}"'),
        (r'/escorts/pornstars/', '/escorts/'),
        (r'href=["\']/escorts/pornstars/', 'href="/escorts/'),
    ]
    
    for html_file in templates_dir.rglob('*.html'):
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            
            for pattern, replacement in replacements:
                content = re.sub(pattern, replacement, content, flags=re.IGNORECASE)
            
            if content != original_content:
                with open(html_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                fixed_count += 1
                print(f"✅ Corrigé: {html_file.relative_to(templates_dir)}")
        except Exception as e:
            print(f"❌ Erreur: {html_file}: {e}")
    
    return fixed_count

def check_url_patterns():
    """Vérifie que toutes les URLs dans les templates correspondent à des patterns valides"""
    from django.urls import get_resolver
    from django.conf import settings
    
    resolver = get_resolver()
    valid_urls = set()
    
    # Extraire tous les patterns d'URL valides
    def extract_patterns(url_patterns, prefix=''):
        for pattern in url_patterns:
            if hasattr(pattern, 'url_patterns'):
                extract_patterns(pattern.url_patterns, prefix + str(pattern.pattern))
            else:
                valid_urls.add(prefix + str(pattern.pattern))
    
    extract_patterns(resolver.url_patterns)
    
    return valid_urls

def verify_escort_profiles():
    """Vérifie que tous les profils escort ont des slugs valides"""
    issues = []
    
    try:
        profiles = UnicornEscortProfile.objects.filter(is_active=True)
        for profile in profiles:
            if not profile.slug:
                issues.append({
                    'type': 'missing_slug',
                    'profile_id': profile.id,
                    'escort_name': profile.escort_name,
                    'fix': f'Générer un slug pour le profil {profile.id}'
                })
            elif not re.match(r'^[a-z0-9-]+$', profile.slug):
                issues.append({
                    'type': 'invalid_slug',
                    'profile_id': profile.id,
                    'slug': profile.slug,
                    'fix': f'Corriger le slug pour le profil {profile.id}'
                })
    except Exception as e:
        print(f"⚠️  Erreur lors de la vérification des profils: {e}")
    
    return issues

def main():
    """Fonction principale"""
    print("🔍 Analyse des URLs critiques...\n")
    
    # 1. Trouver les URLs cassées dans les templates
    print("1️⃣  Recherche des URLs cassées dans les templates...")
    broken_urls = find_broken_urls_in_templates()
    print(f"   • Trouvées: {len(broken_urls)} URLs problématiques")
    
    # 2. Corriger les URLs cassées
    print("\n2️⃣  Correction des URLs cassées...")
    fixed_count = fix_broken_urls_in_templates()
    print(f"   • Corrigées: {fixed_count} fichiers")
    
    # 3. Vérifier les URLs canoniques
    print("\n3️⃣  Vérification des URLs canoniques...")
    canonical_issues = check_canonical_urls()
    print(f"   • Problèmes trouvés: {len(canonical_issues)}")
    for issue in canonical_issues:
        print(f"     - {issue['path']}: {issue['issue']}")
    
    # 4. Vérifier les profils escort
    print("\n4️⃣  Vérification des profils escort...")
    profile_issues = verify_escort_profiles()
    print(f"   • Problèmes trouvés: {len(profile_issues)}")
    for issue in profile_issues[:5]:  # Afficher les 5 premiers
        print(f"     - {issue['type']}: {issue.get('fix', 'N/A')}")
    if len(profile_issues) > 5:
        print(f"     ... et {len(profile_issues) - 5} autres")
    
    # 5. Rapport final
    print("\n" + "=" * 80)
    print("📊 RAPPORT FINAL")
    print("=" * 80)
    print(f"✅ URLs cassées corrigées: {fixed_count}")
    print(f"⚠️  Problèmes canoniques: {len(canonical_issues)}")
    print(f"⚠️  Profils avec problèmes: {len(profile_issues)}")
    
    # Sauvegarder le rapport
    import json
    report = {
        'broken_urls_found': len(broken_urls),
        'broken_urls_fixed': fixed_count,
        'canonical_issues': canonical_issues,
        'profile_issues': profile_issues[:20]  # Limiter à 20 pour le rapport
    }
    
    with open('critical_urls_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print("\n💾 Rapport sauvegardé dans: critical_urls_report.json")

if __name__ == '__main__':
    main()

