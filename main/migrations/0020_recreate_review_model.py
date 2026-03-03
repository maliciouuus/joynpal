"""
Recrée le modèle EscortReview avec UserProfile.
"""
from django.db import migrations, models
import django.db.models.deletion
import django.core.validators

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0019_add_user_relations'),
    ]

    operations = [
        migrations.DeleteModel(
            name='EscortReview',
        ),
        migrations.CreateModel(
            name='EscortReview',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('rating', models.IntegerField(help_text='Note de 1 à 5 étoiles', validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(5)], verbose_name='Note')),
                ('comment', models.TextField(help_text='Votre expérience avec cette escort', verbose_name='Commentaire')),
                ('is_verified', models.BooleanField(default=False, help_text='L\'avis a été vérifié par la modération', verbose_name='Vérifié')),
                ('is_hidden', models.BooleanField(default=False, help_text='L\'avis est masqué du public', verbose_name='Masqué')),
                ('moderation_notes', models.TextField(blank=True, help_text='Notes internes pour la modération', verbose_name='Notes de modération')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Date de création')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Dernière modification')),
                ('escort', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='reviews', to='main.escortprofile', verbose_name='Escort')),
                ('reviewer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='escort_reviews', to='main.userprofile', verbose_name='Auteur')),
            ],
            options={
                'verbose_name': 'Avis Escort',
                'verbose_name_plural': 'Avis Escorts',
                'ordering': ['-created_at'],
                'unique_together': {('escort', 'reviewer')},
            },
        ),
        migrations.AddIndex(
            model_name='escortreview',
            index=models.Index(fields=['escort', 'is_verified', 'is_hidden'], name='main_escort_escort__e05f16_idx'),
        ),
        migrations.AddIndex(
            model_name='escortreview',
            index=models.Index(fields=['reviewer', 'created_at'], name='main_escort_reviewe_f21a4d_idx'),
        ),
    ]
