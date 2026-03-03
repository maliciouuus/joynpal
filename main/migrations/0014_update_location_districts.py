"""
Met à jour le modèle de localisation pour utiliser un champ districts en JSON.
"""
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0013_simplify_pricing_currency'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='escortlocation',
            name='district',
        ),
        migrations.AddField(
            model_name='escortlocation',
            name='districts',
            field=models.JSONField(
                default=list,
                help_text='Sélectionnez jusqu\'à 2 arrondissements',
                verbose_name='Arrondissements'
            ),
        ),
    ]
