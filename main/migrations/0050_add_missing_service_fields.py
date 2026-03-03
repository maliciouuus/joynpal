# Generated manually
# Add missing service fields to UnicornServices table

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0049_make_all_optional_fields_nullable'),
    ]

    operations = [
        # Add missing service fields
        migrations.AddField(
            model_name='unicornservices',
            name='service_swallow',
            field=models.BooleanField(default=False, help_text='Swallow'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_anal_rimming',
            field=models.BooleanField(default=False, help_text='Anal rimming'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_domination',
            field=models.BooleanField(default=False, help_text='Domination (Dom)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_couples',
            field=models.BooleanField(default=False, help_text='Couples (MF)'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_foot_fetish',
            field=models.BooleanField(default=False, help_text='Foot fetish'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_striptease',
            field=models.BooleanField(default=False, help_text='Striptease'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='service_erotic_massage',
            field=models.BooleanField(default=False, help_text='Erotic massage'),
        ),
    ]

