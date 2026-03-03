"""
Supprime les champs de paiement.
"""
from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0006_remove_pricing_policies'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='escortpricing',
            name='payment_methods',
        ),
        migrations.RemoveField(
            model_name='escortpricing',
            name='deposit_required',
        ),
        migrations.RemoveField(
            model_name='escortpricing',
            name='deposit_amount',
        ),
    ]
