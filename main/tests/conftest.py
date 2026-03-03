"""
Configuration pytest pour les tests
"""
import pytest
from django.core.management import call_command
from django.db import connection
from django.db.models.signals import pre_save, post_save
from unittest.mock import patch, MagicMock


@pytest.fixture(scope='session', autouse=True)
def django_db_setup(django_db_setup, django_db_blocker):
    """
    Créer les tables sans migrations pour les tests
    """
    with django_db_blocker.unblock():
        # Créer les tables directement depuis les modèles
        from django.core.management import call_command
        call_command('migrate', '--run-syncdb', verbosity=0)


@pytest.fixture(autouse=True)
def disable_signals():
    """
    Désactive les signaux de modération et mock NotificationService pour tous les tests
    """
    # Mock NotificationService.get_user_language pour retourner 'en' par défaut
    # Cela évite les erreurs de profile.location qui n'existe pas toujours
    with patch('main.services.notification_service.NotificationService.get_user_language', return_value='en'):
        # Mock NotificationService.send_email pour éviter les envois réels
        with patch('main.services.notification_service.NotificationService.send_email'):
            # Mock NotificationService.send_change_pending_review
            with patch('main.services.notification_service.NotificationService.send_change_pending_review'):
                # Mock NotificationService.send_change_approved
                with patch('main.services.notification_service.NotificationService.send_change_approved'):
                    # Mock NotificationService.send_change_rejected
                    with patch('main.services.notification_service.NotificationService.send_change_rejected'):
                        # Mock NotificationService.send_change_auto_approved
                        with patch('main.services.notification_service.NotificationService.send_change_auto_approved'):
                            # Mock NotificationService.load_email_template pour retourner un template par défaut
                            with patch('main.services.notification_service.NotificationService.load_email_template', return_value={
                                'subject': 'Test Subject',
                                'greeting': 'Hello {{name}},',
                                'body': 'Test body',
                                'footer': 'Test footer'
                            }):
                                yield
