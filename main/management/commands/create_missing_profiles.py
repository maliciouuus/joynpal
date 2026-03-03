from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from main.models import UserProfile


class Command(BaseCommand):
    help = 'Crée les UserProfile manquants pour les utilisateurs existants'

    def handle(self, *args, **options):
        users_without_profile = User.objects.filter(user_profile__isnull=True)
        count = users_without_profile.count()
        
        if count == 0:
            self.stdout.write(self.style.SUCCESS('✅ Tous les utilisateurs ont déjà un profil'))
            return
        
        for user in users_without_profile:
            UserProfile.objects.create(
                user=user,
                account_type='member',  # Par défaut, on met member
                created_at=timezone.now()
            )
            self.stdout.write(f'✨ Profil créé pour {user.username}')
        
        self.stdout.write(self.style.SUCCESS(f'✅ {count} profils créés avec succès'))