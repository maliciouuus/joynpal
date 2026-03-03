"""
Met à jour le modèle de contact avec les réseaux sociaux.
"""
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0011_simplify_location'),
    ]

    operations = [
        migrations.DeleteModel(
            name='EscortContact',
        ),
        migrations.CreateModel(
            name='EscortContact',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('snapchat', models.CharField(blank=True, default='', help_text="Votre nom d'utilisateur Snapchat", max_length=50, verbose_name='Snapchat')),
                ('telegram', models.CharField(blank=True, default='', help_text="Votre nom d'utilisateur Telegram", max_length=50, verbose_name='Telegram')),
                ('whatsapp', models.CharField(blank=True, default='', help_text='Votre numéro WhatsApp', max_length=20, verbose_name='WhatsApp')),
                ('viber', models.CharField(blank=True, default='', help_text='Votre numéro Viber', max_length=20, verbose_name='Viber')),
                ('line', models.CharField(blank=True, default='', help_text='Votre ID LINE', max_length=50, verbose_name='LINE')),
                ('wechat', models.CharField(blank=True, default='', help_text='Votre ID WeChat', max_length=50, verbose_name='WeChat')),
                ('available_hours', models.CharField(default='10h-22h', help_text='Vos heures de disponibilité habituelles', max_length=100, verbose_name='Heures de disponibilité')),
                ('languages', models.JSONField(default=list, help_text='Langues dans lesquelles vous pouvez communiquer', verbose_name='Langues parlées')),
                ('escort', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='contact', to='main.escortprofile', verbose_name="Profil d'escort")),
            ],
            options={
                'verbose_name': 'Contact',
                'verbose_name_plural': 'Contacts',
                'app_label': 'main',
            },
        ),
    ]
