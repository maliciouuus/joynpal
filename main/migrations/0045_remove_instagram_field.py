# Generated manually

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0044_add_snapchat_contact_fields'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='unicorncontactinfo',
            name='instagram',
        ),
    ]
