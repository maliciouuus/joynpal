#!/usr/bin/env python3
"""
Script pour détecter automatiquement les problèmes SEO identifiés dans Screaming Frog
"""
import os
import re
from pathlib import Path
from collections import defaultdict
from html.parser import HTMLParser
from urllib.parse import urlparse

class HTMLParserSEO(HTMLParser):
    """Parser HTML pour détecter les problèmes SEO"""
    def __init__(self):
        super().__init__()
        self.h1_count = 0
        self.h1_texts = []
        self.h2_count = 0
        self.h2_texts = []
        self.images = []
        self.links = []
        self.title = None
        self.meta_description = None
        self.current_tag = None
        self.current_attrs = {}
        
    def handle_starttag(self, tag, attrs):
        self.current_tag = tag
        self.current_attrs = dict(attrs)
        
        if tag == 'h1':
            self.h1_count += 1
        elif tag == 'h2':
            self.h2_count += 1
        elif tag == 'img':
            src = self.current_attrs.get('src', '')
            width = self.current_attrs.get('width', '')
            height = self.current_attrs.get('height', '')
            alt = self.current_attrs.get('alt', '')
            self.images.append({
                'src': src,
                'width': width,
                'height': height,
                'alt': alt,
                'has_dimensions': bool(width and height)
            })
        elif tag == 'a':
            href = self.current_attrs.get('href', '')
            target = self.current_attrs.get('target', '')
            rel = self.current_attrs.get('rel', '')
            if href and target == '_blank':
                is_external = bool(urlparse(href).netloc and 
                                 urlparse(href).netloc not in ['fucknroses.com', 'www.fucknroses.com', ''])
                self.links.append({
                    'href': href,
                    'is_external': is_external,
                    'has_noopener': 'noopener' in rel or 'noreferrer' in rel
                })
        elif tag == 'title':
            self.title = ''
        elif tag == 'meta':
            name = self.current_attrs.get('name', '')
            property_attr = self.current_attrs.get('property', '')
            if name == 'description' or property_attr == 'og:description':
                self.meta_description = self.current_attrs.get('content', '')
    
    def handle_data(self, data):
        if self.current_tag == 'h1':
            self.h1_texts.append(data.strip())
        elif self.current_tag == 'h2':
            self.h2_texts.append(data.strip())
        elif self.current_tag == 'title':
            if self.title is not None:
                self.title += data
    
    def handle_endtag(self, tag):
        if tag == 'title':
            self.current_tag = None

def analyze_template_file(file_path):
    """Analyse un fichier template pour détecter les problèmes SEO"""
    issues = {
        'multiple_h1': False,
        'h1_count': 0,
        'h1_texts': [],
        'missing_image_dimensions': [],
        'external_links_no_noopener': [],
        'has_title': False,
        'has_meta_description': False,
        'title': None,
        'meta_description': None,
        'word_count': 0
    }
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parser HTML
        parser = HTMLParserSEO()
        parser.feed(content)
        
        # Détecter les problèmes
        issues['h1_count'] = parser.h1_count
        issues['h1_texts'] = parser.h1_texts
        issues['multiple_h1'] = parser.h1_count > 1
        
        # Images sans dimensions
        for img in parser.images:
            if not img['has_dimensions'] and img['src']:
                issues['missing_image_dimensions'].append(img['src'])
        
        # Liens externes sans noopener
        for link in parser.links:
            if link['is_external'] and not link['has_noopener']:
                issues['external_links_no_noopener'].append(link['href'])
        
        # Title et meta description
        issues['has_title'] = bool(parser.title)
        issues['title'] = parser.title
        issues['has_meta_description'] = bool(parser.meta_description)
        issues['meta_description'] = parser.meta_description
        
        # Compter les mots (contenu visible uniquement)
        # Enlever les balises HTML pour compter les mots
        text_content = re.sub(r'<[^>]+>', ' ', content)
        text_content = re.sub(r'\s+', ' ', text_content)
        issues['word_count'] = len(text_content.split())
        
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse de {file_path}: {e}")
    
    return issues

def detect_seo_issues():
    """Détecte tous les problèmes SEO dans les templates"""
    templates_dir = Path('templates')
    
    results = {
        'multiple_h1': [],
        'missing_image_dimensions': [],
        'external_links_no_noopener': [],
        'titles': {},
        'meta_descriptions': {},
        'low_content_pages': [],
        'pages_without_title': [],
        'pages_without_meta_description': []
    }
    
    print("🔍 Analyse des templates pour détecter les problèmes SEO...\n")
    
    for html_file in templates_dir.rglob('*.html'):
        if 'includes' in str(html_file) or 'email' in str(html_file):
            continue  # Ignorer les includes et emails
        
        issues = analyze_template_file(html_file)
        relative_path = str(html_file.relative_to(templates_dir))
        
        # H1 multiples
        if issues['multiple_h1']:
            results['multiple_h1'].append({
                'file': relative_path,
                'count': issues['h1_count'],
                'texts': issues['h1_texts']
            })
        
        # Images sans dimensions
        if issues['missing_image_dimensions']:
            results['missing_image_dimensions'].extend([
                {'file': relative_path, 'src': src}
                for src in issues['missing_image_dimensions']
            ])
        
        # Liens externes sans noopener
        if issues['external_links_no_noopener']:
            results['external_links_no_noopener'].extend([
                {'file': relative_path, 'href': href}
                for href in issues['external_links_no_noopener']
            ])
        
        # Titles
        if issues['title']:
            title = issues['title'].strip()
            if title not in results['titles']:
                results['titles'][title] = []
            results['titles'][title].append(relative_path)
        else:
            results['pages_without_title'].append(relative_path)
        
        # Meta descriptions
        if issues['meta_description']:
            desc = issues['meta_description'].strip()
            if desc not in results['meta_descriptions']:
                results['meta_descriptions'][desc] = []
            results['meta_descriptions'][desc].append(relative_path)
        else:
            results['pages_without_meta_description'].append(relative_path)
        
        # Pages à faible contenu
        if issues['word_count'] < 200:
            results['low_content_pages'].append({
                'file': relative_path,
                'word_count': issues['word_count']
            })
    
    return results

