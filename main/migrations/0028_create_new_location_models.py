# Generated manually for new location models with JSON system

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0027_add_multilingual_basic_info'),
    ]

    operations = [
        # Supprimer les anciennes tables
        migrations.DeleteModel(
            name='Country',
        ),
        migrations.DeleteModel(
            name='City',
        ),
        migrations.DeleteModel(
            name='District',
        ),
        
        # Créer le nouveau modèle Country
        migrations.CreateModel(
            name='Country',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(help_text="Code ISO du pays (ex: 'il', 'fr', 'de')", max_length=2, unique=True, verbose_name='Code ISO')),
                ('active', models.BooleanField(default=True, help_text='Ce pays est-il actif sur le site ?', verbose_name='Actif')),
                ('priority', models.IntegerField(default=0, help_text='Ordre d\'affichage (plus élevé = plus prioritaire)', verbose_name='Priorité')),
                ('currency', models.CharField(default='USD', help_text='Code de la devise (USD, EUR, ILS, etc.)', max_length=3, verbose_name='Devise')),
                ('pricing_tier', models.CharField(choices=[('premium', 'Premium'), ('standard', 'Standard'), ('basic', 'Basic')], default='standard', help_text='Niveau de tarification pour ce pays', max_length=20, verbose_name='Niveau de tarification')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Pays',
                'verbose_name_plural': 'Pays',
                'ordering': ['-priority', 'code'],
            },
        ),
        
        # Créer le nouveau modèle City
        migrations.CreateModel(
            name='City',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(help_text="Code unique de la ville (ex: 'tel_aviv', 'jerusalem')", max_length=50, verbose_name='Code')),
                ('active', models.BooleanField(default=True, help_text='Cette ville est-elle active ?', verbose_name='Actif')),
                ('latitude', models.DecimalField(blank=True, decimal_places=6, help_text='Latitude pour la carte', max_digits=9, null=True, verbose_name='Latitude')),
                ('longitude', models.DecimalField(blank=True, decimal_places=6, help_text='Longitude pour la carte', max_digits=9, null=True, verbose_name='Longitude')),
                ('population', models.IntegerField(blank=True, help_text='Population de la ville (optionnel)', null=True, verbose_name='Population')),
                ('has_districts', models.BooleanField(default=False, help_text='Cette ville a-t-elle des quartiers/arrondissements ?', verbose_name='A des quartiers')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('country', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='cities', to='main.country', verbose_name='Pays')),
            ],
            options={
                'verbose_name': 'Ville',
                'verbose_name_plural': 'Villes',
                'ordering': ['code'],
            },
        ),
        
        # Créer le nouveau modèle District
        migrations.CreateModel(
            name='District',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(help_text="Code unique du quartier (ex: 'center', 'florentin')", max_length=50, verbose_name='Code')),
                ('active', models.BooleanField(default=True, help_text='Ce quartier est-il actif ?', verbose_name='Actif')),
                ('latitude', models.DecimalField(blank=True, decimal_places=6, help_text='Latitude pour la carte (optionnel)', max_digits=9, null=True, verbose_name='Latitude')),
                ('longitude', models.DecimalField(blank=True, decimal_places=6, help_text='Longitude pour la carte (optionnel)', max_digits=9, null=True, verbose_name='Longitude')),
                ('postal_code', models.CharField(blank=True, help_text='Code postal du quartier (optionnel)', max_length=20, verbose_name='Code postal')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('city', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='districts', to='main.city', verbose_name='Ville')),
            ],
            options={
                'verbose_name': 'Quartier',
                'verbose_name_plural': 'Quartiers',
                'ordering': ['code'],
            },
        ),
        
        # Ajouter les contraintes d'unicité
        migrations.AddConstraint(
            model_name='city',
            constraint=models.UniqueConstraint(fields=('code', 'country'), name='unique_city_per_country'),
        ),
        migrations.AddConstraint(
            model_name='district',
            constraint=models.UniqueConstraint(fields=('code', 'city'), name='unique_district_per_city'),
        ),
    ]