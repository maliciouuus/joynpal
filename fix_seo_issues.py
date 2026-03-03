#!/usr/bin/env python3
"""
Script pour corriger automatiquement les problèmes SEO identifiés dans Screaming Frog
"""
import os
import re
from pathlib import Path

def fix_target_blank_links(file_path):
    """Ajoute rel='noopener' aux liens target='_blank' qui n'en ont pas"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Pattern pour trouver target="_blank" sans rel="noopener" ou rel="noreferrer"
        # Cas 1: target="_blank" suivi de > ou d'un autre attribut (mais pas rel="noopener")
        patterns = [
            # target="_blank" suivi directement de > ou d'espaces puis >
            (r'target="_blank"(\s+)(?!.*rel=)(?=[^>]*>)', r'target="_blank"\1rel="noopener" '),
            # target="_blank" suivi d'un autre attribut (mais pas rel)
            (r'target="_blank"(\s+)(?![^>]*rel=)(?=[^>]*class=)', r'target="_blank"\1rel="noopener" '),
        ]
        
        # Solution plus simple : remplacer target="_blank" par target="_blank" rel="noopener" 
        # seulement si rel="noopener" ou rel="noreferrer" n'est pas déjà présent
        def replace_target_blank(match):
            full_match = match.group(0)
            # Si rel="noopener" ou rel="noreferrer" est déjà présent, ne rien faire
            if 'rel="noopener' in full_match or "rel='noopener" in full_match or \
               'rel="noreferrer' in full_match or "rel='noreferrer" in full_match:
                return full_match
            # Sinon, ajouter rel="noopener"
            if '>' in full_match:
                # target="_blank" suivi directement de >
                return full_match.replace('target="_blank"', 'target="_blank" rel="noopener"')
            else:
                # target="_blank" suivi d'autres attributs
                return full_match.replace('target="_blank"', 'target="_blank" rel="noopener"')
        
        # Pattern pour trouver tous les target="_blank"
        content = re.sub(
            r'target="_blank"([^>]*)>',
            lambda m: replace_target_blank(m) if 'rel="noopener' not in m.group(0) and "rel='noopener" not in m.group(0) and 'rel="noreferrer' not in m.group(0) and "rel='noreferrer" not in m.group(0) else m.group(0),
            content
        )
        
        # Correction plus simple : remplacer target="_blank" suivi de > ou d'espaces
        # mais seulement si rel="noopener" n'est pas déjà présent
        def fix_line(line):
            if 'target="_blank"' in line and 'rel="noopener' not in line and "rel='noopener" not in line and 'rel="noreferrer' not in line and "rel='noreferrer" not in line:
                # Si target="_blank" est suivi directement de >, ajouter rel="noopener" avant
                if 'target="_blank">' in line:
                    line = line.replace('target="_blank">', 'target="_blank" rel="noopener">')
                # Si target="_blank" est suivi d'espaces puis >, ajouter rel="noopener"
                elif re.search(r'target="_blank"\s+>', line):
                    line = re.sub(r'target="_blank"(\s+)>', r'target="_blank"\1rel="noopener">', line)
                # Si target="_blank" est suivi d'autres attributs (comme class=), ajouter rel="noopener"
                elif re.search(r'target="_blank"(\s+)(?!rel=)', line):
                    line = re.sub(r'target="_blank"(\s+)(?![^>]*rel=)', r'target="_blank"\1rel="noopener" ', line, count=1)
            return line
        
        lines = content.split('\n')
        fixed_lines = [fix_line(line) for line in lines]
        new_content = '\n'.join(fixed_lines)
        
        if new_content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True
        return False
    except Exception as e:
        print(f"Erreur lors du traitement de {file_path}: {e}")
        return False

def main():
    """Corrige tous les fichiers templates"""
    templates_dir = Path('templates')
    fixed_count = 0
    
    # Parcourir tous les fichiers HTML
    for html_file in templates_dir.rglob('*.html'):
        if fix_target_blank_links(html_file):
            print(f"✅ Corrigé: {html_file}")
            fixed_count += 1
    
    print(f"\n🎉 {fixed_count} fichiers corrigés!")

if __name__ == '__main__':
    main()

