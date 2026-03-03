from django.db import migrations, models
import django.utils.timezone
import uuid

class Migration(migrations.Migration):

    dependencies = [
        ('main', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='escortprofile',
            name='featured',
            field=models.BooleanField(default=False, help_text='Le profil est-il mis en avant sur le site ?', verbose_name='Mis en avant'),
        ),
        migrations.AddField(
            model_name='escortprofile',
            name='featured_until',
            field=models.DateTimeField(blank=True, help_text='Date de fin de la mise en avant', null=True, verbose_name='Fin de mise en avant'),
        ),
        migrations.AddField(
            model_name='escortprofile',
            name='subscription_tier',
            field=models.CharField(choices=[('free', 'Gratuit'), ('basic', 'Basic'), ('premium', 'Premium'), ('vip', 'VIP')], default='free', max_length=20, verbose_name="Niveau d'abonnement"),
        ),
        migrations.AddField(
            model_name='escortprofile',
            name='boost_credits',
            field=models.PositiveIntegerField(default=0, help_text='Crédits disponibles pour booster le profil', verbose_name='Crédits de boost'),
        ),
        migrations.AddField(
            model_name='escortprofile',
            name='service_radius',
            field=models.IntegerField(default=50, help_text='Distance maximale de déplacement', verbose_name='Rayon de service (km)'),
        ),
        migrations.AddField(
            model_name='escortprofile',
            name='travel_destinations',
            field=models.JSONField(default=list, help_text="Lieux où l'escort voyage régulièrement", verbose_name='Destinations de voyage'),
        ),
        migrations.AddField(
            model_name='escortprofile',
            name='specialties_tags',
            field=models.JSONField(default=list, help_text='Tags pour le matching avancé', verbose_name='Tags de spécialités'),
        ),
        migrations.AddField(
            model_name='escortprofile',
            name='client_preferences',
            field=models.JSONField(default=dict, help_text='Critères préférés pour les clients', verbose_name='Préférences clients'),
        ),
        migrations.AddField(
            model_name='escortprofile',
            name='cache_key',
            field=models.UUIDField(help_text='Clé unique pour le cache du profil', null=True, unique=True, verbose_name='Clé de cache'),
        ),
        migrations.AddField(
            model_name='escortprofile',
            name='last_cache_update',
            field=models.DateTimeField(auto_now=True, verbose_name='Dernière mise à jour du cache'),
        ),
    ]