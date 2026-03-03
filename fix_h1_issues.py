#!/usr/bin/env python3
"""
Script pour corriger les problèmes H1 identifiés dans le rapport CSV :
- 43 pages avec plusieurs H1
- 43 pages avec H1 dupliqués
- 43 pages avec H2 non séquentiels
"""
import re
from pathlib import Path
from collections import defaultdict

def find_h1_issues(file_path):
    """Trouve les problèmes H1 dans un fichier"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        issues = {
            'multiple_h1': [],
            'duplicate_h1': [],
            'h2_before_h1': False,
            'h1_texts': []
        }
        
        # Trouver tous les H1
        h1_pattern = r'<h1[^>]*>(.*?)</h1>'
        h1_matches = re.findall(h1_pattern, content, re.DOTALL | re.IGNORECASE)
        
        # Nettoyer les textes H1 (enlever les balises, espaces)
        h1_texts = []
        for match in h1_matches:
            # Enlever les balises HTML
            text = re.sub(r'<[^>]+>', '', match)
            # Enlever les espaces multiples
            text = ' '.join(text.split())
            if text:
                h1_texts.append(text)
        
        issues['h1_texts'] = h1_texts
        
        # Vérifier si plusieurs H1
        if len(h1_texts) > 1:
            issues['multiple_h1'] = h1_texts
        
        # Vérifier les doublons
        seen = set()
        duplicates = []
        for text in h1_texts:
            if text in seen:
                duplicates.append(text)
            seen.add(text)
        
        if duplicates:
            issues['duplicate_h1'] = duplicates
        
        # Vérifier H2 avant H1
        h1_pos = content.find('<h1')
        h2_pos = content.find('<h2')
        if h2_pos != -1 and (h1_pos == -1 or h2_pos < h1_pos):
            issues['h2_before_h1'] = True
        
        return issues
    except Exception as e:
        print(f"❌ Erreur: {file_path}: {e}")
        return None

def fix_multiple_h1(file_path):
    """Corrige les pages avec plusieurs H1 en gardant le premier et convertissant les autres en H2"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Trouver tous les H1
        h1_pattern = r'(<h1[^>]*>.*?</h1>)'
        h1_matches = list(re.finditer(h1_pattern, content, re.DOTALL | re.IGNORECASE))
        
        if len(h1_matches) <= 1:
            return False  # Pas de problème
        
        # Garder le premier H1, convertir les autres en H2
        for i, match in enumerate(h1_matches[1:], 1):  # Skip le premier
            h1_tag = match.group(0)
            # Convertir en H2
            h2_tag = re.sub(r'<h1([^>]*)>', r'<h2\1>', h1_tag, flags=re.IGNORECASE)
            h2_tag = re.sub(r'</h1>', r'</h2>', h2_tag, flags=re.IGNORECASE)
            content = content.replace(h1_tag, h2_tag, 1)
        
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"❌ Erreur: {file_path}: {e}")
        return False

