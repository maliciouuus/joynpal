"""
Supprime les champs de politique d'annulation et de remboursement.
"""
from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0005_recreate_pricing'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='escortpricing',
            name='cancellation_policy',
        ),
        migrations.RemoveField(
            model_name='escortpricing',
            name='refund_policy',
        ),
    ]
