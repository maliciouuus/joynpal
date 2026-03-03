# Generated manually for UnicornCreator model

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0051_clean_unicorn_profile_table'),
    ]

    operations = [
        migrations.CreateModel(
            name='UnicornCreator',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('onlyfans_url', models.URLField(blank=True, default='', help_text='OnlyFans profile URL')),
                ('mym_url', models.URLField(blank=True, default='', help_text='MYM.fans profile URL')),
                ('pornhub_url', models.URLField(blank=True, default='', help_text='Pornhub profile URL')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('profile', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='creator_platforms', to='main.unicornescortprofile')),
            ],
            options={
                'verbose_name': 'Creator Platforms',
                'verbose_name_plural': 'Creator Platforms',
                'ordering': ['-created_at'],
            },
        ),
    ]
