#!/usr/bin/env python3
"""
Script pour identifier et corriger les problèmes SEO restants :
- Content-Security-Policy manquant
- Referrer-Policy manquant
- Titles trop longs (> 60 caractères ou > 561 pixels)
- Meta descriptions trop longues (> 155 caractères)
- Titles trop courts (< 30 caractères)
- H2 non séquentiels
"""
import re
from pathlib import Path
from collections import defaultdict

def find_long_titles():
    """Trouve les titles trop longs"""
    long_titles = []
    templates_dir = Path('templates')
    
    for html_file in templates_dir.rglob('*.html'):
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Chercher les titles dans les templates Django
            title_patterns = [
                r'<title>(.*?)</title>',
                r'{%\s+block\s+title\s+%}(.*?){%\s+endblock\s+%}',
                r'meta_title\s*[:=]\s*["\']([^"\']+)["\']',
            ]
            
            for pattern in title_patterns:
                matches = re.finditer(pattern, content, re.DOTALL | re.IGNORECASE)
                for match in matches:
                    title = match.group(1)
                    # Enlever les balises Django et HTML
                    clean_title = re.sub(r'\{%.*?%\}', '', title)
                    clean_title = re.sub(r'<[^>]+>', '', clean_title)
                    clean_title = re.sub(r'{{.*?}}', '', clean_title)
                    clean_title = ' '.join(clean_title.split())
                    
                    if len(clean_title) > 60:
                        long_titles.append({
                            'file': str(html_file.relative_to(templates_dir)),
                            'title': clean_title[:100],
                            'length': len(clean_title),
                            'line': content[:match.start()].count('\n') + 1
                        })
        except Exception as e:
            pass
    
    return long_titles

def find_short_titles():
    """Trouve les titles trop courts"""
    short_titles = []
    templates_dir = Path('templates')
    
    for html_file in templates_dir.rglob('*.html'):
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Chercher les titles
            title_patterns = [
                r'<title>(.*?)</title>',
                r'{%\s+block\s+title\s+%}(.*?){%\s+endblock\s+%}',
            ]
            
            for pattern in title_patterns:
                matches = re.finditer(pattern, content, re.DOTALL | re.IGNORECASE)
                for match in matches:
                    title = match.group(1)
                    clean_title = re.sub(r'\{%.*?%\}', '', title)
                    clean_title = re.sub(r'<[^>]+>', '', clean_title)
                    clean_title = re.sub(r'{{.*?}}', '', clean_title)
                    clean_title = ' '.join(clean_title.split())
                    
                    if clean_title and len(clean_title) < 30:
                        short_titles.append({
                            'file': str(html_file.relative_to(templates_dir)),
                            'title': clean_title,
                            'length': len(clean_title),
                            'line': content[:match.start()].count('\n') + 1
                        })
        except Exception as e:
            pass
    
    return short_titles

def find_long_meta_descriptions():
    """Trouve les meta descriptions trop longues"""
    long_meta = []
    templates_dir = Path('templates')
    
    for html_file in templates_dir.rglob('*.html'):
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Chercher les meta descriptions
            meta_pattern = r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']+)["\']'
            matches = re.finditer(meta_pattern, content, re.IGNORECASE)
            
            for match in matches:
                meta_desc = match.group(1)
                if len(meta_desc) > 155:
                    long_meta.append({
                        'file': str(html_file.relative_to(templates_dir)),
                        'description': meta_desc[:200],
                        'length': len(meta_desc),
                        'line': content[:match.start()].count('\n') + 1
                    })
        except Exception as e:
            pass
    
    return long_meta

