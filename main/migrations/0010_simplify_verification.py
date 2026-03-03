"""
Simplifie le modèle de vérification pour n'avoir qu'une simple photo avec pancarte.
"""
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0009_fix_location_country'),
    ]

    operations = [
        migrations.AddField(
            model_name='escortverificationstatus',
            name='verification_photo_url',
            field=models.URLField(
                blank=True,
                help_text='Photo avec pancarte indiquant la date',
                max_length=500,
                verbose_name='Photo de vérification'
            ),
        ),
        migrations.AlterField(
            model_name='escortverificationstatus',
            name='status',
            field=models.CharField(
                choices=[
                    ('pending', 'En attente'),
                    ('verified', 'Vérifié'),
                    ('rejected', 'Rejeté')
                ],
                default='pending',
                max_length=20,
                verbose_name='Statut de vérification'
            ),
        ),
    ]