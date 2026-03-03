"""
🌍 COMMANDE POUR INITIALISER LE SYSTÈME DE TRADUCTION MODULAIRE
Charge et teste le système de traduction modulaire avec Redis
"""

from django.core.management.base import BaseCommand
from django.conf import settings
import json
import redis
from pathlib import Path

class Command(BaseCommand):
    help = 'Initialise le système de traduction modulaire avec Redis'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--test-redis',
            action='store_true',
            help='Tester la connexion Redis'
        )
        parser.add_argument(
            '--clear-cache',
            action='store_true',
            help='Vider le cache Redis des traductions'
        )
    
    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🌍 Initialisation du système de traduction modulaire')
        )
        
        if options['test_redis']:
            self.test_redis_connection()
        
        if options['clear_cache']:
            self.clear_translation_cache()
        
        # Test du système
        self.test_translation_system()
    
    def test_redis_connection(self):
        """Tester la connexion Redis"""
        try:
            # Configuration flexible pour Docker et local
            redis_config = {
                'host': getattr(settings, 'REDIS_HOST', 'localhost'),
                'port': getattr(settings, 'REDIS_PORT', 6379),
                'db': getattr(settings, 'REDIS_TRANSLATION_DB', 2),
                'decode_responses': True,
                'socket_timeout': 5,
                'socket_connect_timeout': 5,
                'retry_on_timeout': True
            }
            
            # Ajouter le mot de passe seulement s'il est configuré
            redis_password = getattr(settings, 'REDIS_PASSWORD', '')
            if redis_password and redis_password != 'fucknroses_redis_2025':
                redis_config['password'] = redis_password
            
            redis_client = redis.Redis(**redis_config)
            
            # Test de ping
            redis_client.ping()
            
            # Test d'écriture/lecture
            test_key = "test_modular_translation_system"
            test_value = "Redis fonctionne parfaitement!"
            
            redis_client.set(test_key, test_value, ex=60)
            retrieved = redis_client.get(test_key)
            
            if retrieved == test_value:
                self.stdout.write(
                    self.style.SUCCESS('✅ Redis connecté et fonctionnel')
                )
                
                # Afficher les infos Redis
                info = redis_client.info()
                self.stdout.write(f"📊 Redis version: {info.get('redis_version', 'N/A')}")
                self.stdout.write(f"💾 Mémoire utilisée: {info.get('used_memory_human', 'N/A')}")
                
                # Nettoyer
                redis_client.delete(test_key)
            else:
                self.stdout.write(
                    self.style.ERROR('❌ Erreur de lecture/écriture Redis')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Erreur Redis: {e}')
            )
            self.stdout.write(
                self.style.WARNING('⚠️ Le système utilisera le cache Django')
            )
    
    def clear_translation_cache(self):
        """Vider le cache Redis des traductions"""
        try:
            # Configuration flexible pour Docker et local
            redis_config = {
                'host': getattr(settings, 'REDIS_HOST', 'localhost'),
                'port': getattr(settings, 'REDIS_PORT', 6379),
                'db': getattr(settings, 'REDIS_TRANSLATION_DB', 2),
                'decode_responses': True,
                'socket_timeout': 5,
                'socket_connect_timeout': 5,
                'retry_on_timeout': True
            }
            
            # Ajouter le mot de passe seulement s'il est configuré
            redis_password = getattr(settings, 'REDIS_PASSWORD', '')
            if redis_password and redis_password != 'fucknroses_redis_2025':
                redis_config['password'] = redis_password
            
            redis_client = redis.Redis(**redis_config)
            
            # Supprimer toutes les clés de traduction modulaire
            keys = redis_client.keys('mod_trans:*')
            
            if keys:
                redis_client.delete(*keys)
                self.stdout.write(
                    self.style.SUCCESS(f'🗑️ Cache modulaire vidé: {len(keys)} clés supprimées')
                )
            else:
                self.stdout.write(
                    self.style.WARNING('ℹ️ Aucune clé de traduction modulaire trouvée')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Erreur lors du vidage du cache: {e}')
            )
    
    def test_translation_system(self):
        """Tester le système de traduction modulaire"""
        from main.templatetags.modular_json_translation import modular_translator
        
        self.stdout.write('🧪 Test du système de traduction modulaire...')
        
        # Tests des composants existants
        test_cases = [
            ('fr', 'home', 'components/header', 'Accueil'),
            ('en', 'home', 'components/header', 'Home'),
            ('es', 'home', 'components/header', 'Inicio'),
            ('ru', 'home', 'components/header', 'Главная'),
            ('fr', 'privacy_policy', 'components/footer', 'Politique de confidentialité'),
            ('en', 'privacy_policy', 'components/footer', 'Privacy Policy'),
        ]
        
        success_count = 0
        for lang, key, module_path, expected in test_cases:
            try:
                result = modular_translator.get_translation(key, module_path, lang)
                if result == expected:
                    self.stdout.write(f'✅ {lang}:{module_path}:{key} = {result}')
                    success_count += 1
                else:
                    self.stdout.write(f'⚠️ {lang}:{module_path}:{key} = {result} (attendu: {expected})')
            except Exception as e:
                self.stdout.write(f'❌ {lang}:{module_path}:{key}: Erreur: {e}')
        
        # Résumé
        total_tests = len(test_cases)
        self.stdout.write(
            self.style.SUCCESS(f'📊 Tests réussis: {success_count}/{total_tests}')
        )
        
        if success_count == total_tests:
            self.stdout.write(
                self.style.SUCCESS('🎉 Système de traduction modulaire opérationnel!')
            )
        else:
            self.stdout.write(
                self.style.WARNING('⚠️ Certains tests ont échoué')
            ) 