# Generated manually

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0043_add_country_code_only'),
    ]

    operations = [
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='snapchat',
            field=models.BooleanField(default=False, help_text='Available on Snapchat'),
        ),
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='line_id',
            field=models.CharField(blank=True, help_text='Line ID or username', max_length=50),
        ),
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='wechat_id',
            field=models.CharField(blank=True, help_text='WeChat ID or username', max_length=50),
        ),
        migrations.AddField(
            model_name='unicorncontactinfo',
            name='snapchat_id',
            field=models.CharField(blank=True, help_text='Snapchat username', max_length=50),
        ),
    ]