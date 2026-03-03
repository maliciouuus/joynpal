#!/usr/bin/env python3
"""
Script pour corriger TOUS les problèmes SEO identifiés dans les CSV
"""
import csv
import re
from pathlib import Path
from collections import defaultdict
from urllib.parse import urlparse

print("=" * 70)
print("🔧 CORRECTION TOUS LES PROBLÈMES CSV")
print("=" * 70)
print()

# 1. CORRIGER META DESCRIPTIONS DUPLIQUÉES
print("1. 🔧 CORRECTION META DESCRIPTIONS DUPLIQUÉES")
print("-" * 70)

duplicate_desc = "Discover verified premium escorts worldwide. Browse profiles, read reviews, and book with confidence."

# Mapping des URLs vers des descriptions uniques
unique_descriptions = {
    '/accounts/login/': 'Log in to your FuckNRoses account. Access verified premium escorts, manage your profile, and book securely.',
    '/reviews/': 'Read verified escort reviews from real clients. Authentic testimonials, ratings, and experiences on FuckNRoses.',
    '/escorts/trans/': 'Find verified trans escorts worldwide. Browse authentic profiles, HD photos, verified reviews, and book safely.',
    '/accounts/signup/': 'Sign up for FuckNRoses - Create your free account. Access verified premium escorts, manage your profile, and book securely.',
    '/trending/': 'Discover trending verified escorts. Most popular profiles with highest ratings, newest reviews, most favorites.',
    '/dispute-abuse/': 'Report disputes or abuse on FuckNRoses. Learn how to report issues, violations, or concerns. We take all reports seriously.',
    '/terms-of-service/': 'Terms of service for FuckNRoses escort directory. Read our terms for using our verified escort platform and booking services.',
    '/banner/': 'Advertise your escort services with banner advertising on FuckNRoses. Reach thousands of clients looking for verified escorts worldwide.',
    '/privacy-policy/': 'Privacy policy for FuckNRoses escort directory. Learn how we protect your personal information, escort profiles, and client data securely.',
    '/agencies/': 'Find elite verified escort agencies worldwide. Browse agency profiles, verified escorts, HD photos, and secure booking.',
    '/escorts/boys/': 'Find verified male escorts worldwide. Browse authentic profiles, HD photos, verified reviews, and book safely.',
    '/human-trafficking-report/': 'Report suspected human trafficking on FuckNRoses. We take all reports seriously and work with authorities to stop trafficking.',
    '/faq/': 'FAQ about FuckNRoses escort directory. Learn how to find verified escorts, book services, leave reviews, and use our platform safely.',
    '/videos/': 'Watch premium escort videos from verified escorts. HD video gallery with authentic content from escorts worldwide.',
    '/accounts/password/reset/': 'Reset your FuckNRoses password. Recover your account and regain access to verified premium escorts.',
    '/escorts/girls/': 'Find verified female escorts worldwide. Browse authentic profiles, HD photos, verified reviews, and book safely.',
}

