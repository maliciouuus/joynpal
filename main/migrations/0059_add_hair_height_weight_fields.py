# Generated manually

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0058_move_service_types_to_pricing'),
    ]

    operations = [
        migrations.AddField(
            model_name='unicornescortprofile',
            name='hair_color',
            field=models.CharField(
                blank=True,
                choices=[
                    ('', 'Select Hair Color'),
                    ('black', 'Black'),
                    ('brown', 'Brown'),
                    ('blonde', 'Blonde'),
                    ('red', 'Red'),
                    ('grey', 'Grey'),
                    ('white', 'White'),
                    ('other', 'Other'),
                ],
                help_text='Your hair color',
                max_length=20
            ),
        ),
        migrations.AddField(
            model_name='unicornescortprofile',
            name='hair_length',
            field=models.CharField(
                blank=True,
                choices=[
                    ('', 'Select Hair Length'),
                    ('short', 'Short'),
                    ('medium', 'Medium'),
                    ('long', 'Long'),
                    ('very_long', 'Very Long'),
                ],
                help_text='Your hair length',
                max_length=20
            ),
        ),
        migrations.AddField(
            model_name='unicornescortprofile',
            name='height',
            field=models.IntegerField(
                blank=True,
                help_text='Height in cm (e.g., 170)',
                null=True
            ),
        ),
        migrations.AddField(
            model_name='unicornescortprofile',
            name='weight',
            field=models.IntegerField(
                blank=True,
                help_text='Weight in kg (e.g., 60)',
                null=True
            ),
        ),
        migrations.AlterField(
            model_name='unicornescortprofile',
            name='bust_type',
            field=models.CharField(
                blank=True,
                choices=[
                    ('', 'Select Bust Type'),
                    ('natural', 'Natural'),
                    ('silicone', 'Silicone'),
                ],
                help_text='Bust type',
                max_length=20
            ),
        ),
        migrations.AlterField(
            model_name='unicornescortprofile',
            name='eye_color',
            field=models.CharField(
                blank=True,
                choices=[
                    ('', 'Select Eye Color'),
                    ('brown', 'Brown'),
                    ('blue', 'Blue'),
                    ('green', 'Green'),
                    ('hazel', 'Hazel'),
                    ('grey', 'Grey'),
                    ('amber', 'Amber'),
                    ('other', 'Other'),
                ],
                help_text='Your eye color',
                max_length=20
            ),
        ),
    ]
