#!/usr/bin/env python3
"""
Script Python pour optimiser automatiquement les images volumineuses
Utilise Pillow pour la compression et la conversion
"""
import os
from pathlib import Path
from datetime import datetime

try:
    from PIL import Image
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False
    print("⚠️  Pillow non installé. Installation: pip install Pillow")

def optimize_image(input_path, output_path=None, quality=85, max_width=1920):
    """
    Optimise une image en réduisant sa taille
    
    Args:
        input_path: Chemin de l'image source
        output_path: Chemin de sortie (si None, remplace l'original)
        quality: Qualité JPEG (1-100)
        max_width: Largeur maximale en pixels
    """
    if not PILLOW_AVAILABLE:
        return False, "Pillow non disponible"
    
    try:
        # Ouvrir l'image
        img = Image.open(input_path)
        original_size = os.path.getsize(input_path)
        original_format = img.format
        
        # Redimensionner si trop large
        if img.width > max_width:
            ratio = max_width / img.width
            new_height = int(img.height * ratio)
            img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
            print(f"   📐 Redimensionné: {img.width}x{img.height}")
        
        # Convertir en RGB si nécessaire (pour JPEG)
        if original_format == 'JPEG' and img.mode in ('RGBA', 'LA', 'P'):
            # Créer un fond blanc pour les images transparentes
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            if img.mode in ('RGBA', 'LA'):
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            else:
                img = img.convert('RGB')
        elif original_format == 'PNG' and img.mode == 'RGBA':
            # Garder la transparence pour PNG
            pass
        else:
            img = img.convert('RGB' if original_format == 'JPEG' else img.mode)
        
        # Sauvegarder avec optimisation
        if output_path is None:
            output_path = input_path
        
        # Options d'optimisation selon le format
        save_kwargs = {}
        if original_format == 'JPEG' or output_path.endswith('.jpg') or output_path.endswith('.jpeg'):
            save_kwargs = {
                'format': 'JPEG',
                'quality': quality,
                'optimize': True,
                'progressive': True
            }
        elif original_format == 'PNG' or output_path.endswith('.png'):
            save_kwargs = {
                'format': 'PNG',
                'optimize': True,
                'compress_level': 9
            }
        
        # Sauvegarder
        img.save(output_path, **save_kwargs)
        
        # Obtenir la nouvelle taille
        new_size = os.path.getsize(output_path)
        reduction = original_size - new_size
        reduction_percent = (reduction / original_size) * 100
        
        return True, {
            'original_size': original_size,
            'new_size': new_size,
            'reduction': reduction,
            'reduction_percent': reduction_percent
        }
        
    except Exception as e:
        return False, str(e)

def main():
    """Fonction principale"""
    print("🖼️  Optimisation automatique des images volumineuses...\n")
    
    if not PILLOW_AVAILABLE:
        print("❌ Pillow n'est pas installé.")
        print("   Installation: pip install Pillow")
        print("\n💡 Alternative: Utilisez TinyPNG (https://tinypng.com/) ou Squoosh (https://squoosh.app/)")
        return
    
    # Images à optimiser
    images_to_optimize = [
        "static/images/cardverify.png",
        "static/images/independent-escort.jpg",
        "static/images/member.jpg",
        "static/images/agency-escort.jpg",
    ]
    
    # Créer un dossier de backup
    backup_dir = Path(f"static/images/backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    backup_dir.mkdir(parents=True, exist_ok=True)
    print(f"📦 Backups seront sauvegardés dans: {backup_dir}\n")
    
    total_original = 0
    total_new = 0
    optimized_count = 0
    
    for img_path in images_to_optimize:
        img_file = Path(img_path)
        
        if not img_file.exists():
            print(f"⚠️  Fichier non trouvé: {img_path}")
            continue
        
        # Obtenir la taille originale
        original_size = img_file.stat().st_size
        original_size_kb = original_size / 1024
        
        if original_size < 100 * 1024:  # < 100 KB
            print(f"✅ {img_path}: {original_size_kb:.1f} KB (déjà optimisé)")
            continue
        
        print(f"📸 Optimisation de: {img_path}")
        print(f"   Taille originale: {original_size_kb:.1f} KB")
        
        # Backup
        backup_path = backup_dir / img_file.name
        import shutil
        shutil.copy2(img_file, backup_path)
        print(f"   💾 Backup créé: {backup_path}")
        
        # Optimiser
        success, result = optimize_image(str(img_file), quality=85, max_width=1920)
        
        if success and isinstance(result, dict):
            new_size_kb = result['new_size'] / 1024
            reduction_kb = result['reduction'] / 1024
            reduction_percent = result['reduction_percent']
            
            print(f"   ✅ Optimisé: {new_size_kb:.1f} KB")
            print(f"   📉 Réduction: {reduction_kb:.1f} KB ({reduction_percent:.1f}%)")
            
            total_original += result['original_size']
            total_new += result['new_size']
            optimized_count += 1
        else:
            print(f"   ❌ Erreur: {result}")
            # Restaurer le backup en cas d'erreur
            shutil.copy2(backup_path, img_file)
            print(f"   🔄 Fichier restauré depuis le backup")
        
        print()
    
    # Résumé final
    print("=" * 80)
    print("📊 RÉSUMÉ DE L'OPTIMISATION")
    print("=" * 80)
    print(f"✅ Images optimisées: {optimized_count}/{len(images_to_optimize)}")
    
    if optimized_count > 0:
        total_reduction = total_original - total_new
        total_reduction_kb = total_reduction / 1024
        total_reduction_percent = (total_reduction / total_original) * 100
        total_original_kb = total_original / 1024
        total_new_kb = total_new / 1024
        
        print(f"📦 Taille totale originale: {total_original_kb:.1f} KB")
        print(f"📦 Taille totale optimisée: {total_new_kb:.1f} KB")
        print(f"📉 Réduction totale: {total_reduction_kb:.1f} KB ({total_reduction_percent:.1f}%)")
    
    print(f"\n💾 Backups sauvegardés dans: {backup_dir}")
    print("\n✅ Optimisation terminée!")

if __name__ == '__main__':
    main()

