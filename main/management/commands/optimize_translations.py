"""
🚀 COMMANDE D'OPTIMISATION DES TRADUCTIONS ENTERPRISE
Pour startup 10M$ - Performance et monitoring avancés
"""

from django.core.management.base import BaseCommand
from django.conf import settings
import json
import redis
from pathlib import Path
import time
import statistics

class Command(BaseCommand):
    help = 'Optimise et teste le système de traduction Enterprise'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--benchmark',
            action='store_true',
            help='Effectuer un benchmark de performance'
        )
        parser.add_argument(
            '--warm-cache',
            action='store_true',
            help='Pré-charger le cache Redis'
        )
        parser.add_argument(
            '--analyze',
            action='store_true',
            help='Analyser les performances du système'
        )
        parser.add_argument(
            '--optimize',
            action='store_true',
            help='Optimiser les fichiers de traduction'
        )
    
    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🚀 Optimisation du système de traduction Enterprise')
        )
        
        if options['benchmark']:
            self.benchmark_performance()
        
        if options['warm_cache']:
            self.warm_cache()
        
        if options['analyze']:
            self.analyze_performance()
        
        if options['optimize']:
            self.optimize_translations()
        
        # Test final
        self.test_system()
    
    def benchmark_performance(self):
        """Benchmark de performance du système"""
        self.stdout.write('📊 Benchmark de performance...')
        
        from main.templatetags.modular_json_translation import modular_translator
        
        # Test de charge
        test_cases = [
            ('fr', 'home', 'components/header'),
            ('en', 'home', 'components/header'),
            ('ru', 'home', 'components/header'),
            ('fr', 'privacy_policy', 'components/footer'),
            ('en', 'privacy_policy', 'components/footer'),
        ]
        
        times = []
        for lang, key, module in test_cases:
            start_time = time.time()
            result = modular_translator.get_translation(key, module, lang)
            end_time = time.time()
            
            response_time = (end_time - start_time) * 1000
            times.append(response_time)
            
            self.stdout.write(f'  {lang}:{module}:{key} = {result} ({response_time:.2f}ms)')
        
        # Statistiques
        avg_time = statistics.mean(times)
        min_time = min(times)
        max_time = max(times)
        
        self.stdout.write(f'📈 Performance:')
        self.stdout.write(f'  Moyenne: {avg_time:.2f}ms')
        self.stdout.write(f'  Min: {min_time:.2f}ms')
        self.stdout.write(f'  Max: {max_time:.2f}ms')
        
        # Métriques du système
        metrics = modular_translator.get_performance_metrics()
        cache_hit_rate = (metrics['cache_hits'] / max(metrics['total_requests'], 1)) * 100
        
        self.stdout.write(f'🎯 Métriques système:')
        self.stdout.write(f'  Requêtes totales: {metrics["total_requests"]}')
        self.stdout.write(f'  Cache hits: {metrics["cache_hits"]}')
        self.stdout.write(f'  Cache miss: {metrics["cache_misses"]}')
        self.stdout.write(f'  Taux de cache: {cache_hit_rate:.1f}%')
    
    def warm_cache(self):
        """Pré-charger le cache Redis"""
        self.stdout.write('�� Pré-chargement du cache Redis...')
        
        from main.templatetags.modular_json_translation import modular_translator
        
        # Charger tous les modules pour toutes les langues
        modules = ['components/header', 'components/footer']
        languages = ['en', 'fr', 'es', 'de', 'it', 'ru', 'he']
        
        total_loaded = 0
        for module in modules:
            for lang in languages:
                try:
                    translations = modular_translator.load_module(module, lang)
                    count = len(translations)
                    total_loaded += count
                    self.stdout.write(f'  ✅ {module}/{lang}: {count} traductions')
                except Exception as e:
                    self.stdout.write(f'  ❌ {module}/{lang}: Erreur - {e}')
        
        self.stdout.write(f'🎉 Cache pré-chargé: {total_loaded} traductions')
    
    def analyze_performance(self):
        """Analyser les performances du système"""
        self.stdout.write('🔍 Analyse des performances...')
        
        # Vérifier Redis
        try:
            redis_config = {
                'host': getattr(settings, 'REDIS_HOST', 'localhost'),
                'port': getattr(settings, 'REDIS_PORT', 6379),
                'db': getattr(settings, 'REDIS_TRANSLATION_DB', 2),
                'decode_responses': True,
            }
            
            redis_password = getattr(settings, 'REDIS_PASSWORD', '')
            if redis_password and redis_password != 'fucknroses_redis_2025':
                redis_config['password'] = redis_password
            
            redis_client = redis.Redis(**redis_config)
            info = redis_client.info()
            
            self.stdout.write('📊 Redis Status:')
            self.stdout.write(f'  Version: {info.get("redis_version", "N/A")}')
            self.stdout.write(f'  Mémoire utilisée: {info.get("used_memory_human", "N/A")}')
            self.stdout.write(f'  Clés: {info.get("db2", {}).get("keys", 0)}')
            self.stdout.write(f'  Expires: {info.get("db2", {}).get("expires", 0)}')
            
        except Exception as e:
            self.stdout.write(f'❌ Redis non disponible: {e}')
        
        # Analyser les fichiers de traduction
        translations_dir = Path(settings.BASE_DIR) / 'translations'
        total_files = 0
        total_translations = 0
        
        for component_dir in translations_dir.glob('components/*'):
            for lang_file in component_dir.glob('*.json'):
                total_files += 1
                try:
                    with open(lang_file, 'r', encoding='utf-8') as f:
                        translations = json.load(f)
                        total_translations += len(translations)
                except Exception as e:
                    self.stdout.write(f'❌ Erreur lecture {lang_file}: {e}')
        
        self.stdout.write('📁 Fichiers de traduction:')
        self.stdout.write(f'  Fichiers: {total_files}')
        self.stdout.write(f'  Traductions totales: {total_translations}')
    
    def optimize_translations(self):
        """Optimiser les fichiers de traduction"""
        self.stdout.write('⚡ Optimisation des traductions...')
        
        translations_dir = Path(settings.BASE_DIR) / 'translations'
        
        # Vérifier la cohérence des traductions
        components = {}
        for component_dir in translations_dir.glob('components/*'):
            component_name = component_dir.name
            components[component_name] = {}
            
            for lang_file in component_dir.glob('*.json'):
                lang = lang_file.stem
                try:
                    with open(lang_file, 'r', encoding='utf-8') as f:
                        translations = json.load(f)
                        components[component_name][lang] = set(translations.keys())
                except Exception as e:
                    self.stdout.write(f'❌ Erreur {lang_file}: {e}')
        
        # Détecter les incohérences
        for component, langs in components.items():
            if len(langs) > 1:
                # Trouver les clés communes
                all_keys = set()
                for lang_keys in langs.values():
                    all_keys.update(lang_keys)
                
                # Vérifier les clés manquantes
                for lang, keys in langs.items():
                    missing = all_keys - keys
                    if missing:
                        self.stdout.write(f'⚠️ {component}/{lang}: {len(missing)} clés manquantes')
                        for key in sorted(missing):
                            self.stdout.write(f'    - {key}')
    
    def test_system(self):
        """Test final du système"""
        self.stdout.write('🧪 Test final du système...')
        
        from main.templatetags.modular_json_translation import modular_translator
        
        # Test de normalisation des langues
        test_languages = ['en-us', 'fr-FR', 'es-ES', 'ru-RU', 'invalid']
        for lang in test_languages:
            normalized = modular_translator.normalize_language_code(lang)
            self.stdout.write(f'  {lang} -> {normalized}')
        
        # Test de traduction
        test_cases = [
            ('ru', 'home', 'components/header', 'Главная'),
            ('fr', 'privacy_policy', 'components/footer', 'Politique de confidentialité'),
            ('en', 'home', 'components/header', 'Home'),
        ]
        
        success_count = 0
        for lang, key, module, expected in test_cases:
            result = modular_translator.get_translation(key, module, lang)
            if result == expected:
                self.stdout.write(f'  ✅ {lang}:{module}:{key} = {result}')
                success_count += 1
            else:
                self.stdout.write(f'  ❌ {lang}:{module}:{key} = {result} (attendu: {expected})')
        
        self.stdout.write(f'🎯 Tests réussis: {success_count}/{len(test_cases)}')
        
        if success_count == len(test_cases):
            self.stdout.write(self.style.SUCCESS('🎉 Système de traduction Enterprise opérationnel!'))
        else:
            self.stdout.write(self.style.ERROR('⚠️ Certains tests ont échoué'))
