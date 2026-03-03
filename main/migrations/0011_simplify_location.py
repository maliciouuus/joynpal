"""
Simplifie le modèle de localisation.
"""
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0010_simplify_verification'),
    ]

    operations = [
        migrations.DeleteModel(
            name='EscortLocation',
        ),
        migrations.CreateModel(
            name='EscortLocation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('city', models.CharField(default='', help_text='Votre ville principale', max_length=100, verbose_name='Ville')),
                ('district', models.CharField(default='', help_text='Votre quartier', max_length=100, verbose_name='Quartier')),
                ('incall', models.BooleanField(default=True, help_text='Vous recevez chez vous', verbose_name='Je reçois')),
                ('outcall', models.BooleanField(default=True, help_text='Vous vous déplacez', verbose_name='Je me déplace')),
                ('travel_cities', models.JSONField(default=list, help_text='Villes où vous acceptez de vous déplacer', verbose_name='Villes de déplacement')),
                ('country', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to='main.country', verbose_name='Pays')),
                ('escort', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='location', to='main.escortprofile', verbose_name="Profil d'escort")),
            ],
            options={
                'verbose_name': 'Localisation',
                'verbose_name_plural': 'Localisations',
                'app_label': 'main',
            },
        ),
    ]