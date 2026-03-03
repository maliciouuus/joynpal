"""
Met à jour les arrondissements avec les traductions.
"""
from django.db import migrations, models

def update_districts(apps, schema_editor):
    City = apps.get_model('main', 'City')
    District = apps.get_model('main', 'District')
    
    # Vider la table des arrondissements
    District.objects.all().delete()
    
    # Tel Aviv districts
    tel_aviv = City.objects.get(name='Tel Aviv')
    tel_aviv_districts = [
        {
            'name': 'North Tel Aviv',
            'name_ru': 'Север Тель-Авива',
            'name_he': 'צפון תל אביב',
            'number': 1
        },
        {
            'name': 'Central Tel Aviv',
            'name_ru': 'Центр Тель-Авива',
            'name_he': 'מרכז תל אביב',
            'number': 2
        },
        {
            'name': 'South Tel Aviv',
            'name_ru': 'Юг Тель-Авива',
            'name_he': 'דרום תל אביב',
            'number': 3
        }
    ]
    for district in tel_aviv_districts:
        District.objects.create(city=tel_aviv, **district)

    # Jerusalem districts
    jerusalem = City.objects.get(name='Jerusalem')
    jerusalem_districts = [
        {
            'name': 'East Jerusalem',
            'name_ru': 'Восточный Иерусалим',
            'name_he': 'מזרח ירושלים',
            'number': 1
        },
        {
            'name': 'West Jerusalem',
            'name_ru': 'Западный Иерусалим',
            'name_he': 'מערב ירושלים',
            'number': 2
        }
    ]
    for district in jerusalem_districts:
        District.objects.create(city=jerusalem, **district)

    # Haifa districts
    haifa = City.objects.get(name='Haifa')
    haifa_districts = [
        {
            'name': 'Haifa Bay',
            'name_ru': 'Хайфский залив',
            'name_he': 'מפרץ חיפה',
            'number': 1
        },
        {
            'name': 'Carmel',
            'name_ru': 'Кармель',
            'name_he': 'כרמל',
            'number': 2
        },
        {
            'name': 'Downtown Haifa',
            'name_ru': 'Центр Хайфы',
            'name_he': 'מרכז חיפה',
            'number': 3
        }
    ]
    for district in haifa_districts:
        District.objects.create(city=haifa, **district)

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0017_update_cities'),
    ]

    operations = [
        # Ajouter les champs de traduction
        migrations.AddField(
            model_name='district',
            name='name_ru',
            field=models.CharField(
                default='',
                help_text="Nom de l'arrondissement en russe",
                max_length=100,
                verbose_name='Nom en russe'
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='district',
            name='name_he',
            field=models.CharField(
                default='',
                help_text="Nom de l'arrondissement en hébreu",
                max_length=100,
                verbose_name='Nom en hébreu'
            ),
            preserve_default=False,
        ),
        # Mettre à jour les données
        migrations.RunPython(update_districts),
    ]