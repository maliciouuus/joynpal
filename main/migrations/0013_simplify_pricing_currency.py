"""
Simplifie le modèle de tarification pour n'utiliser que les Roses.
"""
from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0012_simplify_contact'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='escortpricing',
            name='currency',
        ),
    ]
