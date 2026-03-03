from django.db import migrations, models
import django.utils.timezone
from django.core.validators import MinValueValidator, MaxValueValidator

class Migration(migrations.Migration):

    dependencies = [
        ('main', '0002_add_escort_profile_fields'),
    ]

    operations = [
        migrations.CreateModel(
            name='EscortStatistics',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('views_count', models.PositiveIntegerField(default=0, help_text='Nombre total de vues du profil', verbose_name='Nombre de vues')),
                ('unique_views_count', models.PositiveIntegerField(default=0, help_text='Nombre de visiteurs uniques', verbose_name='Vues uniques')),
                ('favorites_count', models.PositiveIntegerField(default=0, help_text="Nombre d'utilisateurs ayant mis en favori", verbose_name='Nombre de favoris')),
                ('contact_requests', models.PositiveIntegerField(default=0, help_text='Nombre de demandes de contact reçues', verbose_name='Demandes de contact')),
                ('response_rate', models.DecimalField(decimal_places=2, default=0.0, help_text='Pourcentage de messages répondus', max_digits=5, validators=[MinValueValidator(0), MaxValueValidator(100)], verbose_name='Taux de réponse')),
                ('average_response_time', models.DurationField(blank=True, help_text='Temps moyen de réponse aux messages', null=True, verbose_name='Temps de réponse moyen')),
                ('quality_score', models.DecimalField(decimal_places=1, default=0.0, help_text='Score global de qualité du profil', max_digits=3, validators=[MinValueValidator(0), MaxValueValidator(10)], verbose_name='Score de qualité')),
                ('review_score', models.DecimalField(decimal_places=2, default=0.0, help_text='Note moyenne des avis', max_digits=3, validators=[MinValueValidator(0), MaxValueValidator(5)], verbose_name='Note moyenne')),
                ('review_count', models.PositiveIntegerField(default=0, help_text="Nombre total d'avis reçus", verbose_name="Nombre d'avis")),
                ('verified_reviews_count', models.PositiveIntegerField(default=0, help_text="Nombre d'avis vérifiés", verbose_name='Avis vérifiés')),
                ('last_active', models.DateTimeField(default=django.utils.timezone.now, help_text='Dernière activité sur le profil', verbose_name='Dernière activité')),
                ('profile_completion', models.DecimalField(decimal_places=2, default=0.0, help_text='Pourcentage de complétion du profil', max_digits=5, validators=[MinValueValidator(0), MaxValueValidator(100)], verbose_name='Complétion du profil')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('escort', models.OneToOneField(on_delete=models.deletion.CASCADE, related_name='statistics', to='main.escortprofile', verbose_name='Profil escort')),
            ],
            options={
                'verbose_name': "Statistiques d'escort",
                'verbose_name_plural': "Statistiques d'escorts",
                'indexes': [
                    models.Index(fields=['quality_score'], name='main_escort_quality_c75f96_idx'),
                    models.Index(fields=['review_score'], name='main_escort_review__933605_idx'),
                    models.Index(fields=['last_active'], name='main_escort_last_ac_1f7aac_idx'),
                ],
            },
        ),
    ]




