# Generated manually to add creator_certified field

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0061_add_verified_id_only'),
    ]

    operations = [
        migrations.AddField(
            model_name='unicornescortprofile',
            name='creator_certified',
            field=models.BooleanField(default=False, help_text='Creator certified by admin'),
        ),
    ]

