# Generated manually for UnicornLocation model

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0054_remove_whatsapp_id'),
    ]

    operations = [
        migrations.CreateModel(
            name='UnicornLocation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('country', models.CharField(default='Israel', help_text='Country where you provide services', max_length=100)),
                ('city', models.CharField(help_text='Main city where you provide services', max_length=100)),
                ('district', models.CharField(blank=True, default='', help_text='District or area within the city', max_length=100)),
                ('incall', models.BooleanField(default=True, help_text='You provide incall services (clients come to you)')),
                ('outcall', models.BooleanField(default=True, help_text='You provide outcall services (you go to clients)')),
                ('travel_available', models.BooleanField(default=False, help_text='You are available for travel to other cities')),
                ('travel_cities', models.TextField(blank=True, default='', help_text='Cities where you can travel (comma-separated)')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('profile', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='location', to='main.unicornescortprofile')),
            ],
            options={
                'verbose_name': '📍 Unicorn Location',
                'verbose_name_plural': '📍 Unicorn Locations',
            },
        ),
    ]
