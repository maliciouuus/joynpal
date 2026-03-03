# Generated manually

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0032_update_unicorn_complete_fields'),
    ]

    operations = [
        migrations.CreateModel(
            name='UnicornContactInfo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('phone', models.CharField(blank=True, max_length=20)),
                ('whatsapp', models.BooleanField(default=False)),
                ('viber', models.BooleanField(default=False)),
                ('website', models.URLField(blank=True)),
                ('available_hours', models.TextField(blank=True)),
            ],
            options={
                'verbose_name': '📞 Unicorn Contact Info',
                'verbose_name_plural': '📞 Unicorn Contact Infos',
            },
        ),
        migrations.CreateModel(
            name='UnicornAppearance',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('hair_color', models.CharField(blank=True, max_length=20)),
                ('hair_length', models.CharField(blank=True, max_length=20)),
                ('bust_size', models.CharField(blank=True, max_length=10)),
                ('height', models.IntegerField(blank=True, null=True)),
                ('weight', models.IntegerField(blank=True, null=True)),
                ('build', models.CharField(blank=True, max_length=20)),
                ('smoker', models.CharField(blank=True, max_length=20)),
            ],
            options={
                'verbose_name': '💄 Unicorn Appearance',
                'verbose_name_plural': '💄 Unicorn Appearances',
            },
        ),
        migrations.CreateModel(
            name='UnicornServices',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('service_owo', models.BooleanField(default=False)),
                ('service_olevel', models.BooleanField(default=False)),
                ('service_cim', models.BooleanField(default=False)),
                ('service_cof', models.BooleanField(default=False)),
                ('service_cob', models.BooleanField(default=False)),
                ('service_swallow', models.BooleanField(default=False)),
                ('service_dfk', models.BooleanField(default=False)),
                ('service_alevel', models.BooleanField(default=False)),
                ('service_anal_rimming', models.BooleanField(default=False)),
                ('service_69', models.BooleanField(default=False)),
                ('service_striptease', models.BooleanField(default=False)),
                ('service_erotic_massage', models.BooleanField(default=False)),
                ('service_golden_shower', models.BooleanField(default=False)),
                ('service_couples', models.BooleanField(default=False)),
                ('service_gfe', models.BooleanField(default=False)),
                ('service_threesome', models.BooleanField(default=False)),
                ('service_foot_fetish', models.BooleanField(default=False)),
                ('service_sex_toys', models.BooleanField(default=False)),
                ('service_extraball', models.BooleanField(default=False)),
                ('service_domination', models.BooleanField(default=False)),
                ('service_lt', models.BooleanField(default=False)),
            ],
            options={
                'verbose_name': '🎯 Unicorn Services',
                'verbose_name_plural': '🎯 Unicorn Services',
            },
        ),
        migrations.CreateModel(
            name='UnicornPricing',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('currency', models.CharField(default='Roses', max_length=10)),
                ('incall_30min', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('incall_1hour', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('incall_2hours', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('incall_3hours', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('incall_6hours', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('incall_12hours', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('incall_24hours', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('outcall_30min', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('outcall_1hour', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('outcall_2hours', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('outcall_3hours', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('outcall_6hours', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('outcall_12hours', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('outcall_24hours', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
            ],
            options={
                'verbose_name': '💰 Unicorn Pricing',
                'verbose_name_plural': '💰 Unicorn Pricings',
            },
        ),
        migrations.CreateModel(
            name='UnicornAvailability',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('incall', models.BooleanField(default=False)),
                ('outcall', models.BooleanField(default=False)),
                ('language_1', models.CharField(blank=True, max_length=20)),
                ('language_1_level', models.CharField(blank=True, max_length=20)),
                ('language_2', models.CharField(blank=True, max_length=20)),
                ('language_2_level', models.CharField(blank=True, max_length=20)),
                ('language_3', models.CharField(blank=True, max_length=20)),
                ('language_3_level', models.CharField(blank=True, max_length=20)),
            ],
            options={
                'verbose_name': '📍 Unicorn Availability',
                'verbose_name_plural': '📍 Unicorn Availabilities',
            },
        ),
        migrations.AddField(
            model_name='unicornavailability',
            name='profile',
            field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='availability', to='main.unicornescortprofile'),
        ),
        migrations.AddField(
            model_name='unicornpricing',
            name='profile',
            field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='pricing', to='main.unicornescortprofile'),
        ),
        migrations.AddField(
            model_name='unicornservices',
            name='profile',
            field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='services', to='main.unicornescortprofile'),
        ),
        migrations.AddField(
            model_name='unicornappearance',
            name='profile',
            field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='appearance', to='main.unicornescortprofile'),
        ),
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='profile',
            field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='contact_info', to='main.unicornescortprofile'),
        ),
    ]