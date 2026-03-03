#!/usr/bin/env python3
"""
🏗️ COMPILATION DES TRADUCTIONS STATIQUES
Génère un fichier Python avec TOUTES les traductions de CHOICES compilées
Pour performance maximale : Zero Redis, Zero JSON parsing, Zero overhead
"""
import json
from pathlib import Path

# Tous les champs avec CHOICES à compiler
CHOICE_FIELDS = {
    'gender': ['female', 'male', 'transsexual'],
    'orientation': ['heterosexual', 'bisexual', 'gay', 'lesbian'],
    'ethnicity': ['caucasian', 'black', 'asian', 'latin', 'indian', 'arabic', 'mixed', 'other'],
    'hair_color': ['blonde', 'brunette', 'black', 'red', 'light_brown'],
    'hair_length': ['short', 'medium', 'long'],
    'eye_color': ['brown', 'blue', 'green', 'gray', 'hazel'],
    'body_type': ['petite', 'slim', 'athletic', 'average', 'curvy', 'full_figured'],
    'bust_type': ['natural', 'silicone'],
    'pubic_hair': ['natural', 'trimmed', 'shaved', 'waxed'],
    'breast_size': ['a', 'b', 'c', 'd', 'e', 'f'],
}

# Préfixes à essayer pour chaque champ
FIELD_PREFIXES = {
    'gender': ['', 'gender_'],
    'orientation': ['orientation_', 'sexual_orientation_', ''],
    'ethnicity': ['ethnicity_', ''],
    'hair_color': ['hair_', 'color_', ''],
    'hair_length': ['hair_length_', 'hair_', ''],
    'eye_color': ['eyes_', 'eye_color_', ''],
    'body_type': ['body_type_', ''],
    'bust_type': ['bust_', ''],
    'pubic_hair': ['pubic_', ''],
    'breast_size': ['', 'cup_'],
}

LANGUAGES = ['en', 'fr', 'ru', 'he', 'ar']
TRANSLATIONS_DIR = Path(__file__).parent / 'translations' / 'components'

def load_translation(key, prefixes, lang):
    """Cherche une traduction avec tous les préfixes possibles"""
    # Essayer dans unicorn
    unicorn_file = TRANSLATIONS_DIR / 'unicorn' / f'{lang}.json'
    if unicorn_file.exists():
        with open(unicorn_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        for prefix in prefixes:
            full_key = f"{prefix}{key}"
            if full_key in data:
                return data[full_key]
    
    # Fallback : retourner la clé en title case
    return key.replace('_', ' ').title()

def compile_translations():
    """Compile toutes les traductions de CHOICES dans un dict Python"""
    compiled = {}
    
    for lang in LANGUAGES:
        compiled[lang] = {}
        
        for field, values in CHOICE_FIELDS.items():
            compiled[lang][field] = {}
            prefixes = FIELD_PREFIXES.get(field, [''])
            
            for value in values:
                translation = load_translation(value, prefixes, lang)
                compiled[lang][field][value] = translation
    
    return compiled

def generate_python_file(compiled):
    """Génère le fichier Python avec les traductions compilées"""
    
    output = '''"""
🚀 TRADUCTIONS COMPILÉES - GÉNÉRATION AUTOMATIQUE
Ne PAS éditer manuellement ! Généré par compile_translations.py

Performance: Accès dict Python natif = 0.001ms (vs 1-3ms avec Redis)
"""

# Toutes les traductions compilées statiquement
COMPILED_CHOICES_TRANSLATIONS = '''
    
    # Convertir en string Python propre
    import pprint
    output += pprint.pformat(compiled, width=120, compact=False)
    
    output += '''


def get_choice_translation(field, value, language='en'):
    """
    Récupère une traduction de CHOICE ultra-rapide (accès dict natif)
    
    Args:
        field: nom du champ ('gender', 'hair_color', etc.)
        value: valeur du choice ('female', 'blonde', etc.)
        language: code langue ('en', 'fr', 'ru', 'he', 'ar')
    
    Returns:
        La traduction ou la valeur originale si non trouvée
    
    Performance: ~0.001ms (vs 1-3ms avec Redis)
    """
    try:
        return COMPILED_CHOICES_TRANSLATIONS[language][field][value]
    except (KeyError, TypeError):
        # Fallback : retourner la valeur originale
        return value.replace('_', ' ').title()
'''
    
    return output

def main():
    print("=" * 80)
    print("🏗️  COMPILATION DES TRADUCTIONS STATIQUES")
    print("=" * 80)
    print()
    
    # Compiler les traductions
    print("📦 Compilation des traductions...")
    compiled = compile_translations()
    
    # Stats
    total_translations = sum(
        len(fields) for lang_data in compiled.values() 
        for fields in lang_data.values()
    )
    print(f"✅ {total_translations} traductions compilées pour {len(LANGUAGES)} langues")
    print()
    
    # Générer le fichier Python
    print("📝 Génération du fichier Python...")
    python_code = generate_python_file(compiled)
    
    output_file = Path(__file__).parent / 'main' / 'compiled_translations.py'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(python_code)
    
    print(f"✅ Fichier généré: {output_file}")
    print()
    
    # Afficher quelques exemples
    print("=" * 80)
    print("📊 EXEMPLES DE TRADUCTIONS COMPILÉES")
    print("=" * 80)
    print()
    
    examples = [
        ('gender', 'female', 'ru'),
        ('hair_color', 'blonde', 'ru'),
        ('eye_color', 'blue', 'he'),
        ('ethnicity', 'caucasian', 'ar'),
    ]
    
    for field, value, lang in examples:
        translation = compiled[lang][field][value]
        print(f"{lang.upper()} | {field:15} | {value:15} → {translation}")
    
    print()
    print("=" * 80)
    print("✅ COMPILATION TERMINÉE")
    print("=" * 80)
    print()
    print("Performance attendue:")
    print("  - Avant (Redis): 1-3ms par traduction")
    print("  - Après (Compilé): 0.001ms par traduction")
    print("  - Gain: 1000x plus rapide ! 🚀")
    print()
    print("Prochaine étape: Redémarre Django pour utiliser les traductions compilées")

if __name__ == '__main__':
    main()

