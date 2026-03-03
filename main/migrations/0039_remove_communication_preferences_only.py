# Generated migration

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0038_add_contact_fields_only'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='unicorncontactinfo',
            name='preferred_whatsapp',
        ),
        migrations.RemoveField(
            model_name='unicorncontactinfo',
            name='preferred_call',
        ),
    ]