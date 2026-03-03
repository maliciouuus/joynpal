"""
Corrige le champ country dans le modèle EscortLocation.
"""
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0008_simplify_pricing_model'),
    ]

    operations = [
        migrations.RenameField(
            model_name='escortlocation',
            old_name='country',
            new_name='country_code',
        ),
        migrations.AddField(
            model_name='escortlocation',
            name='country',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                to='main.country',
                verbose_name='Pays'
            ),
        ),
    ]
