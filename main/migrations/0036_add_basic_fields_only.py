# Generated migration

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0035_add_drinking_field_only'),
    ]

    operations = [
        migrations.AddField(
            model_name='unicornescortprofile',
            name='ethnicity',
            field=models.CharField(blank=True, help_text='Your ethnicity', max_length=50),
        ),
        migrations.AddField(
            model_name='unicornescortprofile',
            name='nationality',
            field=models.CharField(blank=True, help_text='Your nationality', max_length=50),
        ),
        migrations.AddField(
            model_name='unicornescortprofile',
            name='eye_color',
            field=models.CharField(
                blank=True,
                choices=[
                    ('brown', 'Brown'),
                    ('blue', 'Blue'),
                    ('green', 'Green'),
                    ('hazel', 'Hazel'),
                    ('grey', 'Grey'),
                    ('amber', 'Amber'),
                    ('other', 'Other'),
                ],
                help_text='Your eye color',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='unicornescortprofile',
            name='bust_type',
            field=models.CharField(
                blank=True,
                choices=[('natural', 'Natural'), ('silicone', 'Silicone')],
                help_text='Bust type',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='unicornescortprofile',
            name='waist',
            field=models.IntegerField(blank=True, help_text='Waist size in cm', null=True),
        ),
        migrations.AddField(
            model_name='unicornescortprofile',
            name='hips',
            field=models.IntegerField(blank=True, help_text='Hips size in cm', null=True),
        ),
        migrations.AddField(
            model_name='unicornescortprofile',
            name='pubic_hair',
            field=models.CharField(
                blank=True,
                choices=[
                    ('natural', 'Natural'),
                    ('trimmed', 'Trimmed'),
                    ('shaved', 'Shaved'),
                    ('waxed', 'Waxed'),
                ],
                help_text='Pubic hair style',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='unicornescortprofile',
            name='has_tattoos',
            field=models.BooleanField(default=False, help_text='Do you have tattoos?'),
        ),
        migrations.AddField(
            model_name='unicornescortprofile',
            name='has_piercings',
            field=models.BooleanField(default=False, help_text='Do you have piercings?'),
        ),
    ]