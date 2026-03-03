# Generated manually

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0064_add_unicorn_languages'),
    ]

    operations = [
        migrations.CreateModel(
            name='UnicornSubscription',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('billing_cycle', models.CharField(choices=[('monthly', 'Monthly'), ('yearly', 'Yearly')], default='monthly', help_text='Cycle de facturation (mensuel ou annuel)', max_length=10)),
                ('price_paid', models.DecimalField(decimal_places=2, default=0.0, help_text='Prix payé pour cet abonnement', max_digits=10)),
                ('activated_at', models.DateTimeField(blank=True, help_text="Date d'activation de l'abonnement", null=True)),
                ('expires_at', models.DateTimeField(blank=True, help_text="Date d'expiration de l'abonnement", null=True)),
                ('auto_renew', models.BooleanField(default=True, help_text='Renouvellement automatique')),
                ('is_active', models.BooleanField(default=True, help_text='Abonnement actif')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('plan', models.ForeignKey(blank=True, help_text="Plan d'abonnement actuel", null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='unicorn_subscriptions', to='main.subscriptionplan')),
                ('profile', models.OneToOneField(help_text='Profile Unicorn associé', on_delete=django.db.models.deletion.CASCADE, related_name='subscription', to='main.unicornescortprofile')),
            ],
            options={
                'verbose_name': 'Unicorn Subscription',
                'verbose_name_plural': 'Unicorn Subscriptions',
                'ordering': ['-created_at'],
            },
        ),
    ]

