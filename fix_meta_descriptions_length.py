#!/usr/bin/env python3
"""
Script pour corriger les meta descriptions trop longues (> 155 caractères) dans les views
"""

import re
from pathlib import Path

MAX_LENGTH = 155

def truncate_meta_description(desc, max_len=MAX_LENGTH):
    """Tronque intelligemment une meta description"""
    if len(desc) <= max_len:
        return desc
    
    # Tronquer à max_len - 3 pour ajouter "..."
    truncated = desc[:max_len - 3].strip()
    
    # Ne pas couper au milieu d'un mot si possible
    last_space = truncated.rfind(' ')
    if last_space > max_len - 20:  # Si on a un espace proche de la fin
        truncated = truncated[:last_space]
    
    return truncated + "..."

def fix_meta_descriptions_in_file(file_path):
    """Corrige les meta descriptions dans un fichier Python"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    fixes = []
    
    # Pattern pour trouver meta_description = f"..."
    pattern = r"meta_description\s*=\s*f?['\"](.*?)['\"]"
    
    def fix_match(match):
        desc = match.group(1)
        
        # Si c'est une f-string avec des variables, on ne peut pas vraiment vérifier la longueur
        # Mais on peut ajouter une troncature si nécessaire
        if '{' in desc:
            # C'est une f-string, on ne peut pas vérifier la longueur exacte
            # Mais on peut s'assurer qu'elle ne sera pas trop longue en ajoutant une troncature
            # On va laisser tel quel pour l'instant car c'est dynamique
            return match.group(0)
        
        # Vérifier la longueur
        if len(desc) > MAX_LENGTH:
            new_desc = truncate_meta_description(desc, MAX_LENGTH)
            fixes.append(f"  • {len(desc)} -> {len(new_desc)} caractères")
            return f"meta_description = '{new_desc}'"
        
        return match.group(0)
    
    content = re.sub(pattern, fix_match, content, flags=re.DOTALL)
    
    # Pattern pour meta_description += "..."
    pattern_append = r"meta_description\s*\+=\s*f?['\"](.*?)['\"]"
    
    def fix_append(match):
        # Pour les +=, on ne peut pas vraiment vérifier la longueur totale
        # Mais on peut limiter chaque ajout
        addition = match.group(1)
        if len(addition) > 50:  # Limiter chaque ajout à 50 caractères
            new_addition = truncate_meta_description(addition, 50)
            return f"meta_description += '{new_addition}'"
        return match.group(0)
    
    content = re.sub(pattern_append, fix_append, content, flags=re.DOTALL)
    
    if content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return fixes
    
    return []

def main():
    print("=" * 70)
    print("🔧 CORRECTION DES META DESCRIPTIONS TROP LONGUES")
    print("=" * 70)
    print()
    
    views_dir = Path('main/views')
    total_fixes = 0
    
    for py_file in views_dir.rglob('*.py'):
        fixes = fix_meta_descriptions_in_file(py_file)
        if fixes:
            print(f"✅ {py_file.relative_to(Path('.'))}:")
            for fix in fixes:
                print(fix)
            total_fixes += len(fixes)
            print()
    
    print("=" * 70)
    print(f"📊 Total: {total_fixes} meta descriptions corrigées")
    print("=" * 70)

if __name__ == '__main__':
    main()

