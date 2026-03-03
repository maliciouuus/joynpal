"""
Met à jour les villes avec les traductions et ajoute les principales villes d'Israël.
"""
from django.db import migrations, models

def update_cities(apps, schema_editor):
    Country = apps.get_model('main', 'Country')
    City = apps.get_model('main', 'City')
    
    # Vider la table des villes
    City.objects.all().delete()
    
    israel = Country.objects.get(code='IL')
    
    # Liste des principales villes d'Israël avec leurs traductions
    cities = [
        {
            'name': 'Tel Aviv',
            'name_ru': 'Тель-Авив',
            'name_he': 'תל אביב',
            'has_districts': True
        },
        {
            'name': 'Jerusalem',
            'name_ru': 'Иерусалим',
            'name_he': 'ירושלים',
            'has_districts': True
        },
        {
            'name': 'Haifa',
            'name_ru': 'Хайфа',
            'name_he': 'חיפה',
            'has_districts': True
        },
        {
            'name': 'Eilat',
            'name_ru': 'Эйлат',
            'name_he': 'אילת',
            'has_districts': False
        },
        {
            'name': 'Netanya',
            'name_ru': 'Нетания',
            'name_he': 'נתניה',
            'has_districts': False
        }
    ]
    
    for city_data in cities:
        City.objects.create(country=israel, **city_data)

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0016_simplify_languages'),
    ]

    operations = [
        # Ajouter les nouveaux champs
        migrations.AddField(
            model_name='city',
            name='name_ru',
            field=models.CharField(
                default='',
                help_text='Nom de la ville en russe',
                max_length=100,
                verbose_name='Nom en russe'
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='city',
            name='name_he',
            field=models.CharField(
                default='',
                help_text='Nom de la ville en hébreu',
                max_length=100,
                verbose_name='Nom en hébreu'
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='city',
            name='has_districts',
            field=models.BooleanField(
                default=False,
                help_text='Cette ville a-t-elle des arrondissements ?',
                verbose_name='A des arrondissements'
            ),
        ),
        # Mettre à jour les données
        migrations.RunPython(update_cities),
    ]