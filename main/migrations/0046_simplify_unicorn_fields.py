# Generated manually

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0045_remove_instagram_field'),
    ]

    operations = [
        # Add age field first
        migrations.AddField(
            model_name='unicornescortprofile',
            name='age',
            field=models.IntegerField(default=18, help_text='Your age (18-99)'),
        ),
        
        # Remove birth date fields from UnicornEscortProfile
        migrations.RemoveField(
            model_name='unicornescortprofile',
            name='birth_day',
        ),
        migrations.RemoveField(
            model_name='unicornescortprofile',
            name='birth_month',
        ),
        migrations.RemoveField(
            model_name='unicornescortprofile',
            name='birth_year',
        ),
        
        # Make phone field optional in UnicornContactInfo
        migrations.AlterField(
            model_name='unicorncontactinfo',
            name='phone',
            field=models.CharField(blank=True, default='', help_text='Your phone number (without country code)', max_length=20),
        ),
    ]

