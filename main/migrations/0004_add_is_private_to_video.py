from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('main', '0003_create_escort_statistics'),
    ]

    operations = [
        migrations.AddField(
            model_name='escortvideo',
            name='is_private',
            field=models.BooleanField(
                default=False,
                verbose_name='Vidéo privée',
                help_text='Cette vidéo ne sera visible qu\'après autorisation'
            ),
        ),
    ]
