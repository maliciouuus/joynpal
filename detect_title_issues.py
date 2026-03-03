#!/usr/bin/env python3
"""
Script pour détecter les problèmes de titles SEO :
- Titles < 30 caractères
- Titles dupliqués
- Titles > 60 caractères ou > 561 pixels
"""

import os
import re
from collections import defaultdict
from pathlib import Path

# Configuration
TEMPLATES_DIR = Path("templates")
MIN_TITLE_LENGTH = 30
MAX_TITLE_LENGTH = 60
MAX_TITLE_PIXELS = 561  # Approximation Google

# Caractères qui prennent plus de pixels (approximation)
WIDE_CHARS = set('MWQ@#%&')

def estimate_pixels(title):
    """Estime la largeur en pixels d'un title (approximation)"""
    pixels = 0
    for char in title:
        if char in WIDE_CHARS:
            pixels += 12  # Caractères larges
        elif char.isupper():
            pixels += 9
        elif char.islower():
            pixels += 7
        elif char.isdigit():
            pixels += 8
        elif char == ' ':
            pixels += 4
        else:
            pixels += 8  # Par défaut
    return pixels

def extract_title_from_template(file_path):
    """Extrait le title d'un template Django"""
    titles = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
            # Chercher {% block title %}
            block_title_match = re.search(r'{%\s*block\s+title\s*%}(.*?){%\s*endblock\s*%}', content, re.DOTALL)
            if block_title_match:
                title = block_title_match.group(1).strip()
                # Nettoyer les tags Django
                title = re.sub(r'\{%.*?%\}', '', title)
                title = re.sub(r'\{\{.*?\}\}', '', title)
                title = re.sub(r'\|.*', '', title)  # Enlever les filtres
                title = title.strip()
                if title:
                    titles.append(title)
            
            # Chercher <title> dans le template
            title_tag_match = re.search(r'<title[^>]*>(.*?)</title>', content, re.DOTALL | re.IGNORECASE)
            if title_tag_match:
                title = title_tag_match.group(1).strip()
                # Nettoyer les tags Django
                title = re.sub(r'\{%.*?%\}', '', title)
                title = re.sub(r'\{\{.*?\}\}', '', title)
                title = re.sub(r'\|.*', '', title)
                title = title.strip()
                if title and title not in titles:
                    titles.append(title)
            
            # Chercher meta_title dans le contexte
            meta_title_match = re.search(r"meta_title\s*[:=]\s*['\"](.*?)['\"]", content)
            if meta_title_match:
                title = meta_title_match.group(1).strip()
                if title and title not in titles:
                    titles.append(title)
            
    except Exception as e:
        print(f"Erreur lors de la lecture de {file_path}: {e}")
    
    return titles

def scan_templates():
    """Scanne tous les templates pour détecter les problèmes de titles"""
    issues = {
        'too_short': [],
        'too_long': [],
        'too_wide': [],
        'duplicates': defaultdict(list)
    }
    
    all_titles = []
    
    # Parcourir tous les fichiers templates
    for root, dirs, files in os.walk(TEMPLATES_DIR):
        # Ignorer les dossiers __pycache__ et migrations
        dirs[:] = [d for d in dirs if d not in ['__pycache__', 'migrations']]
        
        for file in files:
            if file.endswith(('.html', '.htm')):
                file_path = Path(root) / file
                relative_path = file_path.relative_to(TEMPLATES_DIR)
                
                titles = extract_title_from_template(file_path)
                
                for title in titles:
                    # Nettoyer le title pour l'analyse
                    clean_title = title.replace('|', '').replace('FuckNRoses', '').strip()
                    
                    # Vérifier la longueur
                    if len(title) < MIN_TITLE_LENGTH:
                        issues['too_short'].append({
                            'file': str(relative_path),
                            'title': title,
                            'length': len(title)
                        })
                    
                    if len(title) > MAX_TITLE_LENGTH:
                        issues['too_long'].append({
                            'file': str(relative_path),
                            'title': title,
                            'length': len(title)
                        })
                    
                    # Vérifier la largeur en pixels
                    pixels = estimate_pixels(title)
                    if pixels > MAX_TITLE_PIXELS:
                        issues['too_wide'].append({
                            'file': str(relative_path),
                            'title': title,
                            'pixels': pixels
                        })
                    
                    # Collecter pour détecter les doublons
                    all_titles.append({
                        'file': str(relative_path),
                        'title': title
                    })
    
    # Détecter les doublons
    title_groups = defaultdict(list)
    for item in all_titles:
        # Normaliser le title pour la comparaison (enlever les variations)
        normalized = item['title'].lower().strip()
        title_groups[normalized].append(item)
    
    for normalized_title, items in title_groups.items():
        if len(items) > 1:
            issues['duplicates'][normalized_title] = items
    
    return issues

