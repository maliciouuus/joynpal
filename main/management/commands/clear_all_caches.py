"""
🧹 COMMANDE POUR VIDER TOUS LES CACHES
Redis Docker + Cache Django + Cache Python
"""

from django.core.management.base import BaseCommand
from django.core.cache import cache
import subprocess
import os

class Command(BaseCommand):
    help = 'Vide tous les caches (Redis Docker, Django, Python)'
    
    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🧹 Nettoyage de tous les caches...')
        )
        
        # 1. Vider Redis Docker
        try:
            result = subprocess.run(
                ['docker', 'exec', 'fucknroses_redis', 'redis-cli', 'FLUSHALL'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                self.stdout.write(
                    self.style.SUCCESS('✅ Cache Redis Docker vidé')
                )
            else:
                self.stdout.write(
                    self.style.ERROR(f'❌ Erreur Redis Docker: {result.stderr}')
                )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Erreur Redis Docker: {e}')
            )
        
        # 2. Vider cache Django
        try:
            cache.clear()
            self.stdout.write(
                self.style.SUCCESS('✅ Cache Django vidé')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Erreur cache Django: {e}')
            )
        
        # 3. Vider cache Python des template tags
        try:
            from main.templatetags.modular_json_translation import ModularTranslationSystem
            ModularTranslationSystem._loaded_modules.clear()
            self.stdout.write(
                self.style.SUCCESS('✅ Cache Python template tags vidé')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Erreur cache Python: {e}')
            )
        
        # 4. Supprimer les fichiers __pycache__
        try:
            pycache_dirs = []
            for root, dirs, files in os.walk('.'):
                if '__pycache__' in dirs:
                    pycache_dirs.append(os.path.join(root, '__pycache__'))
            
            for pycache_dir in pycache_dirs:
                subprocess.run(['rm', '-rf', pycache_dir], check=True)
            
            if pycache_dirs:
                self.stdout.write(
                    self.style.SUCCESS(f'✅ {len(pycache_dirs)} dossiers __pycache__ supprimés')
                )
        except Exception as e:
            self.stdout.write(
                self.style.WARNING(f'⚠️ Erreur suppression __pycache__: {e}')
            )
        
        # 5. Tester le rechargement
        try:
            from main.templatetags.modular_json_translation import modular_translator
            translations = modular_translator.load_module('components/header', 'ru')
            
            test_keys = ['girls', 'boys', 'trans', 'pornstars', 'webcam']
            all_translated = True
            
            for key in test_keys:
                value = translations.get(key, 'MISSING')
                if value in ['MISSING', key.upper()]:
                    all_translated = False
                    self.stdout.write(f'⚠️ {key}: {value}')
                else:
                    self.stdout.write(f'✅ {key}: {value}')
            
            if all_translated:
                self.stdout.write(
                    self.style.SUCCESS('🎉 Toutes les traductions russes sont correctes!')
                )
            else:
                self.stdout.write(
                    self.style.WARNING('⚠️ Certaines traductions manquent encore')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Erreur test traductions: {e}')
            )
        
        self.stdout.write(
            self.style.SUCCESS('\n🎉 Nettoyage terminé! Redémarrez le serveur Django.')
        ) 