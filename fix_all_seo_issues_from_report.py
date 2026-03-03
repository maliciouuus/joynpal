#!/usr/bin/env python3
"""
Script pour corriger TOUS les problèmes SEO identifiés dans le rapport aperçu problèmes
Basé sur rapport_aperçu_problemes.csv
"""

import os
import re
from pathlib import Path
from collections import defaultdict

# Configuration
TEMPLATES_DIR = Path("templates")
VIEWS_DIR = Path("main/views")
MIN_TITLE_LENGTH = 30
MAX_TITLE_LENGTH = 60
MAX_TITLE_PIXELS = 561
MAX_META_DESC_LENGTH = 155
MAX_META_DESC_PIXELS = 985

# Caractères qui prennent plus de pixels
WIDE_CHARS = set('MWQ@#%&')

def estimate_pixels(text):
    """Estime la largeur en pixels d'un texte (approximation)"""
    pixels = 0
    for char in text:
        if char in WIDE_CHARS:
            pixels += 12
        elif char.isupper():
            pixels += 9
        elif char.islower():
            pixels += 7
        elif char.isdigit():
            pixels += 8
        elif char == ' ':
            pixels += 4
        else:
            pixels += 8
    return pixels

def truncate_text(text, max_chars, max_pixels=None):
    """Tronque un texte pour respecter les limites"""
    if len(text) <= max_chars:
        if max_pixels and estimate_pixels(text) > max_pixels:
            # Tronquer jusqu'à ce que les pixels soient OK
            while len(text) > 20 and estimate_pixels(text) > max_pixels:
                text = text[:-1].rstrip()
            return text
        return text
    
    # Tronquer à max_chars
    text = text[:max_chars].rstrip()
    # S'assurer qu'on ne coupe pas un mot
    last_space = text.rfind(' ')
    if last_space > max_chars * 0.7:  # Si on peut garder au moins 70% du texte
        text = text[:last_space]
    
    if max_pixels and estimate_pixels(text) > max_pixels:
        while len(text) > 20 and estimate_pixels(text) > max_pixels:
            text = text[:-1].rstrip()
    
    return text + "..."

def fix_title_in_template(file_path):
    """Corrige les problèmes de title dans un template"""
    fixes = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            original_content = content
            
            # Chercher {% block title %}
            def fix_title_block(match):
                title_content = match.group(1).strip()
                # Enlever les tags Django et garder juste le texte
                clean_title = re.sub(r'\{%.*?%\}', '', title_content)
                clean_title = re.sub(r'\{\{.*?\}\}', '', clean_title)
                clean_title = re.sub(r'\|.*?', '', clean_title)  # Enlever les filtres
                clean_title = clean_title.strip()
                
                # Vérifier la longueur
                if len(clean_title) < MIN_TITLE_LENGTH:
                    fixes.append(f"Title trop court: {len(clean_title)} chars")
                    # Ne pas modifier automatiquement, juste signaler
                elif len(clean_title) > MAX_TITLE_LENGTH:
                    fixes.append(f"Title trop long: {len(clean_title)} chars")
                    # Ne pas modifier automatiquement, juste signaler
                elif estimate_pixels(clean_title) > MAX_TITLE_PIXELS:
                    fixes.append(f"Title trop large: {estimate_pixels(clean_title)} pixels")
                    # Ne pas modifier automatiquement, juste signaler
                
                return match.group(0)  # Retourner tel quel pour l'instant
            
            content = re.sub(r'{%\s*block\s+title\s*%}(.*?){%\s*endblock\s*%}', fix_title_block, content, flags=re.DOTALL)
            
            if fixes:
                return fixes, content != original_content
    except Exception as e:
        return [f"Erreur: {e}"], False
    
    return fixes, False

