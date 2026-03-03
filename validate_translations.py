#!/usr/bin/env python3
"""
🏢 SYSTÈME DE VALIDATION ENTERPRISE
Valide que TOUTES les clés utilisées dans les templates sont traduites
"""
import re
import json
from pathlib import Path
from collections import defaultdict

# Configuration
TEMPLATES_DIR = Path(__file__).parent / 'templates'
TRANSLATIONS_DIR = Path(__file__).parent / 'translations' / 'components'
LANGUAGES = ['en', 'fr', 'ru', 'he', 'ar']

def extract_tm_keys_from_template(template_path):
    """Extrait toutes les clés {% tm "key" "module" %} d'un template"""
    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Pattern pour matcher {% tm "key" "module" "fallback" %}
    pattern = r'{%\s*tm\s+"([^"]+)"\s+"([^"]+)"'
    matches = re.findall(pattern, content)
    
    # Regrouper par module
    keys_by_module = defaultdict(set)
    for key, module in matches:
        # Extraire juste le nom du module (ex: "components/escort_detail" -> "escort_detail")
        module_name = module.split('/')[-1]
        keys_by_module[module_name].add(key)
    
    return keys_by_module

def check_keys_in_json(keys, module_name, language):
    """Vérifie si les clés existent dans le JSON pour une langue"""
    # Chercher dans tous les modules disponibles (Einstein mode)
    missing_keys = set(keys)
    found_keys = {}
    
    for component_dir in TRANSLATIONS_DIR.iterdir():
        if not component_dir.is_dir():
            continue
        
        json_file = component_dir / f'{language}.json'
        if not json_file.exists():
            continue
        
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                translations = json.load(f)
            
            # Vérifier quelles clés manquantes sont dans ce JSON
            for key in list(missing_keys):
                if key in translations:
                    missing_keys.remove(key)
                    found_keys[key] = {
                        'value': translations[key],
                        'module': component_dir.name
                    }
        except Exception as e:
            print(f"⚠️  Erreur lecture {json_file}: {e}")
    
    return found_keys, missing_keys

def generate_missing_translations(template_path, output_report=True):
    """Génère un rapport des traductions manquantes"""
    print("=" * 100)
    print(f"🔍 ANALYSE: {template_path.name}")
    print("=" * 100)
    
    # Extraire les clés du template
    keys_by_module = extract_tm_keys_from_template(template_path)
    
    all_results = {}
    
    for module_name, keys in keys_by_module.items():
        print(f"\n📦 Module: {module_name}")
        print(f"   Total de clés utilisées: {len(keys)}")
        
        module_results = {}
        
        for lang in LANGUAGES:
            found_keys, missing_keys = check_keys_in_json(keys, module_name, lang)
            
            coverage = ((len(keys) - len(missing_keys)) / len(keys) * 100) if keys else 0
            
            status_icon = "✅" if coverage == 100 else "⚠️" if coverage >= 80 else "❌"
            print(f"   {status_icon} {lang.upper()}: {len(keys) - len(missing_keys)}/{len(keys)} ({coverage:.1f}%)")
            
            if missing_keys and output_report:
                print(f"      Manquantes: {', '.join(sorted(missing_keys)[:5])}")
                if len(missing_keys) > 5:
                    print(f"                  ... et {len(missing_keys) - 5} autres")
            
            module_results[lang] = {
                'found': found_keys,
                'missing': missing_keys,
                'coverage': coverage
            }
        
        all_results[module_name] = {
            'keys': keys,
            'results': module_results
        }
    
    return all_results

def generate_json_files(all_results, target_module='escort_detail'):
    """Génère les fichiers JSON manquants avec toutes les clés nécessaires"""
    print("\n" + "=" * 100)
    print(f"🔧 GÉNÉRATION DES FICHIERS JSON POUR {target_module.upper()}")
    print("=" * 100)
    
    if target_module not in all_results:
        print(f"❌ Module {target_module} non trouvé dans les résultats")
        return
    
    module_data = all_results[target_module]
    keys = module_data['keys']
    results = module_data['results']
    
    # Créer le dossier si nécessaire
    target_dir = TRANSLATIONS_DIR / target_module
    target_dir.mkdir(parents=True, exist_ok=True)
    
    for lang in LANGUAGES:
        lang_results = results[lang]
        found_keys = lang_results['found']
        missing_keys = lang_results['missing']
        
        # Construire le JSON complet
        json_data = {}
        
        # Ajouter les clés trouvées avec leur traduction
        for key in sorted(keys):
            if key in found_keys:
                json_data[key] = found_keys[key]['value']
            else:
                # Clé manquante, utiliser la valeur anglaise ou la clé elle-même
                # Mettre en MAJUSCULES pour indiquer que c'est à traduire
                json_data[key] = key.upper().replace('_', ' ')
        
        # Sauvegarder le fichier
        output_file = target_dir / f'{lang}.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
        
        status = "✅" if not missing_keys else "⚠️"
        print(f"{status} {lang.upper()}: {output_file}")
        print(f"   Trouvées: {len(found_keys)}/{len(keys)}")
        print(f"   À traduire: {len(missing_keys)}/{len(keys)}")

def main():
    """Fonction principale"""
    print("=" * 100)
    print("🏢 SYSTÈME DE VALIDATION ENTERPRISE - TRADUCTIONS")
    print("=" * 100)
    print()
    
    # Analyser le template escort_detail
    template_path = TEMPLATES_DIR / 'unicorn' / 'escort_detail.html'
    
    if not template_path.exists():
        print(f"❌ Template non trouvé: {template_path}")
        return
    
    # Générer le rapport
    all_results = generate_missing_translations(template_path)
    
    # Générer les fichiers JSON
    generate_json_files(all_results, 'escort_detail')
    
    print("\n" + "=" * 100)
    print("✅ VALIDATION TERMINÉE")
    print("=" * 100)
    print()
    print("📝 Prochaines étapes:")
    print("   1. Vérifier les fichiers générés dans translations/components/escort_detail/")
    print("   2. Traduire les valeurs en MAJUSCULES (= non traduites)")
    print("   3. Relancer le script pour vérifier que tout est à 100%")
    print()
    print("💡 Les clés trouvées automatiquement (Einstein) sont déjà traduites!")

if __name__ == '__main__':
    main()

