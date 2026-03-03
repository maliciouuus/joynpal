"""
🗣️ Unicorn Languages Model
"""
from django.db import models
from main.models.mixins import TranslatedChoicesMixin
from django.utils.translation import gettext_lazy as _


class UnicornLanguages(TranslatedChoicesMixin, models.Model):
    """
    🗣️ Languages spoken by the escort
    """
    profile = models.OneToOneField(
        'UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='languages'
    )
    
    # Primary Language
    language_1 = models.CharField(
        max_length=20,
        choices=[
            ('', 'Select Language'),
            ('english', 'English'),
            ('spanish', 'Spanish'),
            ('french', 'French'),
            ('german', 'German'),
            ('italian', 'Italian'),
            ('portuguese', 'Portuguese'),
            ('russian', 'Russian'),
            ('chinese', 'Chinese'),
            ('japanese', 'Japanese'),
            ('korean', 'Korean'),
            ('arabic', 'Arabic'),
            ('hebrew', 'Hebrew'),
            ('hindi', 'Hindi'),
            ('thai', 'Thai'),
            ('vietnamese', 'Vietnamese'),
            ('indonesian', 'Indonesian'),
            ('malay', 'Malay'),
            ('tagalog', 'Tagalog (Filipino)'),
            ('dutch', 'Dutch'),
            ('swedish', 'Swedish'),
            ('norwegian', 'Norwegian'),
            ('danish', 'Danish'),
            ('finnish', 'Finnish'),
            ('polish', 'Polish'),
            ('czech', 'Czech'),
            ('hungarian', 'Hungarian'),
            ('romanian', 'Romanian'),
            ('bulgarian', 'Bulgarian'),
            ('croatian', 'Croatian'),
            ('serbian', 'Serbian'),
            ('slovak', 'Slovak'),
            ('slovenian', 'Slovenian'),
            ('lithuanian', 'Lithuanian'),
            ('latvian', 'Latvian'),
            ('estonian', 'Estonian'),
            ('greek', 'Greek'),
            ('turkish', 'Turkish'),
            ('persian', 'Persian (Farsi)'),
            ('urdu', 'Urdu'),
            ('bengali', 'Bengali'),
            ('punjabi', 'Punjabi'),
            ('gujarati', 'Gujarati'),
            ('marathi', 'Marathi'),
            ('tamil', 'Tamil'),
            ('telugu', 'Telugu'),
            ('kannada', 'Kannada'),
            ('malayalam', 'Malayalam'),
            ('swahili', 'Swahili'),
            ('amharic', 'Amharic'),
            ('hausa', 'Hausa'),
            ('yoruba', 'Yoruba'),
            ('igbo', 'Igbo'),
            ('zulu', 'Zulu'),
            ('afrikaans', 'Afrikaans'),
            ('other', 'Other'),
        ],
        blank=True,
        help_text="Primary language"
    )
    
    language_1_level = models.CharField(
        max_length=20,
        choices=[
            ('', 'Select Level'),
            ('native', 'Native'),
            ('fluent', 'Fluent'),
            ('intermediate', 'Intermediate'),
            ('basic', 'Basic'),
        ],
        blank=True,
        help_text="Primary language proficiency level"
    )
    
    # Secondary Language
    language_2 = models.CharField(
        max_length=20,
        choices=[
            ('', 'Select Language'),
            ('english', 'English'),
            ('spanish', 'Spanish'),
            ('french', 'French'),
            ('german', 'German'),
            ('italian', 'Italian'),
            ('portuguese', 'Portuguese'),
            ('russian', 'Russian'),
            ('chinese', 'Chinese'),
            ('japanese', 'Japanese'),
            ('korean', 'Korean'),
            ('arabic', 'Arabic'),
            ('hebrew', 'Hebrew'),
            ('hindi', 'Hindi'),
            ('thai', 'Thai'),
            ('vietnamese', 'Vietnamese'),
            ('indonesian', 'Indonesian'),
            ('malay', 'Malay'),
            ('tagalog', 'Tagalog (Filipino)'),
            ('dutch', 'Dutch'),
            ('swedish', 'Swedish'),
            ('norwegian', 'Norwegian'),
            ('danish', 'Danish'),
            ('finnish', 'Finnish'),
            ('polish', 'Polish'),
            ('czech', 'Czech'),
            ('hungarian', 'Hungarian'),
            ('romanian', 'Romanian'),
            ('bulgarian', 'Bulgarian'),
            ('croatian', 'Croatian'),
            ('serbian', 'Serbian'),
            ('slovak', 'Slovak'),
            ('slovenian', 'Slovenian'),
            ('lithuanian', 'Lithuanian'),
            ('latvian', 'Latvian'),
            ('estonian', 'Estonian'),
            ('greek', 'Greek'),
            ('turkish', 'Turkish'),
            ('persian', 'Persian (Farsi)'),
            ('urdu', 'Urdu'),
            ('bengali', 'Bengali'),
            ('punjabi', 'Punjabi'),
            ('gujarati', 'Gujarati'),
            ('marathi', 'Marathi'),
            ('tamil', 'Tamil'),
            ('telugu', 'Telugu'),
            ('kannada', 'Kannada'),
            ('malayalam', 'Malayalam'),
            ('swahili', 'Swahili'),
            ('amharic', 'Amharic'),
            ('hausa', 'Hausa'),
            ('yoruba', 'Yoruba'),
            ('igbo', 'Igbo'),
            ('zulu', 'Zulu'),
            ('afrikaans', 'Afrikaans'),
            ('other', 'Other'),
        ],
        blank=True,
        help_text="Secondary language"
    )
    
    language_2_level = models.CharField(
        max_length=20,
        choices=[
            ('', 'Select Level'),
            ('native', 'Native'),
            ('fluent', 'Fluent'),
            ('intermediate', 'Intermediate'),
            ('basic', 'Basic'),
        ],
        blank=True,
        help_text="Secondary language proficiency level"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Unicorn Languages"
        verbose_name_plural = "Unicorn Languages"
    
    def __str__(self):
        languages = []
        if self.language_1:
            languages.append(f"{self.get_language_1_display()} ({self.get_language_1_level_display()})")
        if self.language_2:
            languages.append(f"{self.get_language_2_display()} ({self.get_language_2_level_display()})")
        return ", ".join(languages) if languages else "No languages"