def main():
    print("=" * 70)
    print("🔍 DÉTECTION DES PROBLÈMES DE TITLES SEO")
    print("=" * 70)
    print()
    
    issues = scan_templates()
    
    # Afficher les résultats
    print(f"📊 RÉSULTATS:")
    print(f"   - Titles < {MIN_TITLE_LENGTH} caractères: {len(issues['too_short'])}")
    print(f"   - Titles > {MAX_TITLE_LENGTH} caractères: {len(issues['too_long'])}")
    print(f"   - Titles > {MAX_TITLE_PIXELS} pixels: {len(issues['too_wide'])}")
    print(f"   - Titles dupliqués: {len(issues['duplicates'])}")
    print()
    
    # Détails des titles trop courts
    if issues['too_short']:
        print(f"🔴 TITLES TROP COURTS (< {MIN_TITLE_LENGTH} caractères):")
        for item in issues['too_short'][:20]:  # Limiter à 20 pour l'affichage
            print(f"   - {item['file']}: {item['title']} ({item['length']} caractères)")
        if len(issues['too_short']) > 20:
            print(f"   ... et {len(issues['too_short']) - 20} autres")
        print()
    
    # Détails des titles trop longs
    if issues['too_long']:
        print(f"🟡 TITLES TROP LONGS (> {MAX_TITLE_LENGTH} caractères):")
        for item in issues['too_long']:
            print(f"   - {item['file']}: {item['title'][:80]}... ({item['length']} caractères)")
        print()
    
    # Détails des titles trop larges
    if issues['too_wide']:
        print(f"🟡 TITLES TROP LARGES (> {MAX_TITLE_PIXELS} pixels):")
        for item in issues['too_wide']:
            print(f"   - {item['file']}: {item['title'][:80]}... ({item['pixels']} pixels)")
        print()
    
    # Détails des doublons
    if issues['duplicates']:
        print(f"🟡 TITLES DUPLIQUÉS:")
        for normalized_title, items in list(issues['duplicates'].items())[:10]:
            print(f"   - '{normalized_title[:60]}...' apparaît dans {len(items)} fichiers:")
            for item in items[:5]:
                print(f"     • {item['file']}")
            if len(items) > 5:
                print(f"     ... et {len(items) - 5} autres")
        if len(issues['duplicates']) > 10:
            print(f"   ... et {len(issues['duplicates']) - 10} autres doublons")
        print()
    
    # Sauvegarder les résultats dans un fichier
    output_file = "title_issues_report.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 70 + "\n")
        f.write("RAPPORT DES PROBLÈMES DE TITLES SEO\n")
        f.write("=" * 70 + "\n\n")
        
        f.write(f"TITLES TROP COURTS (< {MIN_TITLE_LENGTH} caractères):\n")
        for item in issues['too_short']:
            f.write(f"  {item['file']}: {item['title']} ({item['length']} caractères)\n")
        
        f.write(f"\nTITLES TROP LONGS (> {MAX_TITLE_LENGTH} caractères):\n")
        for item in issues['too_long']:
            f.write(f"  {item['file']}: {item['title']} ({item['length']} caractères)\n")
        
        f.write(f"\nTITLES TROP LARGES (> {MAX_TITLE_PIXELS} pixels):\n")
        for item in issues['too_wide']:
            f.write(f"  {item['file']}: {item['title']} ({item['pixels']} pixels)\n")
        
        f.write(f"\nTITLES DUPLIQUÉS:\n")
        for normalized_title, items in issues['duplicates'].items():
            f.write(f"  '{normalized_title}' apparaît dans {len(items)} fichiers:\n")
            for item in items:
                f.write(f"    - {item['file']}\n")
    
    print(f"✅ Rapport sauvegardé dans: {output_file}")

if __name__ == "__main__":
    main()

