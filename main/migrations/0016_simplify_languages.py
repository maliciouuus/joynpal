"""
Simplifie les langues à anglais, russe et hébreu.
"""
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0015_israel_only'),
    ]

    operations = [
        # Supprimer les autres langues
        migrations.RemoveField(
            model_name='country',
            name='name_ar',
        ),
        # Mettre à jour les données
        migrations.RunSQL(
            """
            UPDATE main_country 
            SET name = 'Israel',
                name_ru = 'Израиль',
                name_he = 'ישראל'
            WHERE code = 'IL';
            """
        ),
    ]