def fix_duplicate_h1(file_path):
    """Corrige les H1 dupliqués en les rendant uniques"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Trouver tous les H1 avec leur contenu
        h1_pattern = r'(<h1[^>]*>)(.*?)(</h1>)'
        
        def replace_duplicate(match):
            full_tag = match.group(0)
            open_tag = match.group(1)
            inner_content = match.group(2)
            close_tag = match.group(3)
            
            # Enlever les balises HTML du contenu pour comparer
            text_content = re.sub(r'<[^>]+>', '', inner_content)
            text_content = ' '.join(text_content.split())
            
            # Si c'est un template Django, on ne peut pas vraiment modifier le contenu dynamique
            # On va juste s'assurer qu'il n'y a qu'un seul H1
            return full_tag
        
        # Compter les H1
        h1_matches = list(re.finditer(h1_pattern, content, re.DOTALL | re.IGNORECASE))
        
        if len(h1_matches) <= 1:
            return False  # Pas de problème
        
        # Si plusieurs H1 identiques, garder le premier et convertir les autres
        seen_texts = set()
        for i, match in enumerate(h1_matches):
            inner_content = match.group(2)
            text_content = re.sub(r'<[^>]+>', '', inner_content)
            text_content = ' '.join(text_content.split())
            
            if text_content in seen_texts:
                # Convertir en H2
                h1_tag = match.group(0)
                h2_tag = re.sub(r'<h1([^>]*)>', r'<h2\1>', h1_tag, flags=re.IGNORECASE)
                h2_tag = re.sub(r'</h1>', r'</h2>', h2_tag, flags=re.IGNORECASE)
                content = content.replace(h1_tag, h2_tag, 1)
            else:
                seen_texts.add(text_content)
        
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"❌ Erreur: {file_path}: {e}")
        return False

def fix_h2_before_h1(file_path):
    """Corrige les H2 qui apparaissent avant H1"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Trouver la position du premier H1 et H2
        h1_pos = content.find('<h1')
        h2_pos = content.find('<h2')
        
        if h2_pos == -1 or h1_pos == -1:
            return False  # Pas de problème
        
        if h2_pos < h1_pos:
            # Convertir le H2 en H3 ou l'ajouter après le H1
            # Trouver le H2 complet
            h2_match = re.search(r'<h2[^>]*>.*?</h2>', content[:h1_pos], re.DOTALL | re.IGNORECASE)
            if h2_match:
                h2_tag = h2_match.group(0)
                # Convertir en H3
                h3_tag = re.sub(r'<h2([^>]*)>', r'<h3\1>', h2_tag, flags=re.IGNORECASE)
                h3_tag = re.sub(r'</h2>', r'</h3>', h3_tag, flags=re.IGNORECASE)
                content = content.replace(h2_tag, h3_tag, 1)
        
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"❌ Erreur: {file_path}: {e}")
        return False

def main():
    """Fonction principale"""
    templates_dir = Path('templates')
    
    issues_found = {
        'multiple_h1': [],
        'duplicate_h1': [],
        'h2_before_h1': []
    }
    
    fixed_count = {
        'multiple_h1': 0,
        'duplicate_h1': 0,
        'h2_before_h1': 0
    }
    
    print("🔍 Analyse des problèmes H1...\n")
    
    for html_file in templates_dir.rglob('*.html'):
        if 'includes' in str(html_file) or 'email' in str(html_file):
            continue
        
        relative_path = str(html_file.relative_to(templates_dir))
        issues = find_h1_issues(html_file)
        
        if not issues:
            continue
        
        # Détecter les problèmes
        if issues['multiple_h1']:
            issues_found['multiple_h1'].append({
                'file': relative_path,
                'count': len(issues['h1_texts']),
                'texts': issues['h1_texts']
            })
            if fix_multiple_h1(html_file):
                print(f"✅ Corrigé H1 multiples: {relative_path}")
                fixed_count['multiple_h1'] += 1
        
        if issues['duplicate_h1']:
            issues_found['duplicate_h1'].append({
                'file': relative_path,
                'duplicates': issues['duplicate_h1']
            })
            if fix_duplicate_h1(html_file):
                print(f"✅ Corrigé H1 dupliqués: {relative_path}")
                fixed_count['duplicate_h1'] += 1
        
        if issues['h2_before_h1']:
            issues_found['h2_before_h1'].append(relative_path)
            if fix_h2_before_h1(html_file):
                print(f"✅ Corrigé H2 avant H1: {relative_path}")
                fixed_count['h2_before_h1'] += 1
    
    # Afficher le rapport
    print("\n" + "=" * 80)
    print("📊 RAPPORT DES CORRECTIONS H1")
    print("=" * 80)
    
    print(f"\n✅ H1 MULTIPLES:")
    print(f"  • Détectés: {len(issues_found['multiple_h1'])}")
    print(f"  • Corrigés: {fixed_count['multiple_h1']}")
    
    print(f"\n✅ H1 DUPLIQUÉS:")
    print(f"  • Détectés: {len(issues_found['duplicate_h1'])}")
    print(f"  • Corrigés: {fixed_count['duplicate_h1']}")
    
    print(f"\n✅ H2 AVANT H1:")
    print(f"  • Détectés: {len(issues_found['h2_before_h1'])}")
    print(f"  • Corrigés: {fixed_count['h2_before_h1']}")
    
    print("\n" + "=" * 80)
    
    # Sauvegarder le rapport
    import json
    with open('h1_issues_report.json', 'w', encoding='utf-8') as f:
        json.dump(issues_found, f, indent=2, ensure_ascii=False)
    print("💾 Rapport sauvegardé dans: h1_issues_report.json")

if __name__ == '__main__':
    main()

