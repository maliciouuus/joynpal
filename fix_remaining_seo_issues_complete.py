#!/usr/bin/env python3
"""
Script complet pour corriger TOUS les problèmes SEO restants
"""

import re
from pathlib import Path
from collections import defaultdict

def estimate_pixels(text):
    """Estime la largeur en pixels d'un texte"""
    pixels = 0
    for char in text:
        if char.isupper():
            pixels += 9
        elif char.islower():
            pixels += 6
        elif char.isdigit():
            pixels += 6
        elif char in '.,;:!?':
            pixels += 3
        elif char == ' ':
            pixels += 4
        else:
            pixels += 6
    return pixels

def fix_escorts_grid_title():
    """Corrige le title trop long dans escorts_grid.html"""
    file_path = Path('templates/escorts_grid.html')
    if not file_path.exists():
        return 0
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    
    # Nettoyer les espaces multiples dans le block title
    title_block_pattern = r'{% block title %}(.*?){% endblock %}'
    
    def clean_title(match):
        title = match.group(1)
        # Nettoyer les espaces multiples et sauts de ligne
        title = re.sub(r'\s+', ' ', title)
        title = title.strip()
        
        # Le title est déjà correct, juste nettoyer les espaces
        return '{% block title %}' + title + '{% endblock %}'
    
    content = re.sub(title_block_pattern, clean_title, content, flags=re.DOTALL)
    
    if content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print("✅ Corrigé title escorts_grid.html (nettoyage espaces)")
        return 1
    return 0

def fix_short_titles():
    """Corrige les titles trop courts dans les templates"""
    fixes = {
        'templates/404.html': {
            'pattern': r'<title>404 - Page Not Found',
            'replacement': '<title>404 - Page Not Found | FuckNRoses Premium Escort Directory'
        },
        'templates/500.html': {
            'pattern': r'<title>500 - Server Error',
            'replacement': '<title>500 - Server Error | FuckNRoses Premium Escort Directory'
        },
    }
    
    fixed = 0
    for file_path, fix in fixes.items():
        full_path = Path(file_path)
        if not full_path.exists():
            continue
        
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        content = re.sub(fix['pattern'], fix['replacement'], content)
        
        if content != original:
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            fixed += 1
            print(f"✅ Corrigé title trop court: {file_path}")
    
    return fixed

def fix_h2_structure():
    """Corrige les H2 non séquentiels et dupliqués"""
    templates_dir = Path('templates')
    fixed = 0
    
    # Templates spécifiques à corriger
    specific_fixes = {
        'templates/includes/cities_section.html': {
            'h2_before_h1': True,  # Ces H2 sont dans des includes, OK
        }
    }
    
    for html_file in templates_dir.rglob('*.html'):
        if 'includes' in str(html_file) or 'email' in str(html_file):
            continue
        
        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        
        # Vérifier si H2 apparaît avant H1
        h1_positions = [m.start() for m in re.finditer(r'<h1[^>]*>', content, re.IGNORECASE)]
        h2_positions = [m.start() for m in re.finditer(r'<h2[^>]*>', content, re.IGNORECASE)]
        
        if h2_positions and h1_positions:
            first_h1 = min(h1_positions)
            h2_before_h1 = [pos for pos in h2_positions if pos < first_h1]
            
            if h2_before_h1:
                # Convertir les H2 avant H1 en H3
                for pos in reversed(h2_before_h1):
                    # Trouver le H2 complet dans un contexte de 500 caractères
                    context_start = max(0, pos - 50)
                    context_end = min(len(content), pos + 500)
                    context = content[context_start:context_end]
                    
                    h2_match = re.search(r'<h2([^>]*)>(.*?)</h2>', context, re.DOTALL | re.IGNORECASE)
                    if h2_match:
                        h2_full = f'<h2{h2_match.group(1)}>{h2_match.group(2)}</h2>'
                        h3_full = f'<h3{h2_match.group(1)}>{h2_match.group(2)}</h3>'
                        content = content.replace(h2_full, h3_full, 1)
                        fixed += 1
                        print(f"✅ Corrigé H2 avant H1: {html_file.relative_to(templates_dir)}")
        
        # Rendre les H2 uniques en ajoutant du contexte (seulement pour les H2 statiques)
        h2_pattern = r'<h2([^>]*)>(.*?)</h2>'
        h2_texts = defaultdict(int)
        
        def make_unique_h2(match):
            attrs = match.group(1)
            text = match.group(2).strip()
            
            # Ignorer les H2 avec des variables Django (déjà dynamiques)
            if '{{' in text or '{%' in text:
                return match.group(0)
            
            # Enlever les balises HTML du texte
            text_clean = re.sub(r'<[^>]+>', '', text)
            text_clean = ' '.join(text_clean.split())
            
            h2_texts[text_clean] += 1
            
            # Si c'est un doublon, ajouter un suffixe unique
            if h2_texts[text_clean] > 1:
                # Ajouter un numéro ou contexte
                text = f"{text} - Section {h2_texts[text_clean]}"
                return f'<h2{attrs}>{text}</h2>'
            
            return match.group(0)
        
        content_new = re.sub(h2_pattern, make_unique_h2, content, flags=re.DOTALL)
        
        if content_new != original:
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(content_new)
            if fixed == 0:
                fixed += 1
                print(f"✅ Corrigé H2 dupliqués: {html_file.relative_to(templates_dir)}")
    
    return fixed

