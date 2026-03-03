from django.apps import AppConfig


class MainConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'main'

    def ready(self):
        """Importe les signaux au démarrage de l'application"""
        import main.signals  # Importe les signaux