#!/usr/bin/env python3
"""
Script pour détecter les meta descriptions trop longues (> 155 caractères)
"""

import os
import re
from pathlib import Path

# Configuration
TEMPLATES_DIR = Path("templates")
VIEWS_DIR = Path("main/views")
MAX_META_DESC_LENGTH = 155

def extract_meta_description_from_template(file_path):
    """Extrait les meta descriptions d'un template Django"""
    descriptions = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
            # Chercher meta_description dans le contexte
            meta_desc_matches = re.findall(r"meta_description\s*[:=]\s*['\"](.*?)['\"]", content, re.DOTALL)
            for match in meta_desc_matches:
                # Nettoyer les caractères d'échappement
                desc = match.replace('\\n', ' ').replace('\\t', ' ').strip()
                # Enlever les sauts de ligne multiples
                desc = re.sub(r'\s+', ' ', desc)
                if desc:
                    descriptions.append(desc)
            
            # Chercher dans les tags meta
            meta_tag_matches = re.findall(r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']', content, re.DOTALL | re.IGNORECASE)
            for match in meta_tag_matches:
                desc = match.strip()
                if desc:
                    descriptions.append(desc)
            
    except Exception as e:
        print(f"Erreur lors de la lecture de {file_path}: {e}")
    
    return descriptions

def extract_meta_description_from_view(file_path):
    """Extrait les meta descriptions d'une view Django"""
    descriptions = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
            # Chercher meta_description dans les contextes
            meta_desc_matches = re.findall(r"['\"]meta_description['\"]\s*:\s*['\"](.*?)['\"]", content, re.DOTALL)
            for match in meta_desc_matches:
                # Nettoyer les f-strings et variables
                desc = match.replace('\\n', ' ').replace('\\t', ' ').strip()
                # Enlever les sauts de ligne multiples
                desc = re.sub(r'\s+', ' ', desc)
                # Enlever les expressions f-string
                desc = re.sub(r'\{.*?\}', '', desc)
                if desc and len(desc) > 20:  # Ignorer les très courts (probablement des variables)
                    descriptions.append(desc)
            
            # Chercher les f-strings avec meta_description
            f_string_matches = re.findall(r"meta_description\s*=\s*f?['\"](.*?)['\"]", content, re.DOTALL)
            for match in f_string_matches:
                desc = match.strip()
                # Enlever les expressions f-string
                desc = re.sub(r'\{.*?\}', '', desc)
                if desc and len(desc) > 20:
                    descriptions.append(desc)
            
    except Exception as e:
        print(f"Erreur lors de la lecture de {file_path}: {e}")
    
    return descriptions

def scan_files():
    """Scanne tous les fichiers pour détecter les problèmes de meta descriptions"""
    issues = {
        'too_long': [],
        'too_short': [],
    }
    
    # Scanner les templates
    for root, dirs, files in os.walk(TEMPLATES_DIR):
        dirs[:] = [d for d in dirs if d not in ['__pycache__', 'migrations']]
        
        for file in files:
            if file.endswith(('.html', '.htm')):
                file_path = Path(root) / file
                relative_path = file_path.relative_to(TEMPLATES_DIR)
                
                descriptions = extract_meta_description_from_template(file_path)
                
                for desc in descriptions:
                    if len(desc) > MAX_META_DESC_LENGTH:
                        issues['too_long'].append({
                            'file': str(relative_path),
                            'description': desc,
                            'length': len(desc)
                        })
                    elif len(desc) < 50:
                        issues['too_short'].append({
                            'file': str(relative_path),
                            'description': desc,
                            'length': len(desc)
                        })
    
    # Scanner les views
    for root, dirs, files in os.walk(VIEWS_DIR):
        dirs[:] = [d for d in dirs if d not in ['__pycache__', 'migrations']]
        
        for file in files:
            if file.endswith('.py'):
                file_path = Path(root) / file
                relative_path = file_path.relative_to(VIEWS_DIR)
                
                descriptions = extract_meta_description_from_view(file_path)
                
                for desc in descriptions:
                    if len(desc) > MAX_META_DESC_LENGTH:
                        issues['too_long'].append({
                            'file': f"views/{relative_path}",
                            'description': desc,
                            'length': len(desc)
                        })
                    elif len(desc) < 50:
                        issues['too_short'].append({
                            'file': f"views/{relative_path}",
                            'description': desc,
                            'length': len(desc)
                        })
    
    return issues

def truncate_description(desc, max_length=155):
    """Tronque une description intelligemment"""
    if len(desc) <= max_length:
        return desc
    
    # Tronquer à la dernière phrase complète avant max_length
    truncated = desc[:max_length]
    last_period = truncated.rfind('.')
    last_exclamation = truncated.rfind('!')
    last_question = truncated.rfind('?')
    
    last_sentence_end = max(last_period, last_exclamation, last_question)
    
    if last_sentence_end > max_length * 0.7:  # Si on trouve une phrase complète dans les 70% de la longueur
        return truncated[:last_sentence_end + 1]
    
    # Sinon, tronquer à la dernière espace avant max_length
    last_space = truncated.rfind(' ')
    if last_space > max_length * 0.8:
        return truncated[:last_space] + '...'
    
    return truncated + '...'

def main():
    print("=" * 70)
    print("🔍 DÉTECTION DES PROBLÈMES DE META DESCRIPTIONS")
    print("=" * 70)
    print()
    
    issues = scan_files()
    
    # Afficher les résultats
    print(f"📊 RÉSULTATS:")
    print(f"   - Meta descriptions > {MAX_META_DESC_LENGTH} caractères: {len(issues['too_long'])}")
    print(f"   - Meta descriptions < 50 caractères: {len(issues['too_short'])}")
    print()
    
    # Détails des descriptions trop longues
    if issues['too_long']:
        print(f"🔴 META DESCRIPTIONS TROP LONGUES (> {MAX_META_DESC_LENGTH} caractères):")
        for item in issues['too_long'][:20]:
            print(f"   - {item['file']}: {item['length']} caractères")
            print(f"     '{item['description'][:100]}...'")
            print(f"     → Tronqué: '{truncate_description(item['description'])}'")
            print()
        if len(issues['too_long']) > 20:
            print(f"   ... et {len(issues['too_long']) - 20} autres")
        print()
    
    # Sauvegarder les résultats
    output_file = "meta_description_issues_report.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 70 + "\n")
        f.write("RAPPORT DES PROBLÈMES DE META DESCRIPTIONS\n")
        f.write("=" * 70 + "\n\n")
        
        f.write(f"META DESCRIPTIONS TROP LONGUES (> {MAX_META_DESC_LENGTH} caractères):\n")
        for item in issues['too_long']:
            f.write(f"  {item['file']}: {item['length']} caractères\n")
            f.write(f"    Original: {item['description']}\n")
            f.write(f"    Tronqué: {truncate_description(item['description'])}\n\n")
    
    print(f"✅ Rapport sauvegardé dans: {output_file}")

if __name__ == "__main__":
    main()

