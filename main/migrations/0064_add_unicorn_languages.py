# Generated manually

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0063_add_two_districts'),
    ]

    operations = [
        migrations.CreateModel(
            name='UnicornLanguages',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('language_1', models.CharField(blank=True, choices=[('', 'Select Language'), ('english', 'English'), ('spanish', 'Spanish'), ('french', 'French'), ('german', 'German'), ('italian', 'Italian'), ('portuguese', 'Portuguese'), ('russian', 'Russian'), ('chinese', 'Chinese'), ('japanese', 'Japanese'), ('korean', 'Korean'), ('arabic', 'Arabic'), ('hebrew', 'Hebrew'), ('hindi', 'Hindi'), ('thai', 'Thai'), ('vietnamese', 'Vietnamese'), ('indonesian', 'Indonesian'), ('malay', 'Malay'), ('tagalog', 'Tagalog (Filipino)'), ('dutch', 'Dutch'), ('swedish', 'Swedish'), ('norwegian', 'Norwegian'), ('danish', 'Danish'), ('finnish', 'Finnish'), ('polish', 'Polish'), ('czech', 'Czech'), ('hungarian', 'Hungarian'), ('romanian', 'Romanian'), ('bulgarian', 'Bulgarian'), ('croatian', 'Croatian'), ('serbian', 'Serbian'), ('slovak', 'Slovak'), ('slovenian', 'Slovenian'), ('lithuanian', 'Lithuanian'), ('latvian', 'Latvian'), ('estonian', 'Estonian'), ('greek', 'Greek'), ('turkish', 'Turkish'), ('persian', 'Persian (Farsi)'), ('urdu', 'Urdu'), ('bengali', 'Bengali'), ('punjabi', 'Punjabi'), ('gujarati', 'Gujarati'), ('marathi', 'Marathi'), ('tamil', 'Tamil'), ('telugu', 'Telugu'), ('kannada', 'Kannada'), ('malayalam', 'Malayalam'), ('swahili', 'Swahili'), ('amharic', 'Amharic'), ('hausa', 'Hausa'), ('yoruba', 'Yoruba'), ('igbo', 'Igbo'), ('zulu', 'Zulu'), ('afrikaans', 'Afrikaans'), ('other', 'Other')], help_text='Primary language', max_length=20)),
                ('language_1_level', models.CharField(blank=True, choices=[('', 'Select Level'), ('native', 'Native'), ('fluent', 'Fluent'), ('intermediate', 'Intermediate'), ('basic', 'Basic')], help_text='Primary language proficiency level', max_length=20)),
                ('language_2', models.CharField(blank=True, choices=[('', 'Select Language'), ('english', 'English'), ('spanish', 'Spanish'), ('french', 'French'), ('german', 'German'), ('italian', 'Italian'), ('portuguese', 'Portuguese'), ('russian', 'Russian'), ('chinese', 'Chinese'), ('japanese', 'Japanese'), ('korean', 'Korean'), ('arabic', 'Arabic'), ('hebrew', 'Hebrew'), ('hindi', 'Hindi'), ('thai', 'Thai'), ('vietnamese', 'Vietnamese'), ('indonesian', 'Indonesian'), ('malay', 'Malay'), ('tagalog', 'Tagalog (Filipino)'), ('dutch', 'Dutch'), ('swedish', 'Swedish'), ('norwegian', 'Norwegian'), ('danish', 'Danish'), ('finnish', 'Finnish'), ('polish', 'Polish'), ('czech', 'Czech'), ('hungarian', 'Hungarian'), ('romanian', 'Romanian'), ('bulgarian', 'Bulgarian'), ('croatian', 'Croatian'), ('serbian', 'Serbian'), ('slovak', 'Slovak'), ('slovenian', 'Slovenian'), ('lithuanian', 'Lithuanian'), ('latvian', 'Latvian'), ('estonian', 'Estonian'), ('greek', 'Greek'), ('turkish', 'Turkish'), ('persian', 'Persian (Farsi)'), ('urdu', 'Urdu'), ('bengali', 'Bengali'), ('punjabi', 'Punjabi'), ('gujarati', 'Gujarati'), ('marathi', 'Marathi'), ('tamil', 'Tamil'), ('telugu', 'Telugu'), ('kannada', 'Kannada'), ('malayalam', 'Malayalam'), ('swahili', 'Swahili'), ('amharic', 'Amharic'), ('hausa', 'Hausa'), ('yoruba', 'Yoruba'), ('igbo', 'Igbo'), ('zulu', 'Zulu'), ('afrikaans', 'Afrikaans'), ('other', 'Other')], help_text='Secondary language', max_length=20)),
                ('language_2_level', models.CharField(blank=True, choices=[('', 'Select Level'), ('native', 'Native'), ('fluent', 'Fluent'), ('intermediate', 'Intermediate'), ('basic', 'Basic')], help_text='Secondary language proficiency level', max_length=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('profile', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='languages', to='main.unicornescortprofile')),
            ],
            options={
                'verbose_name': 'Unicorn Languages',
                'verbose_name_plural': 'Unicorn Languages',
            },
        ),
    ]
