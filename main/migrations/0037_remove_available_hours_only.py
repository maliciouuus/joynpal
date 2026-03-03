# Generated migration

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0036_add_basic_fields_only'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='unicorncontactinfo',
            name='available_hours',
        ),
    ]