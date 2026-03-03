# Generated manually to add district_1 and district_2 fields

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0062_add_creator_certified'),
    ]

    operations = [
        # Rename old district to district_1
        migrations.RenameField(
            model_name='unicornlocation',
            old_name='district',
            new_name='district_1',
        ),
        # Add district_2
        migrations.AddField(
            model_name='unicornlocation',
            name='district_2',
            field=models.CharField(blank=True, default='', help_text='Second district where you provide services (optional)', max_length=100),
        ),
    ]

