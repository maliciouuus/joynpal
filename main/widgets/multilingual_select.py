"""
Widget personnalisé pour les sélections multilingues.
"""
from django import forms
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _


class MultilingualSelectWidget(forms.Select):
    """
    Widget Select qui traduit automatiquement les choix selon la langue actuelle.
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.translations = self._load_translations()
    
    def _load_translations(self):
        """
        Charge les traductions pour la langue actuelle.
        """
        current_lang = get_language() or 'en'
        # Normaliser le code de langue (en-us -> en, fr-fr -> fr, etc.)
        if '-' in current_lang:
            current_lang = current_lang.split('-')[0]
        
        # Dictionnaire des traductions selon la langue
        translations = {
            'en': {
                'gender_female': 'Female',
                'gender_male': 'Male',
                'gender_trans': 'Trans',
                'ethnicity_asian': 'Asian',
                'ethnicity_black': 'Black',
                'ethnicity_caucasian': 'Caucasian',
                'ethnicity_latin': 'Latin',
                'ethnicity_indian': 'Indian',
                'ethnicity_arabian': 'Arabian',
                'ethnicity_mixed': 'Mixed',
                'nationality_israeli': 'Israeli',
                'nationality_russian': 'Russian',
                'nationality_ukrainian': 'Ukrainian',
                'nationality_american': 'American',
                'nationality_british': 'British',
                'nationality_french': 'French',
                'nationality_german': 'German',
                'nationality_italian': 'Italian',
                'nationality_spanish': 'Spanish',
                'nationality_canadian': 'Canadian',
                'nationality_australian': 'Australian',
                'nationality_brazilian': 'Brazilian',
                'nationality_argentine': 'Argentine',
                'nationality_colombian': 'Colombian',
                'nationality_mexican': 'Mexican',
                'nationality_chinese': 'Chinese',
                'nationality_japanese': 'Japanese',
                'nationality_korean': 'Korean',
                'nationality_thai': 'Thai',
                'nationality_indian': 'Indian',
                'nationality_arab': 'Arab',
                'nationality_turkish': 'Turkish',
                'nationality_iranian': 'Iranian',
                'nationality_ethiopian': 'Ethiopian',
                'nationality_moroccan': 'Moroccan',
                'nationality_tunisian': 'Tunisian',
                'nationality_egyptian': 'Egyptian',
                'nationality_lebanese': 'Lebanese',
                'nationality_jordanian': 'Jordanian',
                'nationality_syrian': 'Syrian',
                'nationality_other': 'Other',
                'lifestyle_yes': 'Yes',
                'lifestyle_no': 'No',
                'lifestyle_occasionally': 'Occasionally',
                'orientation_heterosexual': 'Heterosexual',
                'orientation_bisexual': 'Bisexual',
                'orientation_homosexual': 'Homosexual',
            },
            'ru': {
                'gender_female': 'Женщина',
                'gender_male': 'Мужчина',
                'gender_trans': 'Транс',
                'ethnicity_asian': 'Азиат',
                'ethnicity_black': 'Чернокожий',
                'ethnicity_caucasian': 'Европеоид',
                'ethnicity_latin': 'Латиноамериканец',
                'ethnicity_indian': 'Индиец',
                'ethnicity_arabian': 'Араб',
                'ethnicity_mixed': 'Смешанный',
                'nationality_israeli': 'Израильтянин',
                'nationality_russian': 'Русский',
                'nationality_ukrainian': 'Украинец',
                'nationality_american': 'Американец',
                'nationality_british': 'Британец',
                'nationality_french': 'Француз',
                'nationality_german': 'Немец',
                'nationality_italian': 'Итальянец',
                'nationality_spanish': 'Испанец',
                'nationality_canadian': 'Канадец',
                'nationality_australian': 'Австралиец',
                'nationality_brazilian': 'Бразилец',
                'nationality_argentine': 'Аргентинец',
                'nationality_colombian': 'Колумбиец',
                'nationality_mexican': 'Мексиканец',
                'nationality_chinese': 'Китаец',
                'nationality_japanese': 'Японец',
                'nationality_korean': 'Кореец',
                'nationality_thai': 'Таец',
                'nationality_indian': 'Индиец',
                'nationality_arab': 'Араб',
                'nationality_turkish': 'Турок',
                'nationality_iranian': 'Иранец',
                'nationality_ethiopian': 'Эфиоп',
                'nationality_moroccan': 'Марокканец',
                'nationality_tunisian': 'Тунисец',
                'nationality_egyptian': 'Египтянин',
                'nationality_lebanese': 'Ливанец',
                'nationality_jordanian': 'Иорданец',
                'nationality_syrian': 'Сириец',
                'nationality_other': 'Другой',
                'lifestyle_yes': 'Да',
                'lifestyle_no': 'Нет',
                'lifestyle_occasionally': 'Иногда',
                'orientation_heterosexual': 'Гетеросексуал',
                'orientation_bisexual': 'Бисексуал',
                'orientation_homosexual': 'Гомосексуал',
            },
            'he': {
                'gender_female': 'נקבה',
                'gender_male': 'זכר',
                'gender_trans': 'טרנס',
                'ethnicity_asian': 'אסייתי',
                'ethnicity_black': 'שחור',
                'ethnicity_caucasian': 'לבן',
                'ethnicity_latin': 'לטיני',
                'ethnicity_indian': 'הודי',
                'ethnicity_arabian': 'ערבי',
                'ethnicity_mixed': 'מעורב',
                'nationality_israeli': 'ישראלי',
                'nationality_russian': 'רוסי',
                'nationality_ukrainian': 'אוקראיני',
                'nationality_american': 'אמריקאי',
                'nationality_british': 'בריטי',
                'nationality_french': 'צרפתי',
                'nationality_german': 'גרמני',
                'nationality_italian': 'איטלקי',
                'nationality_spanish': 'ספרדי',
                'nationality_canadian': 'קנדי',
                'nationality_australian': 'אוסטרלי',
                'nationality_brazilian': 'ברזילאי',
                'nationality_argentine': 'ארגנטינאי',
                'nationality_colombian': 'קולומביאני',
                'nationality_mexican': 'מקסיקני',
                'nationality_chinese': 'סיני',
                'nationality_japanese': 'יפני',
                'nationality_korean': 'קוריאני',
                'nationality_thai': 'תאי',
                'nationality_indian': 'הודי',
                'nationality_arab': 'ערבי',
                'nationality_turkish': 'טורקי',
                'nationality_iranian': 'איראני',
                'nationality_ethiopian': 'אתיופי',
                'nationality_moroccan': 'מרוקאי',
                'nationality_tunisian': 'תוניסאי',
                'nationality_egyptian': 'מצרי',
                'nationality_lebanese': 'לבנוני',
                'nationality_jordanian': 'ירדני',
                'nationality_syrian': 'סורי',
                'nationality_other': 'אחר',
                'lifestyle_yes': 'כן',
                'lifestyle_no': 'לא',
                'lifestyle_occasionally': 'לפעמים',
                'orientation_heterosexual': 'הטרוסקסואל',
                'orientation_bisexual': 'ביסקסואל',
                'orientation_homosexual': 'הומוסקסואל',
            },
            'ar': {
                'gender_female': 'أنثى',
                'gender_male': 'ذكر',
                'gender_trans': 'عابر',
                'ethnicity_asian': 'آسيوي',
                'ethnicity_black': 'أسود',
                'ethnicity_caucasian': 'أبيض',
                'ethnicity_latin': 'لاتيني',
                'ethnicity_indian': 'هندي',
                'ethnicity_arabian': 'عربي',
                'ethnicity_mixed': 'مختلط',
                'nationality_israeli': 'إسرائيلي',
                'nationality_russian': 'روسي',
                'nationality_ukrainian': 'أوكراني',
                'nationality_american': 'أمريكي',
                'nationality_british': 'بريطاني',
                'nationality_french': 'فرنسي',
                'nationality_german': 'ألماني',
                'nationality_italian': 'إيطالي',
                'nationality_spanish': 'إسباني',
                'nationality_canadian': 'كندي',
                'nationality_australian': 'أسترالي',
                'nationality_brazilian': 'برازيلي',
                'nationality_argentine': 'أرجنتيني',
                'nationality_colombian': 'كولومبي',
                'nationality_mexican': 'مكسيكي',
                'nationality_chinese': 'صيني',
                'nationality_japanese': 'ياباني',
                'nationality_korean': 'كوري',
                'nationality_thai': 'تايلندي',
                'nationality_indian': 'هندي',
                'nationality_arab': 'عربي',
                'nationality_turkish': 'تركي',
                'nationality_iranian': 'إيراني',
                'nationality_ethiopian': 'إثيوبي',
                'nationality_moroccan': 'مغربي',
                'nationality_tunisian': 'تونسي',
                'nationality_egyptian': 'مصري',
                'nationality_lebanese': 'لبناني',
                'nationality_jordanian': 'أردني',
                'nationality_syrian': 'سوري',
                'nationality_other': 'آخر',
                'lifestyle_yes': 'نعم',
                'lifestyle_no': 'لا',
                'lifestyle_occasionally': 'أحياناً',
                'orientation_heterosexual': 'مغاير',
                'orientation_bisexual': 'ثنائي الجنس',
                'orientation_homosexual': 'مثلي',
            }
        }
        
        return translations.get(current_lang, translations['en'])
    
    def render_options(self, choices, selected_choices):
        """
        Génère les options avec traduction.
        """
        # Traduire tous les choix
        translated_choices = []
        for value, label in choices:
            if isinstance(label, str) and '_' in label:
                translated_label = self.translations.get(label, label)
            else:
                translated_label = label
            translated_choices.append((value, translated_label))
        
        # Utiliser les choix traduits
        return super().render_options(translated_choices, selected_choices)
    
    def format_value(self, value):
        """
        Formate la valeur sélectionnée avec traduction.
        """
        if value is None:
            return ''
        
        # Trouver le label correspondant à la valeur
        for choice_value, choice_label in self.choices:
            if choice_value == value:
                if isinstance(choice_label, str) and '_' in choice_label:
                    return self.translations.get(choice_label, choice_label)
                return choice_label
        
        return value