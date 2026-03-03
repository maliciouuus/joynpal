# Generated manually to remove whatsapp_id field

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0053_create_unicorn_creator'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='unicorncontactinfo',
            name='whatsapp_id',
        ),
    ]