def check_csp_headers():
    """Vérifie si Content-Security-Policy est configuré"""
    # Chercher dans les middlewares et settings
    issues = []
    
    # Vérifier dans settings.py
    settings_file = Path('fucknroses/settings.py')
    if settings_file.exists():
        with open(settings_file, 'r', encoding='utf-8') as f:
            content = f.read()
            if 'Content-Security-Policy' not in content and 'CSP' not in content:
                issues.append({
                    'type': 'CSP_missing',
                    'file': 'fucknroses/settings.py',
                    'fix': 'Ajouter Content-Security-Policy dans les middlewares ou settings'
                })
    
    # Vérifier dans les middlewares
    middleware_dir = Path('main/middleware_seo')
    if middleware_dir.exists():
        for middleware_file in middleware_dir.rglob('*.py'):
            with open(middleware_file, 'r', encoding='utf-8') as f:
                content = f.read()
                if 'Content-Security-Policy' in content:
                    return []  # CSP trouvé
    
    return issues

def check_referrer_policy():
    """Vérifie si Referrer-Policy est configuré"""
    issues = []
    
    # Vérifier dans settings.py
    settings_file = Path('fucknroses/settings.py')
    if settings_file.exists():
        with open(settings_file, 'r', encoding='utf-8') as f:
            content = f.read()
            if 'Referrer-Policy' not in content and 'REFERRER_POLICY' not in content:
                issues.append({
                    'type': 'Referrer-Policy_missing',
                    'file': 'fucknroses/settings.py',
                    'fix': 'Ajouter Referrer-Policy dans les middlewares ou settings'
                })
    
    return issues

def main():
    """Fonction principale"""
    print("🔍 Analyse des problèmes SEO restants...\n")
    
    # 1. Titles trop longs
    print("1️⃣  Recherche des titles trop longs (> 60 caractères)...")
    long_titles = find_long_titles()
    print(f"   • Trouvés: {len(long_titles)}")
    for title in long_titles[:5]:
        print(f"     - {title['file']}: {title['length']} caractères")
    
    # 2. Titles trop courts
    print("\n2️⃣  Recherche des titles trop courts (< 30 caractères)...")
    short_titles = find_short_titles()
    print(f"   • Trouvés: {len(short_titles)}")
    for title in short_titles[:5]:
        print(f"     - {title['file']}: {title['length']} caractères - '{title['title']}'")
    
    # 3. Meta descriptions trop longues
    print("\n3️⃣  Recherche des meta descriptions trop longues (> 155 caractères)...")
    long_meta = find_long_meta_descriptions()
    print(f"   • Trouvées: {len(long_meta)}")
    for meta in long_meta[:5]:
        print(f"     - {meta['file']}: {meta['length']} caractères")
    
    # 4. Content-Security-Policy
    print("\n4️⃣  Vérification de Content-Security-Policy...")
    csp_issues = check_csp_headers()
    if csp_issues:
        print(f"   ⚠️  Content-Security-Policy manquant")
        for issue in csp_issues:
            print(f"     - {issue['fix']}")
    else:
        print("   ✅ Content-Security-Policy configuré")
    
    # 5. Referrer-Policy
    print("\n5️⃣  Vérification de Referrer-Policy...")
    referrer_issues = check_referrer_policy()
    if referrer_issues:
        print(f"   ⚠️  Referrer-Policy manquant")
        for issue in referrer_issues:
            print(f"     - {issue['fix']}")
    else:
        print("   ✅ Referrer-Policy configuré")
    
    # Rapport final
    print("\n" + "=" * 80)
    print("📊 RAPPORT FINAL")
    print("=" * 80)
    print(f"⚠️  Titles trop longs: {len(long_titles)}")
    print(f"⚠️  Titles trop courts: {len(short_titles)}")
    print(f"⚠️  Meta descriptions trop longues: {len(long_meta)}")
    print(f"⚠️  Content-Security-Policy: {'❌ Manquant' if csp_issues else '✅ Configuré'}")
    print(f"⚠️  Referrer-Policy: {'❌ Manquant' if referrer_issues else '✅ Configuré'}")
    
    # Sauvegarder le rapport
    import json
    report = {
        'long_titles': long_titles[:20],
        'short_titles': short_titles[:20],
        'long_meta_descriptions': long_meta[:20],
        'csp_issues': csp_issues,
        'referrer_issues': referrer_issues
    }
    
    with open('remaining_seo_issues_final.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print("\n💾 Rapport sauvegardé dans: remaining_seo_issues_final.json")

if __name__ == '__main__':
    main()

