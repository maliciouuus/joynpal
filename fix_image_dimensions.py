#!/usr/bin/env python3
"""
Script pour ajouter automatiquement width et height aux images sans dimensions
"""
import re
from pathlib import Path

# Dimensions par défaut selon le type d'image
DEFAULT_DIMENSIONS = {
    'logo': {'width': '150', 'height': '40'},
    'flag': {'width': '24', 'height': '18'},
    'avatar': {'width': '200', 'height': '200'},
    'photo': {'width': '400', 'height': '300'},
    'card': {'width': '300', 'height': '200'},
    'default': {'width': '400', 'height': '300'},
}

def get_default_dimensions(src):
    """Détermine les dimensions par défaut selon le src de l'image"""
    src_lower = src.lower()
    
    if 'logo' in src_lower:
        return DEFAULT_DIMENSIONS['logo']
    elif 'flag' in src_lower:
        return DEFAULT_DIMENSIONS['flag']
    elif 'avatar' in src_lower or 'profile' in src_lower:
        return DEFAULT_DIMENSIONS['avatar']
    elif 'card' in src_lower:
        return DEFAULT_DIMENSIONS['card']
    elif 'photo' in src_lower or 'image' in src_lower:
        return DEFAULT_DIMENSIONS['photo']
    else:
        return DEFAULT_DIMENSIONS['default']

def fix_image_dimensions(file_path):
    """Ajoute width et height aux images qui n'en ont pas"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Pattern pour trouver les balises <img> sans width ou height
        # Pattern 1: <img ...> (sans width ni height)
        def fix_img_tag(match):
            full_tag = match.group(0)
            
            # Si width et height sont déjà présents, ne rien faire
            if 'width=' in full_tag and 'height=' in full_tag:
                return full_tag
            
            # Extraire le src pour déterminer les dimensions par défaut
            src_match = re.search(r'src=["\']([^"\']+)["\']', full_tag)
            src = src_match.group(1) if src_match else ''
            dims = get_default_dimensions(src)
            
            # Ajouter width et height avant le >
            if 'width=' not in full_tag:
                # Insérer width avant le > ou avant un autre attribut
                if full_tag.endswith('>'):
                    full_tag = full_tag[:-1] + f' width="{dims["width"]}"' + '>'
                else:
                    # Insérer avant le dernier attribut
                    full_tag = re.sub(r'(\s+)([a-z]+=["\'][^"\']*["\'])(\s*>)$', 
                                    r'\1width="' + dims['width'] + r'" \2\3', full_tag)
            
            if 'height=' not in full_tag:
                # Insérer height
                if 'width=' in full_tag:
                    # Insérer après width
                    full_tag = re.sub(r'(width=["\'][^"\']*["\'])(\s+)', 
                                    r'\1\2height="' + dims['height'] + r'" ', full_tag)
                else:
                    # Insérer avant le >
                    if full_tag.endswith('>'):
                        full_tag = full_tag[:-1] + f' height="{dims["height"]}"' + '>'
            
            return full_tag
        
        # Remplacer toutes les balises <img> sans dimensions
        # Pattern plus simple : trouver <img ...> et vérifier
        lines = content.split('\n')
        fixed_lines = []
        
        for line in lines:
            # Chercher les balises <img> dans cette ligne
            if '<img' in line and '>' in line:
                # Pattern pour trouver toutes les balises img
                img_pattern = r'<img([^>]+)>'
                
                def process_img(match):
                    img_attrs = match.group(1)
                    full_img = f'<img{img_attrs}>'
                    
                    # Si width et height sont déjà présents, ne rien faire
                    if 'width=' in img_attrs and 'height=' in img_attrs:
                        return full_img
                    
                    # Extraire le src
                    src_match = re.search(r'src=["\']([^"\']+)["\']', img_attrs)
                    src = src_match.group(1) if src_match else ''
                    dims = get_default_dimensions(src)
                    
                    # Ajouter width et height
                    new_attrs = img_attrs
                    if 'width=' not in new_attrs:
                        new_attrs = new_attrs.rstrip() + f' width="{dims["width"]}"'
                    if 'height=' not in new_attrs:
                        new_attrs = new_attrs.rstrip() + f' height="{dims["height"]}"'
                    
                    return f'<img{new_attrs}>'
                
                line = re.sub(img_pattern, process_img, line)
            
            fixed_lines.append(line)
        
        new_content = '\n'.join(fixed_lines)
        
        if new_content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True
        return False
    except Exception as e:
        print(f"❌ Erreur lors du traitement de {file_path}: {e}")
        return False

def main():
    """Corrige tous les fichiers templates"""
    templates_dir = Path('templates')
    fixed_count = 0
    
    # Parcourir tous les fichiers HTML
    for html_file in templates_dir.rglob('*.html'):
        # Ignorer les includes et emails (souvent des fragments)
        if 'includes' in str(html_file) or 'email' in str(html_file):
            continue
            
        if fix_image_dimensions(html_file):
            print(f"✅ Corrigé: {html_file}")
            fixed_count += 1
    
    print(f"\n🎉 {fixed_count} fichiers corrigés!")

if __name__ == '__main__':
    main()
