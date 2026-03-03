#!/usr/bin/env python3
"""
Script pour corriger tous les tests qui utilisent incorrectement Country.objects.create
"""
import os
import re

def fix_country_create(content):
    """Remplace Country.objects.create(code='x', name='X', slug='x') par Country.objects.create(code='x')"""
    # Pattern pour Country.objects.create avec name et slug
    pattern = r"Country\.objects\.create\([^)]*code=['\"]([^'\"]+)['\"][^)]*\)"
    
    def replacement(match):
        code = match.group(1)
        return f"Country.objects.create(code='{code}')"
    
    return re.sub(pattern, replacement, content)

def fix_city_create(content):
    """Remplace City.objects.create avec slug par City.objects.create sans slug"""
    # Pattern pour City.objects.create avec slug
    pattern = r"City\.objects\.create\(([^)]*), slug=['\"][^'\"]+['\"]([^)]*)\)"
    
    def replacement(match):
        before = match.group(1)
        after = match.group(2)
        return f"City.objects.create({before}{after})"
    
    return re.sub(pattern, replacement, content)

def process_file(filepath):
    """Traite un fichier de test"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        content = fix_country_create(content)
        content = fix_city_create(content)
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Fixed: {filepath}")
            return True
        return False
    except Exception as e:
        print(f"❌ Error processing {filepath}: {e}")
        return False

def main():
    """Parcourt tous les fichiers de tests et les corrige"""
    tests_dir = 'main/tests'
    fixed_count = 0
    
    for filename in os.listdir(tests_dir):
        if filename.endswith('.py') and filename.startswith('test_'):
            filepath = os.path.join(tests_dir, filename)
            if process_file(filepath):
                fixed_count += 1
    
    print(f"\n🎯 Total files fixed: {fixed_count}")

if __name__ == '__main__':
    main()