def print_report(results):
    """Affiche le rapport des problèmes détectés"""
    print("=" * 80)
    print("📊 RAPPORT DE DÉTECTION SEO")
    print("=" * 80)
    
    # H1 multiples
    if results['multiple_h1']:
        print(f"\n❌ H1 MULTIPLES ({len(results['multiple_h1'])} pages):")
        for item in results['multiple_h1']:
            print(f"  • {item['file']}: {item['count']} H1")
            for i, text in enumerate(item['texts'], 1):
                print(f"    H1 #{i}: {text[:60]}...")
    else:
        print("\n✅ Aucun H1 multiple détecté")
    
    # Images sans dimensions
    if results['missing_image_dimensions']:
        print(f"\n⚠️  IMAGES SANS DIMENSIONS ({len(results['missing_image_dimensions'])} images):")
        for item in results['missing_image_dimensions'][:20]:  # Limiter à 20
            print(f"  • {item['file']}: {item['src'][:60]}...")
        if len(results['missing_image_dimensions']) > 20:
            print(f"  ... et {len(results['missing_image_dimensions']) - 20} autres")
    else:
        print("\n✅ Toutes les images ont des dimensions")
    
    # Liens externes sans noopener
    if results['external_links_no_noopener']:
        print(f"\n⚠️  LIENS EXTERNES SANS NOOPENER ({len(results['external_links_no_noopener'])} liens):")
        for item in results['external_links_no_noopener'][:20]:  # Limiter à 20
            print(f"  • {item['file']}: {item['href'][:60]}...")
        if len(results['external_links_no_noopener']) > 20:
            print(f"  ... et {len(results['external_links_no_noopener']) - 20} autres")
    else:
        print("\n✅ Tous les liens externes ont rel='noopener'")
    
    # Titles dupliqués
    duplicate_titles = {k: v for k, v in results['titles'].items() if len(v) > 1}
    if duplicate_titles:
        print(f"\n❌ TITRES DUPLIQUÉS ({len(duplicate_titles)} titres):")
        for title, files in list(duplicate_titles.items())[:10]:  # Limiter à 10
            print(f"  • '{title[:60]}...' ({len(files)} pages)")
            for file in files[:3]:  # Afficher max 3 fichiers
                print(f"    - {file}")
            if len(files) > 3:
                print(f"    ... et {len(files) - 3} autres")
    else:
        print("\n✅ Aucun titre dupliqué détecté")
    
    # Meta descriptions dupliquées
    duplicate_descriptions = {k: v for k, v in results['meta_descriptions'].items() if len(v) > 1}
    if duplicate_descriptions:
        print(f"\n❌ META DESCRIPTIONS DUPLIQUÉES ({len(duplicate_descriptions)} descriptions):")
        for desc, files in list(duplicate_descriptions.items())[:10]:  # Limiter à 10
            print(f"  • '{desc[:60]}...' ({len(files)} pages)")
            for file in files[:3]:  # Afficher max 3 fichiers
                print(f"    - {file}")
            if len(files) > 3:
                print(f"    ... et {len(files) - 3} autres")
    else:
        print("\n✅ Aucune meta description dupliquée détectée")
    
    # Pages sans title
    if results['pages_without_title']:
        print(f"\n⚠️  PAGES SANS TITLE ({len(results['pages_without_title'])} pages):")
        for file in results['pages_without_title'][:10]:
            print(f"  • {file}")
        if len(results['pages_without_title']) > 10:
            print(f"  ... et {len(results['pages_without_title']) - 10} autres")
    else:
        print("\n✅ Toutes les pages ont un title")
    
    # Pages sans meta description
    if results['pages_without_meta_description']:
        print(f"\n⚠️  PAGES SANS META DESCRIPTION ({len(results['pages_without_meta_description'])} pages):")
        for file in results['pages_without_meta_description'][:10]:
            print(f"  • {file}")
        if len(results['pages_without_meta_description']) > 10:
            print(f"  ... et {len(results['pages_without_meta_description']) - 10} autres")
    else:
        print("\n✅ Toutes les pages ont une meta description")
    
    # Pages à faible contenu
    if results['low_content_pages']:
        print(f"\n⚠️  PAGES À FAIBLE CONTENU (< 200 mots) ({len(results['low_content_pages'])} pages):")
        for item in sorted(results['low_content_pages'], key=lambda x: x['word_count'])[:10]:
            print(f"  • {item['file']}: {item['word_count']} mots")
        if len(results['low_content_pages']) > 10:
            print(f"  ... et {len(results['low_content_pages']) - 10} autres")
    else:
        print("\n✅ Toutes les pages ont suffisamment de contenu")
    
    print("\n" + "=" * 80)
    print("✅ Analyse terminée!")
    print("=" * 80)

def main():
    """Fonction principale"""
    results = detect_seo_issues()
    print_report(results)
    
    # Sauvegarder les résultats dans un fichier
    import json
    with open('seo_issues_report.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n💾 Rapport sauvegardé dans: seo_issues_report.json")

if __name__ == '__main__':
    main()

