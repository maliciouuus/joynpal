from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from main.models import (
    UserProfile, AgencyProfile, UnicornEscortProfile,
    UnicornLocation, Country, City
)
from django.utils.text import slugify
import uuid


class Command(BaseCommand):
    help = "Add an escort profile to an agency account"

    def add_arguments(self, parser):
        parser.add_argument(
            'agency_username',
            type=str,
            help='Username of the agency account'
        )
        parser.add_argument(
            '--escort-name',
            type=str,
            default=None,
            help='Name of the escort (default: auto-generated)'
        )
        parser.add_argument(
            '--age',
            type=int,
            default=25,
            help='Age of the escort (default: 25)'
        )
        parser.add_argument(
            '--gender',
            type=str,
            choices=['female', 'male', 'transsexual'],
            default='female',
            help='Gender of the escort (default: female)'
        )

    def handle(self, *args, **options):
        agency_username = options['agency_username']
        escort_name = options.get('escort_name')
        age = options.get('age', 25)
        gender = options.get('gender', 'female')

        try:
            # Récupérer l'utilisateur agence
            agency_user = User.objects.get(username=agency_username)
            user_profile = agency_user.user_profile

            if user_profile.account_type != 'agency':
                self.stdout.write(
                    self.style.ERROR(
                        f'❌ User {agency_username} is not an agency account!'
                    )
                )
                return

            # Récupérer l'AgencyProfile
            try:
                agency_profile = AgencyProfile.objects.get(user_profile=user_profile)
            except AgencyProfile.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(
                        f'❌ AgencyProfile not found for {agency_username}'
                    )
                )
                return

            # Générer un nom d'escort si non fourni
            if not escort_name:
                # Compter les profils existants pour générer un nom unique
                existing_count = UnicornEscortProfile.objects.filter(
                    agency=agency_profile
                ).count()
                escort_name = f"{agency_profile.agency_name} Escort {existing_count + 1}"

            # Vérifier si un profil avec ce nom existe déjà (en cherchant via l'user de l'agence)
            # Note: Le champ agency n'existe pas dans UnicornEscortProfile
            # On va créer un User pour l'escort qui sera lié à l'agence
            escort_username = f"{agency_username}_escort_{uuid.uuid4().hex[:8]}"
            
            # Vérifier si un profil avec ce nom existe déjà
            if UnicornEscortProfile.objects.filter(escort_name=escort_name).exists():
                self.stdout.write(
                    self.style.WARNING(
                        f'⚠️ A profile with name "{escort_name}" already exists.'
                    )
                )
                escort_name = f"{escort_name} {uuid.uuid4().hex[:4]}"

            # Créer l'utilisateur pour l'escort (nécessaire pour UnicornEscortProfile)
            escort_user, created = User.objects.get_or_create(
                username=escort_username,
                defaults={
                    "email": f"{escort_username}@example.com",
                    "is_active": False,  # Inactif car c'est un profil d'agence
                }
            )
            if created:
                escort_user.set_password("temp_password_" + uuid.uuid4().hex[:8])
                escort_user.save()
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Created user {escort_username}')
                )

            # Créer le UserProfile pour l'escort
            escort_user_profile, created = UserProfile.objects.get_or_create(
                user=escort_user,
                defaults={
                    "account_type": "escort",
                    "is_verified": False,
                }
            )

            # Créer le profil UnicornEscortProfile
            base_slug = slugify(escort_name)
            slug = base_slug
            counter = 1
            while UnicornEscortProfile.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            unicorn_profile = UnicornEscortProfile.objects.create(
                user=escort_user,
                escort_name=escort_name,
                age=age,
                gender=gender,
                slug=slug,
                is_active=False,  # Inactif par défaut, l'agence l'activera
                agency=agency_profile,  # Lier le profil à l'agence
            )

            # Créer UnicornLocation si possible (avec Paris par défaut)
            try:
                # Utiliser get_name() pour récupérer le nom du pays
                country = Country.objects.filter(code="FR").first()
                if not country:
                    # Créer le pays si nécessaire
                    country = Country.objects.create(code="FR")
                
                # Utiliser get_name() pour récupérer le nom de la ville
                city = City.objects.filter(country=country).first()
                if not city:
                    # Créer la ville si nécessaire
                    city = City.objects.create(country=country)
                
                UnicornLocation.objects.create(
                    profile=unicorn_profile,
                    country=country,
                    city=city,
                )
                self.stdout.write(
                    self.style.SUCCESS('✅ Created UnicornLocation (Paris, France)')
                )
            except Exception as e:
                self.stdout.write(
                    self.style.WARNING(
                        f'⚠️ Could not create UnicornLocation: {e}'
                    )
                )

            self.stdout.write(
                self.style.SUCCESS(
                    f'✅ Successfully created escort profile "{escort_name}" '
                    f'(ID: {unicorn_profile.id}, Slug: {unicorn_profile.slug}) '
                    f'for agency {agency_username}'
                )
            )
            self.stdout.write(
                self.style.WARNING(
                    f'⚠️ Profile is INACTIVE. The agency can activate it from the dashboard.'
                )
            )

        except User.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'❌ User {agency_username} not found!')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Error: {str(e)}')
            )
            import traceback
            self.stdout.write(traceback.format_exc())

