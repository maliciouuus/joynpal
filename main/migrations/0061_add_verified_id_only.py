# Generated manually to add only verified_id field

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0060_create_media_models'),
    ]

    operations = [
        migrations.AddField(
            model_name='unicornescortprofile',
            name='verified_id',
            field=models.BooleanField(default=False, help_text='ID verified by admin'),
        ),
    ]