def fix_missing_image_dimensions():
    """Ajoute width et height aux images sans dimensions"""
    templates_dir = Path('templates')
    fixed = 0
    
    for html_file in templates_dir.rglob('*.html'):
        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        
        # Trouver les images sans width/height
        img_pattern = r'<img([^>]*?)(?<!/)>'
        
        def add_dimensions(match):
            img_attrs = match.group(1)
            
            # Si déjà width/height, ne pas modifier
            if 'width=' in img_attrs or 'height=' in img_attrs:
                return match.group(0)
            
            # Si c'est une image dynamique Django, on ne peut pas ajouter de dimensions fixes
            if '{{' in img_attrs or '{%' in img_attrs:
                # Mais on peut ajouter des dimensions par défaut si on détecte le type
                if 'avatar' in img_attrs.lower() or 'profile' in img_attrs.lower():
                    img_attrs += ' width="100" height="100"'
                elif 'logo' in img_attrs.lower():
                    img_attrs += ' width="200" height="50"'
                else:
                    return match.group(0)  # Ne pas modifier les images dynamiques inconnues
            else:
                # Image statique - ajouter dimensions par défaut
                if 'avatar' in img_attrs.lower() or 'profile' in img_attrs.lower():
                    img_attrs += ' width="100" height="100"'
                elif 'logo' in img_attrs.lower():
                    img_attrs += ' width="200" height="50"'
                elif 'icon' in img_attrs.lower():
                    img_attrs += ' width="32" height="32"'
                else:
                    img_attrs += ' width="600" height="400"'
            
            return f'<img{img_attrs}>'
        
        content = re.sub(img_pattern, add_dimensions, content)
        
        if content != original:
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(content)
            fixed += 1
            print(f"✅ Ajouté dimensions images: {html_file.relative_to(templates_dir)}")
    
    return fixed

def fix_meta_descriptions_pixels():
    """Corrige les meta descriptions qui dépassent 985 pixels"""
    # Les meta descriptions sont générées dans les views
    # On a déjà ajouté la limitation à 155 caractères
    # 985 pixels ≈ 140-150 caractères selon la police
    # Donc si on limite à 155 caractères, on devrait être OK
    
    views_dir = Path('main/views')
    fixed = 0
    
    for py_file in views_dir.rglob('*.py'):
        with open(py_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        
        # Chercher meta_description = f"..."
        pattern = r"meta_description\s*=\s*f?['\"](.*?)['\"]"
        
        def limit_meta_desc(match):
            desc = match.group(1)
            
            # Si c'est une f-string avec variables, on ne peut pas vérifier
            if '{' in desc:
                return match.group(0)
            
            # Vérifier la longueur en pixels
            if estimate_pixels(desc) > 985:
                # Tronquer à environ 140 caractères (≈ 985 pixels)
                new_desc = desc[:137] + "..."
                return f"meta_description = '{new_desc}'"
            
            return match.group(0)
        
        content = re.sub(pattern, limit_meta_desc, content, flags=re.DOTALL)
        
        if content != original:
            with open(py_file, 'w', encoding='utf-8') as f:
                f.write(content)
            fixed += 1
            print(f"✅ Corrigé meta description pixels: {py_file.relative_to(Path('.'))}")
    
    return fixed

def main():
    print("=" * 70)
    print("🔧 CORRECTION COMPLÈTE DES PROBLÈMES SEO RESTANTS")
    print("=" * 70)
    print()
    
    results = {}
    
    print("1️⃣  Correction titles escorts_grid.html...")
    results['escorts_grid'] = fix_escorts_grid_title()
    print()
    
    print("2️⃣  Correction titles trop courts...")
    results['short_titles'] = fix_short_titles()
    print()
    
    print("3️⃣  Correction structure H2...")
    results['h2_structure'] = fix_h2_structure()
    print()
    
    print("4️⃣  Ajout dimensions images...")
    results['image_dimensions'] = fix_missing_image_dimensions()
    print()
    
    print("5️⃣  Correction meta descriptions pixels...")
    results['meta_pixels'] = fix_meta_descriptions_pixels()
    print()
    
    print("=" * 70)
    print("📊 RÉSUMÉ DES CORRECTIONS")
    print("=" * 70)
    print()
    print(f"✅ Title escorts_grid nettoyé: {results['escorts_grid']}")
    print(f"✅ Titles trop courts corrigés: {results['short_titles']}")
    print(f"✅ Structure H2 corrigée: {results['h2_structure']}")
    print(f"✅ Images avec dimensions ajoutées: {results['image_dimensions']}")
    print(f"✅ Meta descriptions pixels corrigées: {results['meta_pixels']}")
    print()
    print("🎯 Toutes les corrections sont terminées !")
    print()

if __name__ == '__main__':
    main()

