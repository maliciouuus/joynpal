# Generated migration

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0034_currency_roses_only'),
    ]

    operations = [
        migrations.AddField(
            model_name='unicornappearance',
            name='drinking',
            field=models.CharField(
                blank=True,
                choices=[
                    ('yes', 'Yes'),
                    ('no', 'No'),
                    ('sometimes', 'Sometimes'),
                ],
                help_text='Do you drink alcohol?',
                max_length=10,
            ),
        ),
    ]