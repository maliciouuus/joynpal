from django.core.management.base import BaseCommand
from django.core.cache import cache
import redis
from django.conf import settings


class Command(BaseCommand):
    help = 'Clear translation cache (Redis and local)'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('🧹 Clearing translation cache...'))
        
        # Clear Django cache
        try:
            deleted = cache.delete_pattern("mod_trans:*")
            self.stdout.write(self.style.SUCCESS(f'✅ Cleared {deleted} Django cache keys'))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'⚠️  Django cache: {e}'))
        
        try:
            deleted = cache.delete_pattern("trans:*")
            self.stdout.write(self.style.SUCCESS(f'✅ Cleared {deleted} translation cache keys'))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'⚠️  Translation cache: {e}'))
        
        # Clear Redis directly if available
        try:
            redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                decode_responses=True
            )
            
            # Delete all translation keys
            keys = redis_client.keys("mod_trans:*") + redis_client.keys("trans:*")
            if keys:
                redis_client.delete(*keys)
                self.stdout.write(self.style.SUCCESS(f'✅ Cleared {len(keys)} Redis keys'))
            else:
                self.stdout.write(self.style.SUCCESS('✅ No Redis keys to clear'))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'⚠️  Redis: {e}'))
        
        # Clear local module cache
        try:
            from main.templatetags.modular_json_translation import modular_translator
            modular_translator._loaded_modules.clear()
            self.stdout.write(self.style.SUCCESS('✅ Cleared local module cache'))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'⚠️  Local cache: {e}'))
        
        self.stdout.write(self.style.SUCCESS('\n🎉 Translation cache cleared successfully!'))
        self.stdout.write(self.style.WARNING('💡 Refresh your browser with CTRL+SHIFT+R\n'))

