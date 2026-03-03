# Generated migration

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0037_remove_available_hours_only'),
    ]

    operations = [
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='telegram',
            field=models.BooleanField(default=False, help_text='Available on Telegram'),
        ),
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='line',
            field=models.BooleanField(default=False, help_text='Available on Line'),
        ),
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='wechat',
            field=models.BooleanField(default=False, help_text='Available on WeChat'),
        ),
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='whatsapp_id',
            field=models.CharField(blank=True, help_text='WhatsApp ID or phone number', max_length=50),
        ),
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='telegram_id',
            field=models.CharField(blank=True, help_text='Telegram @username', max_length=50),
        ),
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='instagram',
            field=models.URLField(blank=True, help_text='Your Instagram profile'),
        ),
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='preferred_whatsapp',
            field=models.BooleanField(default=False, help_text='Prefer WhatsApp for contact'),
        ),
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='preferred_call',
            field=models.BooleanField(default=False, help_text='Prefer phone calls'),
        ),
    ]