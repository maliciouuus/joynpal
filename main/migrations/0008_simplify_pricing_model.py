"""
Simplifie le modèle de tarification avec des champs spécifiques pour chaque durée.
"""
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0007_remove_pricing_payment_fields'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='escortpricing',
            name='rates',
        ),
        migrations.RemoveField(
            model_name='escortpricing',
            name='minimum_rate',
        ),
        migrations.RemoveField(
            model_name='escortpricing',
            name='maximum_rate',
        ),
        migrations.RemoveField(
            model_name='escortpricing',
            name='hourly_rate',
        ),
        migrations.RemoveField(
            model_name='escortpricing',
            name='overnight_rate',
        ),
        migrations.RemoveField(
            model_name='escortpricing',
            name='weekend_rate',
        ),
        migrations.RemoveField(
            model_name='escortpricing',
            name='weekly_rate',
        ),
        migrations.AddField(
            model_name='escortpricing',
            name='rate_30min',
            field=models.DecimalField(
                decimal_places=2,
                default=0,
                max_digits=10,
                verbose_name='0.5 Heure'
            ),
        ),
        migrations.AddField(
            model_name='escortpricing',
            name='rate_1h',
            field=models.DecimalField(
                decimal_places=2,
                default=0,
                max_digits=10,
                verbose_name='1 Heure'
            ),
        ),
        migrations.AddField(
            model_name='escortpricing',
            name='rate_2h',
            field=models.DecimalField(
                decimal_places=2,
                default=0,
                max_digits=10,
                verbose_name='2 Heures'
            ),
        ),
        migrations.AddField(
            model_name='escortpricing',
            name='rate_3h',
            field=models.DecimalField(
                decimal_places=2,
                default=0,
                max_digits=10,
                verbose_name='3 Heures'
            ),
        ),
        migrations.AddField(
            model_name='escortpricing',
            name='rate_6h',
            field=models.DecimalField(
                decimal_places=2,
                default=0,
                max_digits=10,
                verbose_name='6 Heures'
            ),
        ),
        migrations.AddField(
            model_name='escortpricing',
            name='rate_12h',
            field=models.DecimalField(
                decimal_places=2,
                default=0,
                max_digits=10,
                verbose_name='12 Heures'
            ),
        ),
        migrations.AddField(
            model_name='escortpricing',
            name='rate_24h',
            field=models.DecimalField(
                decimal_places=2,
                default=0,
                max_digits=10,
                verbose_name='24 Heures'
            ),
        ),
        migrations.AddField(
            model_name='escortpricing',
            name='rate_48h',
            field=models.DecimalField(
                decimal_places=2,
                default=0,
                max_digits=10,
                verbose_name='48 Heures'
            ),
        ),
        migrations.AddField(
            model_name='escortpricing',
            name='rate_extra_day',
            field=models.DecimalField(
                decimal_places=2,
                default=0,
                max_digits=10,
                verbose_name='24 heures supplémentaires'
            ),
        ),
    ]
