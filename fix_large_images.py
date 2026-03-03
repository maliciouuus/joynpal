#!/usr/bin/env python3
"""
Script pour identifier et optimiser les images > 100 Ko
"""
import os
from pathlib import Path
import re

def find_large_images():
    """Trouve les images volumineuses dans les templates et static"""
    large_images = []
    
    # Chercher dans static/
    static_dir = Path('static')
    if static_dir.exists():
        for img_file in static_dir.rglob('*.{jpg,jpeg,png,gif,webp}'):
            try:
                size = img_file.stat().st_size
                if size > 100 * 1024:  # > 100 Ko
                    large_images.append({
                        'path': str(img_file),
                        'size_kb': round(size / 1024, 2),
                        'type': 'static'
                    })
            except Exception as e:
                print(f"⚠️  Erreur: {img_file}: {e}")
    
    # Chercher dans media/ (si accessible)
    media_dir = Path('media')
    if media_dir.exists():
        for img_file in media_dir.rglob('*.{jpg,jpeg,png,gif,webp}'):
            try:
                size = img_file.stat().st_size
                if size > 100 * 1024:  # > 100 Ko
                    large_images.append({
                        'path': str(img_file),
                        'size_kb': round(size / 1024, 2),
                        'type': 'media'
                    })
            except Exception as e:
                pass  # Ignorer les erreurs de permissions
    
    # Chercher les références d'images externes dans les templates
    templates_dir = Path('templates')
    external_large_images = []
    
    for html_file in templates_dir.rglob('*.html'):
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Chercher les URLs d'images externes
            img_patterns = [
                r'src=["\'](https?://[^"\']+\.(jpg|jpeg|png|gif|webp))["\']',
                r'url\(["\']?(https?://[^"\']+\.(jpg|jpeg|png|gif|webp))["\']?\)',
            ]
            
            for pattern in img_patterns:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    img_url = match.group(1)
                    external_large_images.append({
                        'file': str(html_file.relative_to(templates_dir)),
                        'url': img_url,
                        'line': content[:match.start()].count('\n') + 1
                    })
        except Exception as e:
            pass
    
    return large_images, external_large_images

def generate_optimization_report(large_images, external_images):
    """Génère un rapport d'optimisation"""
    print("=" * 80)
    print("📊 RAPPORT D'OPTIMISATION DES IMAGES")
    print("=" * 80)
    
    print(f"\n🖼️  IMAGES STATIQUES/MEDIA > 100 Ko: {len(large_images)}")
    if large_images:
        print("\n   Top 10 images les plus volumineuses:")
        sorted_images = sorted(large_images, key=lambda x: x['size_kb'], reverse=True)[:10]
        for img in sorted_images:
            print(f"   • {img['path']}: {img['size_kb']} Ko")
    
    print(f"\n🌐 IMAGES EXTERNES RÉFÉRENCÉES: {len(external_images)}")
    if external_images:
        print("\n   Images externes trouvées dans les templates:")
        for img in external_images[:10]:
            print(f"   • {img['file']} (ligne {img['line']}): {img['url']}")
    
    print("\n" + "=" * 80)
    print("💡 RECOMMANDATIONS:")
    print("=" * 80)
    print("""
1. OPTIMISER LES IMAGES STATIQUES:
   - Utiliser des outils comme ImageOptim, TinyPNG, ou Squoosh
   - Convertir en WebP pour une meilleure compression
   - Utiliser des images responsive avec srcset
   - Lazy loading pour les images hors écran

2. OPTIMISER LES IMAGES MEDIA:
   - Implémenter une compression automatique lors de l'upload
   - Générer des thumbnails de différentes tailles
   - Utiliser un CDN pour servir les images

3. IMAGES EXTERNES:
   - Télécharger et optimiser les images externes
   - Les héberger localement pour un meilleur contrôle
   - Utiliser lazy loading

4. FORMATS MODERNES:
   - Utiliser WebP avec fallback PNG/JPG
   - Utiliser AVIF pour les navigateurs supportés
   - Implémenter picture/source pour différents formats
    """)
    
    # Sauvegarder le rapport
    import json
    report = {
        'large_images': large_images[:20],  # Limiter à 20
        'external_images': external_images[:20],
        'total_large_images': len(large_images),
        'total_external_images': len(external_images)
    }
    
    with open('large_images_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print("💾 Rapport sauvegardé dans: large_images_report.json")

def main():
    """Fonction principale"""
    print("🔍 Recherche des images volumineuses...\n")
    
    large_images, external_images = find_large_images()
    generate_optimization_report(large_images, external_images)

if __name__ == '__main__':
    main()

