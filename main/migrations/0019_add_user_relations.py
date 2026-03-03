"""
Ajoute les relations favorites et reviews au modèle UserProfile.
"""
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('main', '0018_update_districts'),
    ]

    operations = [
        migrations.AddField(
            model_name='userprofile',
            name='favorites',
            field=models.ManyToManyField(
                blank=True,
                related_name='favorited_by',
                to='main.escortprofile',
                verbose_name='Favoris'
            ),
        ),
        migrations.AddField(
            model_name='userprofile',
            name='reviews',
            field=models.ManyToManyField(
                blank=True,
                related_name='reviewed_by',
                through='main.escortreview',
                to='main.escortprofile',
                verbose_name='Avis'
            ),
        ),
    ]
