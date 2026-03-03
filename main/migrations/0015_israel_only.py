"""
Met à jour le modèle Country pour ne garder qu'Israël avec ses traductions.
"""
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0014_update_location_districts'),
    ]

    operations = [
        # 1. Supprimer la table existante
        migrations.DeleteModel(
            name='Country',
        ),
        # 2. Recréer le modèle avec tous les champs
        migrations.CreateModel(
            name='Country',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(default='IL', help_text='Code ISO du pays (IL pour Israël)', max_length=2, unique=True, verbose_name='Code ISO')),
                ('name', models.CharField(default='Israel', help_text='Nom du pays', max_length=100, verbose_name='Nom')),
                ('name_he', models.CharField(default='ישראל', help_text='Nom du pays en hébreu', max_length=100, verbose_name='Nom en hébreu')),
                ('name_en', models.CharField(default='Israel', help_text='Nom du pays en anglais', max_length=100, verbose_name='Nom en anglais')),
                ('name_ru', models.CharField(default='Израиль', help_text='Nom du pays en russe', max_length=100, verbose_name='Nom en russe')),
                ('name_ar', models.CharField(default='إسرائيل', help_text='Nom du pays en arabe', max_length=100, verbose_name='Nom en arabe')),
            ],
            options={
                'verbose_name': 'Pays',
                'verbose_name_plural': 'Pays',
                'ordering': ['name'],
            },
        ),
        # 3. Ajouter Israël
        migrations.RunSQL(
            """
            INSERT INTO main_country (code, name, name_he, name_en, name_ru, name_ar)
            VALUES ('IL', 'Israel', 'ישראל', 'Israel', 'Израиль', 'إسرائيل');
            """
        ),
    ]
