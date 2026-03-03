"""
Migration pour recréer la table EscortPricing avec tous les champs nécessaires.
"""
from django.db import migrations, models
import django.core.validators

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0004_add_is_private_to_video'),
    ]

    operations = [
        migrations.RunSQL(
            "DROP TABLE IF EXISTS main_escortpricing CASCADE;",
            state_operations=[
                migrations.DeleteModel('EscortPricing'),
            ],
        ),
        migrations.CreateModel(
            name='EscortPricing',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('currency', models.CharField(choices=[('EUR', 'Euro (€)'), ('USD', 'Dollar ($)'), ('GBP', 'Livre (£)'), ('CHF', 'Franc suisse (CHF)')], default='EUR', help_text='La devise de vos tarifs', max_length=3, verbose_name='Devise')),
                ('rates', models.JSONField(default=dict, help_text='Vos différents tarifs et durées', verbose_name='Tarifs')),
                ('minimum_rate', models.DecimalField(decimal_places=2, default=0, help_text='Votre tarif minimum', max_digits=10, verbose_name='Tarif minimum')),
                ('maximum_rate', models.DecimalField(decimal_places=2, default=0, help_text='Votre tarif maximum', max_digits=10, verbose_name='Tarif maximum')),
                ('hourly_rate', models.DecimalField(decimal_places=2, default=0, help_text='Votre tarif pour une heure', max_digits=10, verbose_name='Tarif horaire')),
                ('overnight_rate', models.DecimalField(decimal_places=2, default=0, help_text='Votre tarif pour une nuit', max_digits=10, verbose_name='Tarif nuit')),
                ('weekend_rate', models.DecimalField(decimal_places=2, default=0, help_text='Votre tarif pour un weekend', max_digits=10, verbose_name='Tarif weekend')),
                ('weekly_rate', models.DecimalField(decimal_places=2, default=0, help_text='Votre tarif pour une semaine', max_digits=10, verbose_name='Tarif semaine')),
                ('deposit_required', models.BooleanField(default=False, help_text='Demandez-vous un acompte ?', verbose_name='Acompte requis')),
                ('deposit_amount', models.IntegerField(default=0, help_text='Montant de l\'acompte en pourcentage', validators=[django.core.validators.MinValueValidator(0), django.core.validators.MaxValueValidator(100)], verbose_name='Montant de l\'acompte')),
                ('payment_methods', models.JSONField(default=list, help_text='Moyens de paiement acceptés', verbose_name='Moyens de paiement')),
                ('cancellation_policy', models.CharField(choices=[('flexible', 'Flexible'), ('moderate', 'Modérée'), ('strict', 'Stricte')], default='flexible', help_text='Votre politique en cas d\'annulation', max_length=50, verbose_name='Politique d\'annulation')),
                ('refund_policy', models.CharField(choices=[('flexible', 'Flexible'), ('moderate', 'Modérée'), ('strict', 'Stricte')], default='flexible', help_text='Votre politique de remboursement', max_length=50, verbose_name='Politique de remboursement')),
                ('escort', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='pricing', to='main.escortprofile', verbose_name='Profil d\'escort')),
            ],
            options={
                'verbose_name': 'Tarifs',
                'verbose_name_plural': 'Tarifs',
                'app_label': 'main',
            },
        ),
    ]
