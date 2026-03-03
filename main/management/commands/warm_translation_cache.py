"""
🔥 PRE-WARM TRANSLATION CACHE
Charge toutes les traductions dans Redis au démarrage du serveur
Pour éviter les "cold starts" et avoir une performance maximale dès le début
"""
from django.core.management.base import BaseCommand
from django.conf import settings
from pathlib import Path
import json


class Command(BaseCommand):
    help = 'Pre-warm le cache Redis avec toutes les traductions'

    def handle(self, *args, **options):
        self.stdout.write("=" * 80)
        self.stdout.write("🔥 PRE-WARMING TRANSLATION CACHE")
        self.stdout.write("=" * 80)
        self.stdout.write("")
        
        from main.templatetags.modular_json_translation import modular_translator
        
        # Charger toutes les traductions
        translations_dir = Path(settings.BASE_DIR) / 'translations' / 'components'
        modules_loaded = 0
        keys_loaded = 0
        
        languages = ['en', 'fr', 'ru', 'he', 'ar']
        
        for component_dir in translations_dir.iterdir():
            if not component_dir.is_dir():
                continue
            
            module_name = f"components/{component_dir.name}"
            
            for lang in languages:
                json_file = component_dir / f'{lang}.json'
                if json_file.exists():
                    # Charger le module dans le cache
                    translations = modular_translator.load_module(module_name, lang)
                    
                    if translations:
                        modules_loaded += 1
                        keys_loaded += len(translations)
                        
                        self.stdout.write(
                            f"✅ {lang.upper():5} | {module_name:30} | {len(translations):4} clés"
                        )
        
        self.stdout.write("")
        self.stdout.write("=" * 80)
        self.stdout.write(self.style.SUCCESS(f"✅ Cache pré-chargé : {modules_loaded} modules, {keys_loaded} clés"))
        self.stdout.write("=" * 80)
        self.stdout.write("")
        self.stdout.write("💡 Avantages du pre-warming:")
        self.stdout.write("   - Pas de 'cold start' sur les premières requests")
        self.stdout.write("   - Performance maximale dès le démarrage")
        self.stdout.write("   - Toutes les traductions en cache Redis")

