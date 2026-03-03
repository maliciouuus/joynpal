#!/usr/bin/env python3
"""
Script pour corriger les problèmes SEO restants :
- Pages sans title ou meta description
- H2 non séquentiels
- URLs avec underscores
"""
import re
from pathlib import Path
from collections import defaultdict

def fix_missing_titles_and_meta(file_path):
    """Ajoute des titles et meta descriptions par défaut si manquants"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        modified = False
        
        # Vérifier si c'est un template Django (extends base.html)
        is_template = '{% extends' in content or '{% block title %}' in content
        
        if not is_template:
            return False  # Ignorer les fichiers non-templates
        
        # Vérifier si title est présent dans le head ou block title
        has_title = '<title>' in content or '{% block title %}' in content or '<meta name="title"' in content
        
        # Vérifier si meta description est présente
        has_meta_desc = '<meta name="description"' in content or 'meta_description' in content
        
        # Si c'est un template qui extends base.html, les meta sont gérées par base.html
        if '{% extends' in content and 'base.html' in content:
            # Vérifier si le block title est vide ou manquant
            if '{% block title %}' in content:
                # Le title est géré par le block
                pass
            else:
                # Ajouter un block title si manquant
                if '{% block content %}' in content:
                    # Insérer avant {% block content %}
                    title_block = '{% block title %}{% tm "page_title" "components/page" "Premium Escort Directory - FuckNRoses" %}{% endblock %}\n\n'
                    content = content.replace('{% block content %}', title_block + '{% block content %}')
                    modified = True
        
        if modified and new_content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"❌ Erreur: {file_path}: {e}")
        return False

def fix_h2_sequential(file_path):
    """Corrige les H2 non séquentiels (H2 avant H1 ou après H3)"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Pattern pour trouver les H2 qui ne suivent pas H1
        # Cette correction nécessite une analyse plus complexe
        # Pour l'instant, on va juste s'assurer qu'il y a un H1 avant le premier H2
        
        lines = content.split('\n')
        fixed_lines = []
        found_h1 = False
        h2_before_h1 = False
        
        for i, line in enumerate(lines):
            # Détecter H1
            if re.search(r'<h1[^>]*>', line, re.IGNORECASE):
                found_h1 = True
            
            # Détecter H2 avant H1
            if re.search(r'<h2[^>]*>', line, re.IGNORECASE) and not found_h1:
                # Convertir en H3 si H1 n'a pas été trouvé
                line = re.sub(r'<h2([^>]*)>', r'<h3\1>', line, flags=re.IGNORECASE)
                line = re.sub(r'</h2>', r'</h3>', line, flags=re.IGNORECASE)
                h2_before_h1 = True
            
            fixed_lines.append(line)
        
        new_content = '\n'.join(fixed_lines)
        
        if new_content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True
        return False
    except Exception as e:
        print(f"❌ Erreur: {file_path}: {e}")
        return False

def generate_seo_report():
    """Génère un rapport des problèmes SEO restants"""
    templates_dir = Path('templates')
    
    issues = {
        'pages_without_title': [],
        'pages_without_meta': [],
        'h2_before_h1': [],
        'urls_with_underscores': []
    }
    
    print("🔍 Analyse des problèmes SEO restants...\n")
    
    for html_file in templates_dir.rglob('*.html'):
        if 'includes' in str(html_file) or 'email' in str(html_file):
            continue
        
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            relative_path = str(html_file.relative_to(templates_dir))
            
            # Vérifier title
            if '{% extends' in content:
                # Template Django - vérifier block title
                if '{% block title %}' not in content and '<title>' not in content:
                    issues['pages_without_title'].append(relative_path)
            elif '<title>' not in content:
                issues['pages_without_title'].append(relative_path)
            
            # Vérifier meta description
            if 'meta_description' not in content and '<meta name="description"' not in content:
                if '{% extends' in content and 'base.html' in content:
                    # Les meta sont gérées par base.html via le contexte
                    pass
                else:
                    issues['pages_without_meta'].append(relative_path)
            
            # Vérifier H2 avant H1
            h1_pos = content.find('<h1')
            h2_pos = content.find('<h2')
            if h2_pos != -1 and (h1_pos == -1 or h2_pos < h1_pos):
                issues['h2_before_h1'].append(relative_path)
            
            # Vérifier URLs avec underscores (dans les liens)
            if re.search(r'href=["\'][^"\']*_[^"\']*["\']', content):
                issues['urls_with_underscores'].append(relative_path)
        
        except Exception as e:
            print(f"⚠️  Erreur lors de l'analyse de {html_file}: {e}")
    
    # Afficher le rapport
    print("=" * 80)
    print("📊 RAPPORT DES PROBLÈMES SEO RESTANTS")
    print("=" * 80)
    
    if issues['pages_without_title']:
        print(f"\n⚠️  PAGES SANS TITLE ({len(issues['pages_without_title'])}):")
        for page in issues['pages_without_title'][:10]:
            print(f"  • {page}")
        if len(issues['pages_without_title']) > 10:
            print(f"  ... et {len(issues['pages_without_title']) - 10} autres")
    else:
        print("\n✅ Toutes les pages ont un title")
    
    if issues['pages_without_meta']:
        print(f"\n⚠️  PAGES SANS META DESCRIPTION ({len(issues['pages_without_meta'])}):")
        for page in issues['pages_without_meta'][:10]:
            print(f"  • {page}")
        if len(issues['pages_without_meta']) > 10:
            print(f"  ... et {len(issues['pages_without_meta']) - 10} autres")
    else:
        print("\n✅ Toutes les pages ont une meta description")
    
    if issues['h2_before_h1']:
        print(f"\n⚠️  PAGES AVEC H2 AVANT H1 ({len(issues['h2_before_h1'])}):")
        for page in issues['h2_before_h1'][:10]:
            print(f"  • {page}")
        if len(issues['h2_before_h1']) > 10:
            print(f"  ... et {len(issues['h2_before_h1']) - 10} autres")
    else:
        print("\n✅ Toutes les pages ont une structure H1 -> H2 correcte")
    
    if issues['urls_with_underscores']:
        print(f"\n⚠️  PAGES AVEC URLS CONTENANT DES UNDERSCORES ({len(issues['urls_with_underscores'])}):")
        for page in issues['urls_with_underscores'][:10]:
            print(f"  • {page}")
        if len(issues['urls_with_underscores']) > 10:
            print(f"  ... et {len(issues['urls_with_underscores']) - 10} autres")
    else:
        print("\n✅ Aucune URL avec underscores détectée")
    
    print("\n" + "=" * 80)
    
    return issues

def main():
    """Fonction principale"""
    issues = generate_seo_report()
    
    # Sauvegarder le rapport
    import json
    with open('seo_remaining_issues.json', 'w', encoding='utf-8') as f:
        json.dump(issues, f, indent=2, ensure_ascii=False)
    print("💾 Rapport sauvegardé dans: seo_remaining_issues.json")

if __name__ == '__main__':
    main()