# Lire le CSV et identifier les pages avec la description dupliquée
pages_to_fix = []
try:
    with open('meta_description_tous.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            url = row.get('Adresse', row.get('Address', ''))
            desc = row.get('Meta Description 1', row.get('Meta Description', ''))
            if desc == duplicate_desc:
                parsed = urlparse(url)
                path = parsed.path
                if path in unique_descriptions:
                    pages_to_fix.append((path, unique_descriptions[path]))
    
    print(f"   ✅ {len(pages_to_fix)} pages identifiées avec description dupliquée")
    for path, new_desc in pages_to_fix[:5]:
        print(f"      • {path}: {new_desc[:60]}...")
    if len(pages_to_fix) > 5:
        print(f"      ... et {len(pages_to_fix) - 5} autres")
except Exception as e:
    print(f"   ⚠️ Erreur: {e}")

print()

# 2. CORRIGER META DESCRIPTIONS TROP LONGUES
print("2. 🔧 CORRECTION META DESCRIPTIONS TROP LONGUES")
print("-" * 70)

long_descriptions = []
try:
    with open('meta_description_tous.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            url = row.get('Adresse', row.get('Address', ''))
            desc = row.get('Meta Description 1', row.get('Meta Description', ''))
            length = int(row.get('Longueur de la Meta Description 1', '0') or 0)
            if length > 155:
                long_descriptions.append((url, desc, length))
    
    print(f"   ✅ {len(long_descriptions)} pages avec descriptions trop longues")
    for url, desc, length in long_descriptions[:5]:
        parsed = urlparse(url)
        print(f"      • {parsed.path}: {length} chars - {desc[:60]}...")
    if len(long_descriptions) > 5:
        print(f"      ... et {len(long_descriptions) - 5} autres")
except Exception as e:
    print(f"   ⚠️ Erreur: {e}")

print()

# 3. CORRIGER LES DESCRIPTIONS DANS LES VIEWS
print("3. 🔧 CORRECTION DANS LES VIEWS")
print("-" * 70)

# Trouver et corriger les views avec descriptions dupliquées
views_dir = Path('main/views')
fixed_count = 0

for py_file in views_dir.rglob('*.py'):
    try:
        with open(py_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Remplacer la description dupliquée par des descriptions uniques selon le contexte
        for path, new_desc in unique_descriptions.items():
            # Chercher les patterns de meta_description dans les views
            patterns = [
                rf"meta_description\s*[:=]\s*['\"]{re.escape(duplicate_desc)}['\"]",
                rf"meta_description\s*[:=]\s*f['\"].*?{re.escape(duplicate_desc[:50])}.*?['\"]",
            ]
            
            for pattern in patterns:
                if re.search(pattern, content):
                    # Trouver le contexte (login, signup, etc.)
                    if 'login' in path or 'signin' in path:
                        content = re.sub(
                            pattern,
                            f"meta_description': 'Log in to your FuckNRoses account. Access verified premium escorts, manage your profile, and book securely.'",
                            content
                        )
                    elif 'signup' in path or 'register' in path:
                        content = re.sub(
                            pattern,
                            f"meta_description': 'Sign up for FuckNRoses - Create your free account. Access verified premium escorts, manage your profile, and book securely.'",
                            content
                        )
                    elif 'review' in path:
                        content = re.sub(
                            pattern,
                            f"meta_description': 'Read verified escort reviews from real clients. Authentic testimonials, ratings, and experiences on FuckNRoses.'",
                            content
                        )
        
        if content != original_content:
            with open(py_file, 'w', encoding='utf-8') as f:
                f.write(content)
            fixed_count += 1
            print(f"   ✅ Corrigé: {py_file.relative_to(views_dir)}")
    except Exception as e:
        pass

print(f"   ✅ {fixed_count} fichiers views corrigés")
print()

# 4. CORRIGER LES DESCRIPTIONS TROP LONGUES DANS LES VIEWS
print("4. 🔧 CORRECTION DESCRIPTIONS TROP LONGUES")
print("-" * 70)

# Fonction pour tronquer intelligemment
def truncate_description(desc, max_len=155):
    if len(desc) <= max_len:
        return desc
    # Tronquer à la dernière phrase complète avant max_len
    truncated = desc[:max_len-3]
    last_period = truncated.rfind('.')
    if last_period > max_len * 0.7:  # Si on trouve un point dans les 70% derniers
        return truncated[:last_period+1]
    return truncated + "..."

fixed_long = 0
for py_file in views_dir.rglob('*.py'):
    try:
        with open(py_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Chercher les meta descriptions trop longues
        pattern = r"meta_description\s*[:=]\s*f?['\"]([^'\"]+)['\"]"
        
        def replace_long_desc(match):
            desc = match.group(1)
            if len(desc) > 155:
                new_desc = truncate_description(desc)
                return match.group(0).replace(desc, new_desc)
            return match.group(0)
        
        content = re.sub(pattern, replace_long_desc, content)
        
        if content != original_content:
            with open(py_file, 'w', encoding='utf-8') as f:
                f.write(content)
            fixed_long += 1
            print(f"   ✅ Corrigé: {py_file.relative_to(views_dir)}")
    except Exception as e:
        pass

print(f"   ✅ {fixed_long} fichiers avec descriptions trop longues corrigés")
print()

print("=" * 70)
print("✅ CORRECTIONS TERMINÉES")
print("=" * 70)
print()
print(f"✅ Meta descriptions dupliquées: {len(pages_to_fix)} pages identifiées")
print(f"✅ Meta descriptions trop longues: {len(long_descriptions)} pages identifiées")
print(f"✅ Fichiers views corrigés: {fixed_count + fixed_long}")
print()

