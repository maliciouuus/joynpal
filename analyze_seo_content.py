#!/usr/bin/env python3
"""
Analyse le contenu textuel des pages pour vérifier si Google comprend bien
le sujet et si le système multilingue est bien signalé
"""

import os
import re
from pathlib import Path

TEMPLATES_DIR = Path("templates")

def analyze_page_content(file_path):
    """Analyse le contenu d'une page pour voir si c'est explicite"""
    issues = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
            # Vérifier la présence de mots-clés explicites
            explicit_keywords = [
                'escort', 'escorts', 'escort directory', 'premium escort',
                'verified escort', 'escort service', 'escort profile'
            ]
            
            keyword_count = sum(1 for keyword in explicit_keywords if keyword.lower() in content.lower())
            
            # Compter les mots dans le contenu visible (pas dans les scripts/styles)
            # Extraire le texte entre les balises
            text_content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
            text_content = re.sub(r'<style[^>]*>.*?</style>', '', text_content, flags=re.DOTALL | re.IGNORECASE)
            text_content = re.sub(r'<[^>]+>', ' ', text_content)
            text_content = re.sub(r'\s+', ' ', text_content)
            word_count = len(text_content.split())
            
            # Vérifier la présence de hreflang
            has_hreflang = 'hreflang' in content.lower()
            
            # Vérifier la présence de lang attribute
            has_lang_attr = 'lang=' in content.lower() or 'lang =' in content.lower()
            
            # Vérifier la présence de contenu SEO explicite
            has_seo_section = 'seo-content-section' in content or 'seo_content' in content
            
            if word_count < 200:
                issues.append(f"Contenu trop court ({word_count} mots)")
            
            if keyword_count < 3:
                issues.append(f"Peu de mots-clés explicites ({keyword_count})")
            
            if not has_hreflang and 'base.html' not in str(file_path):
                issues.append("Pas de hreflang tags")
            
            if not has_lang_attr and 'base.html' not in str(file_path):
                issues.append("Pas d'attribut lang")
            
            return {
                'file': str(file_path.relative_to(TEMPLATES_DIR)),
                'word_count': word_count,
                'keyword_count': keyword_count,
                'has_hreflang': has_hreflang,
                'has_lang_attr': has_lang_attr,
                'has_seo_section': has_seo_section,
                'issues': issues
            }
    except Exception as e:
        return {
            'file': str(file_path.relative_to(TEMPLATES_DIR)),
            'error': str(e)
        }

def main():
    print("=" * 70)
    print("🔍 ANALYSE SEO - CONTENU ET MULTILINGUE")
    print("=" * 70)
    print()
    
    important_pages = [
        'index.html',
        'escorts_grid.html',
        'trending_escorts.html',
        'video_gallery.html',
        'unicorn/escort_detail.html',
    ]
    
    results = []
    
    for page in important_pages:
        file_path = TEMPLATES_DIR / page
        if file_path.exists():
            result = analyze_page_content(file_path)
            results.append(result)
    
    # Afficher les résultats
    print("📊 ANALYSE DES PAGES PRINCIPALES:")
    print()
    
    for result in results:
        if 'error' in result:
            print(f"❌ {result['file']}: Erreur - {result['error']}")
            continue
        
        print(f"📄 {result['file']}:")
        print(f"   - Mots: {result['word_count']}")
        print(f"   - Mots-clés explicites: {result['keyword_count']}")
        print(f"   - Section SEO: {'✅' if result['has_seo_section'] else '❌'}")
        print(f"   - Hreflang: {'✅' if result['has_hreflang'] else '❌'}")
        print(f"   - Attribut lang: {'✅' if result['has_lang_attr'] else '❌'}")
        
        if result['issues']:
            print(f"   ⚠️  Problèmes: {', '.join(result['issues'])}")
        print()
    
    # Vérifier le système multilingue
    print("=" * 70)
    print("🌍 VÉRIFICATION DU SYSTÈME MULTILINGUE")
    print("=" * 70)
    print()
    
    base_html = TEMPLATES_DIR / 'base.html'
    if base_html.exists():
        with open(base_html, 'r', encoding='utf-8') as f:
            base_content = f.read()
            
            has_lang = 'lang=' in base_content or 'get_current_language' in base_content
            has_hreflang = 'hreflang' in base_content or 'hreflang_tags' in base_content
            
            print(f"✅ Attribut lang dans base.html: {'Oui' if has_lang else 'Non'}")
            print(f"✅ Hreflang dans base.html: {'Oui' if has_hreflang else 'Non'}")
            print()
            
            if has_lang and has_hreflang:
                print("✅ Le système multilingue est bien signalé à Google !")
            else:
                print("⚠️  Le système multilingue pourrait être mieux signalé")
    
    print()
    print("💡 RECOMMANDATIONS:")
    print("   1. Ajouter du contenu textuel explicite sur chaque page")
    print("   2. Utiliser les mots-clés 'escort', 'escort directory' dans le contenu")
    print("   3. S'assurer que hreflang et lang sont présents partout")
    print()

if __name__ == "__main__":
    main()

