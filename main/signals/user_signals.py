from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.utils import timezone
import logging

from main.models import UserProfile

logger = logging.getLogger(__name__)

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Crée automatiquement un UserProfile pour chaque nouvel utilisateur"""
    try:
        if created:
            logger.info(f"Creating UserProfile for new user: {instance.username}")
            UserProfile.objects.create(
                user=instance,
                account_type='member',  # Par défaut, on met member
                created_at=timezone.now()
            )
            logger.info(f"UserProfile created successfully for: {instance.username}")
        else:
            # Vérifier si le profil existe déjà
            try:
                profile = instance.user_profile
                logger.info(f"UserProfile already exists for: {instance.username}")
            except UserProfile.DoesNotExist:
                logger.warning(f"UserProfile missing for existing user: {instance.username}. Creating now...")
                UserProfile.objects.create(
                    user=instance,
                    account_type='member',
                    created_at=timezone.now()
                )
                logger.info(f"UserProfile created for existing user: {instance.username}")
    except Exception as e:
        logger.error(f"Error in create_user_profile signal for user {instance.username}: {str(e)}")
        raise