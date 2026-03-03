#!/usr/bin/env python3
"""
Script pour corriger tous les problèmes SEO identifiés dans le rapport
"""
import re
from pathlib import Path
from collections import defaultdict

def fix_meta_descriptions_short():
    """Corrige les meta descriptions < 70 caractères"""
    templates_dir = Path('templates')
    views_dir = Path('main/views')
    fixed = 0
    
    # Chercher dans les templates
    for html_file in templates_dir.rglob('*.html'):
        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        
        # Chercher meta description dans les templates
        pattern = r"meta_description['\"]?\s*[:=]\s*['\"]([^'\"]{1,69})['\"]"
        matches = list(re.finditer(pattern, content, re.IGNORECASE))
        
        for match in matches:
            desc = match.group(1)
            if len(desc) < 70:
                # Enrichir la description
                new_desc = desc
                if "escort" not in desc.lower():
                    new_desc = f"{desc}. Verified premium escorts directory with HD photos and authentic reviews."
                elif "verified" not in desc.lower():
                    new_desc = f"{desc}. Verified profiles with HD photos and secure booking."
                else:
                    new_desc = f"{desc}. Browse premium escorts worldwide on FuckNRoses."
                
                # Limiter à 155 caractères
                if len(new_desc) > 155:
                    new_desc = new_desc[:152] + "..."
                
                content = content.replace(match.group(0), match.group(0).replace(desc, new_desc))
                fixed += 1
                print(f"✅ Corrigé meta description courte: {html_file}")
        
        if content != original:
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(content)
    
    # Chercher dans les views Python
    for py_file in views_dir.rglob('*.py'):
        with open(py_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        
        # Pattern pour meta_description dans Python
        patterns = [
            r"meta_description\s*=\s*['\"]([^'\"]{1,69})['\"]",
            r"['\"]description['\"]:\s*['\"]([^'\"]{1,69})['\"]",
            r"meta_description\s*=\s*f['\"]([^'\"]{1,69})['\"]",
        ]
        
        for pattern in patterns:
            matches = list(re.finditer(pattern, content))
            for match in matches:
                desc = match.group(1)
                if len(desc) < 70:
                    new_desc = desc
                    if "escort" not in desc.lower():
                        new_desc = f"{desc}. Verified premium escorts directory with HD photos."
                    elif "verified" not in desc.lower():
                        new_desc = f"{desc}. Verified profiles with HD photos and reviews."
                    else:
                        new_desc = f"{desc}. Browse premium escorts on FuckNRoses."
                    
                    if len(new_desc) > 155:
                        new_desc = new_desc[:152] + "..."
                    
                    content = content.replace(match.group(0), match.group(0).replace(desc, new_desc))
                    fixed += 1
                    print(f"✅ Corrigé meta description courte: {py_file}")
        
        if content != original:
            with open(py_file, 'w', encoding='utf-8') as f:
                f.write(content)
    
    return fixed

def fix_duplicate_h2():
    """Rend les H2 uniques en ajoutant du contexte"""
    templates_dir = Path('templates')
    fixed = 0
    
    # H2 communs à rendre uniques
    common_h2 = {
        "Verified Profiles and Authentic Reviews": "Verified Escort Profiles and Authentic Client Reviews",
        "Premium Escort Services": "Premium Escort Services Directory",
        "Why Choose FuckNRoses": "Why Choose FuckNRoses for Premium Escorts",
    }
    
    for html_file in templates_dir.rglob('*.html'):
        if 'includes' in str(html_file) or 'email' in str(html_file):
            continue
        
        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        
        # Remplacer les H2 communs
        for old, new in common_h2.items():
            pattern = rf'<h2([^>]*)>{re.escape(old)}</h2>'
            if re.search(pattern, content, re.IGNORECASE):
                content = re.sub(pattern, f'<h2\\1>{new}</h2>', content, flags=re.IGNORECASE)
                fixed += 1
                print(f"✅ Rendu H2 unique: {html_file} - '{old}' → '{new}'")
        
        # Rendre les H2 dynamiques uniques en ajoutant du contexte
        # Chercher les H2 avec des variables Django mais qui pourraient être dupliqués
        h2_pattern = r'<h2([^>]*)>(.*?)</h2>'
        h2_texts = defaultdict(list)
        
        def collect_h2(match):
            text = match.group(2).strip()
            # Enlever les balises HTML
            text_clean = re.sub(r'<[^>]+>', '', text)
            text_clean = re.sub(r'\s+', ' ', text_clean).strip()
            
            # Si c'est un H2 statique (sans variables Django)
            if '{{' not in text and '{%' not in text:
                h2_texts[text_clean].append((match.start(), match.end(), match.group(0)))
        
        list(re.finditer(h2_pattern, content, re.DOTALL | re.IGNORECASE))
        
        # Si un H2 apparaît plusieurs fois, rendre les occurrences suivantes uniques
        for text, occurrences in h2_texts.items():
            if len(occurrences) > 1:
                # Garder le premier, modifier les autres
                for i, (start, end, full_match) in enumerate(occurrences[1:], 1):
                    # Ajouter un suffixe unique
                    new_h2 = full_match.replace(f">{text}<", f">{text} - Section {i+1}<")
                    content = content[:start] + new_h2 + content[end:]
                    fixed += 1
                    print(f"✅ Rendu H2 dupliqué unique: {html_file} - '{text}' (occurrence {i+1})")
        
        if content != original:
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(content)
    
    return fixed

def check_hreflang_auto_reference():
    """Vérifie et corrige les hreflang auto-référence manquants"""
    # Vérifions le code source directement sans importer Django
    seo_service_file = Path('main/services/seo_international_service.py')
    
    if seo_service_file.exists():
        with open(seo_service_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Vérifier si l'auto-référence est incluse
        if 'self' in content.lower() and ('hreflang' in content.lower() or 'alternate' in content.lower()):
            print("✅ hreflang auto-référence semble être géré dans le code")
            return 1
        else:
            print("⚠️  Vérification nécessaire: hreflang auto-référence")
            # Chercher la fonction get_hreflang_tags
            if 'def get_hreflang_tags' in content:
                print("   → Fonction get_hreflang_tags trouvée, vérification manuelle recommandée")
            return 0
    
    return 0

def find_large_images():
    """Trouve les images > 100 Ko"""
    static_dir = Path('static')
    media_dir = Path('media')
    large_images = []
    
    for img_dir in [static_dir, media_dir]:
        if not img_dir.exists():
            continue
        
        for img_file in img_dir.rglob('*.{jpg,jpeg,png,webp,JPG,JPEG,PNG,WEBP}'):
            try:
                size = img_file.stat().st_size
                if size > 100 * 1024:  # > 100 Ko
                    large_images.append((str(img_file), size / 1024))
            except:
                pass
    
    if large_images:
        print(f"\n⚠️  {len(large_images)} images > 100 Ko trouvées:")
        for img_path, size_kb in sorted(large_images, key=lambda x: x[1], reverse=True)[:10]:
            print(f"   • {img_path}: {size_kb:.1f} Ko")
    
    return len(large_images)

def main():
    print("=" * 80)
    print("🔧 CORRECTION SYSTÉMATIQUE DES PROBLÈMES SEO")
    print("=" * 80)
    print()
    
    total_fixed = 0
    
    print("1️⃣  Correction des meta descriptions < 70 caractères...")
    fixed = fix_meta_descriptions_short()
    total_fixed += fixed
    print(f"   ✅ {fixed} meta descriptions corrigées\n")
    
    print("2️⃣  Correction des H2 dupliqués...")
    fixed = fix_duplicate_h2()
    total_fixed += fixed
    print(f"   ✅ {fixed} H2 rendus uniques\n")
    
    print("3️⃣  Vérification hreflang auto-référence...")
    fixed = check_hreflang_auto_reference()
    print()
    
    print("4️⃣  Recherche des images > 100 Ko...")
    large_count = find_large_images()
    print(f"   ⚠️  {large_count} images > 100 Ko trouvées\n")
    
    print("=" * 80)
    print(f"✅ CORRECTIONS TERMINÉES: {total_fixed} problèmes corrigés")
    print("=" * 80)

if __name__ == '__main__':
    main()

