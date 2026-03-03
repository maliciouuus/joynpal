"""
Unicorn Availability Model
Disponibilités et langues parlées
"""
from django.db import models
from main.models.mixins import TranslatedChoicesMixin
from django.utils.translation import gettext_lazy as _

class UnicornAvailability(TranslatedChoicesMixin, models.Model):
    """
    📍 Disponibilités Unicorn
    Gère les disponibilités et les langues parlées
    """
    
    # Relation avec le profil principal
    profile = models.OneToOneField(
        'UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='availability'
    )
    
    # 🗣️ LANGUAGES
    language_1 = models.CharField(
        max_length=20,
        choices=[
            ('english', 'English'), ('russian', 'Russian'), ('hebrew', 'Hebrew'),
            ('arabic', 'Arabic'), ('french', 'French'), ('spanish', 'Spanish'),
            ('german', 'German'), ('italian', 'Italian'),
        ],
        blank=True,
        help_text="First language"
    )
    
    language_1_level = models.CharField(
        max_length=20,
        choices=[
            ('basic', 'Basic'),
            ('intermediate', 'Intermediate'),
            ('fluent', 'Fluent'),
            ('native', 'Native'),
        ],
        blank=True,
        help_text="First language level"
    )
    
    language_2 = models.CharField(
        max_length=20,
        choices=[
            ('english', 'English'), ('russian', 'Russian'), ('hebrew', 'Hebrew'),
            ('arabic', 'Arabic'), ('french', 'French'), ('spanish', 'Spanish'),
            ('german', 'German'), ('italian', 'Italian'),
        ],
        blank=True,
        help_text="Second language"
    )
    
    language_2_level = models.CharField(
        max_length=20,
        choices=[
            ('basic', 'Basic'),
            ('intermediate', 'Intermediate'),
            ('fluent', 'Fluent'),
            ('native', 'Native'),
        ],
        blank=True,
        help_text="Second language level"
    )
    
    language_3 = models.CharField(
        max_length=20,
        choices=[
            ('english', 'English'), ('russian', 'Russian'), ('hebrew', 'Hebrew'),
            ('arabic', 'Arabic'), ('french', 'French'), ('spanish', 'Spanish'),
            ('german', 'German'), ('italian', 'Italian'),
        ],
        blank=True,
        help_text="Third language"
    )
    
    language_3_level = models.CharField(
        max_length=20,
        choices=[
            ('basic', 'Basic'),
            ('intermediate', 'Intermediate'),
            ('fluent', 'Fluent'),
            ('native', 'Native'),
        ],
        blank=True,
        help_text="Third language level"
    )
    
    class Meta:
        verbose_name = "📍 Unicorn Availability"
        verbose_name_plural = "📍 Unicorn Availabilities"
    
    def __str__(self):
        return f"📍 Availability for {self.profile.escort_name}"
    
    def get_languages(self):
        """Retourne les langues parlées avec leur niveau"""
        languages = []
        if self.language_1:
            languages.append({
                'language': self.get_language_1_display(),
                'level': self.get_language_1_level_display()
            })
        if self.language_2:
            languages.append({
                'language': self.get_language_2_display(),
                'level': self.get_language_2_level_display()
            })
        if self.language_3:
            languages.append({
                'language': self.get_language_3_display(),
                'level': self.get_language_3_level_display()
            })
        return languages