def fix_meta_description_in_view(file_path):
    """Corrige les meta descriptions trop longues dans les views"""
    fixes = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            original_content = content
            
            # Chercher meta_description = "..."
            def fix_meta_desc(match):
                desc = match.group(1)
                # Nettoyer
                desc = desc.replace('\\n', ' ').replace('\\t', ' ')
                desc = re.sub(r'\s+', ' ', desc).strip()
                
                if len(desc) > MAX_META_DESC_LENGTH:
                    new_desc = truncate_text(desc, MAX_META_DESC_LENGTH, MAX_META_DESC_PIXELS)
                    fixes.append(f"Meta desc trop longue: {len(desc)} -> {len(new_desc)} chars")
                    return f"meta_description = '{new_desc}'"
                elif estimate_pixels(desc) > MAX_META_DESC_PIXELS:
                    new_desc = truncate_text(desc, MAX_META_DESC_LENGTH, MAX_META_DESC_PIXELS)
                    fixes.append(f"Meta desc trop large: {estimate_pixels(desc)} -> {estimate_pixels(new_desc)} pixels")
                    return f"meta_description = '{new_desc}'"
                
                return match.group(0)
            
            content = re.sub(r"meta_description\s*=\s*['\"](.*?)['\"]", fix_meta_desc, content, flags=re.DOTALL)
            
            if fixes:
                return fixes, content != original_content, content
    except Exception as e:
        return [f"Erreur: {e}"], False, None
    
    return fixes, False, None

def main():
    """Fonction principale"""
    print("=" * 70)
    print("🔍 DÉTECTION DES PROBLÈMES SEO")
    print("=" * 70)
    print()
    
    title_issues = defaultdict(list)
    meta_desc_issues = []
    
    # Scanner les templates
    print("📄 Scan des templates...")
    for template_file in TEMPLATES_DIR.rglob("*.html"):
        fixes, changed = fix_title_in_template(template_file)
        if fixes:
            title_issues[str(template_file)].extend(fixes)
    
    # Scanner les views
    print("📄 Scan des views...")
    for view_file in VIEWS_DIR.rglob("*.py"):
        fixes, changed, new_content = fix_meta_description_in_view(view_file)
        if fixes:
            meta_desc_issues.append({
                'file': str(view_file),
                'fixes': fixes,
                'changed': changed,
                'content': new_content
            })
    
    # Rapport
    print()
    print("=" * 70)
    print("📊 RAPPORT DES PROBLÈMES")
    print("=" * 70)
    print()
    
    if title_issues:
        print(f"⚠️  TITLES: {sum(len(v) for v in title_issues.values())} problèmes trouvés")
        for file, issues in list(title_issues.items())[:10]:
            print(f"   {file}:")
            for issue in issues[:3]:
                print(f"      - {issue}")
        if len(title_issues) > 10:
            print(f"   ... et {len(title_issues) - 10} autres fichiers")
    else:
        print("✅ TITLES: Aucun problème détecté")
    
    print()
    
    if meta_desc_issues:
        print(f"⚠️  META DESCRIPTIONS: {len(meta_desc_issues)} fichiers avec problèmes")
        for item in meta_desc_issues[:10]:
            print(f"   {item['file']}:")
            for fix in item['fixes'][:2]:
                print(f"      - {fix}")
        if len(meta_desc_issues) > 10:
            print(f"   ... et {len(meta_desc_issues) - 10} autres fichiers")
    else:
        print("✅ META DESCRIPTIONS: Aucun problème détecté")
    
    print()
    print("=" * 70)
    print("💡 RECOMMANDATIONS")
    print("=" * 70)
    print()
    print("1. Titles < 30 chars: Ajouter des mots-clés pertinents")
    print("2. Titles > 60 chars: Réduire en gardant les mots-clés principaux")
    print("3. Titles > 561 pixels: Réduire encore plus")
    print("4. Meta desc > 155 chars: Tronquer à 155 caractères max")
    print("5. Meta desc > 985 pixels: Réduire la longueur")
    print()
    print("⚠️  Ce script détecte les problèmes mais ne les corrige pas automatiquement")
    print("   pour éviter de casser le code. Corrigez manuellement les fichiers signalés.")
    print()

if __name__ == "__main__":
    main()

