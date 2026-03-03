"""
🦄 Unicorn Escort Filter Form
Formulaire Django propre pour les filtres de recherche
"""
from django import forms
from main.models import Country, City, District
from main.models.unicorn.base import UnicornEscortProfile


class UnicornEscortFilterForm(forms.Form):
    """
    Formulaire de filtrage pour UnicornEscortProfile
    """
    
    # 🎯 CATÉGORIE
    gender = forms.ChoiceField(
        choices=[
            ('', 'All Genders'),
            ('female', 'Female'),
            ('male', 'Male'),
            ('transsexual', 'Transsexual'),
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'filter-select'})
    )
    
    # 🎂 ÂGE
    age_min = forms.IntegerField(
        required=False,
        min_value=18,
        max_value=99,
        widget=forms.NumberInput(attrs={'class': 'filter-input-half', 'placeholder': 'Min', 'min': '18', 'max': '99'})
    )
    
    age_max = forms.IntegerField(
        required=False,
        min_value=18,
        max_value=99,
        widget=forms.NumberInput(attrs={'class': 'filter-input-half', 'placeholder': 'Max', 'min': '18', 'max': '99'})
    )
    
    age_range = forms.MultipleChoiceField(
        choices=[
            ('18-25', '18-25'),
            ('26-30', '26-30'),
            ('31-35', '31-35'),
            ('36-40', '36-40'),
            ('41-50', '41-50'),
            ('50+', '50+'),
        ],
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    # 🌍 LOCALISATION
    country = forms.ModelChoiceField(
        queryset=Country.objects.filter(active=True).order_by('code'),
        required=False,
        empty_label='All Countries',
        widget=forms.Select(attrs={'class': 'filter-select'})
    )
    
    city = forms.ModelChoiceField(
        queryset=City.objects.none(),  # Sera rempli dynamiquement
        required=False,
        empty_label='All Cities',
        widget=forms.Select(attrs={'class': 'filter-select'})
    )
    
    district = forms.ModelChoiceField(
        queryset=District.objects.none(),  # Sera rempli dynamiquement
        required=False,
        empty_label='All Districts',
        widget=forms.Select(attrs={'class': 'filter-select'})
    )
    
    # 🎨 CARACTÉRISTIQUES PHYSIQUES (générées depuis les modèles Unicorn)
    ethnicity = forms.MultipleChoiceField(
        choices=[],  # Sera rempli dynamiquement depuis les modèles
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    hair_color = forms.MultipleChoiceField(
        choices=[],  # Sera rempli dynamiquement depuis les modèles
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    hair_length = forms.MultipleChoiceField(
        choices=[],  # Sera rempli dynamiquement depuis les modèles
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    eye_color = forms.MultipleChoiceField(
        choices=[],  # Sera rempli dynamiquement depuis les modèles
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    # 📏 TAILLE
    height_min = forms.IntegerField(
        required=False,
        min_value=140,
        max_value=200,
        widget=forms.NumberInput(attrs={'class': 'filter-input-half', 'placeholder': 'Min height (cm)'})
    )
    
    height_max = forms.IntegerField(
        required=False,
        min_value=140,
        max_value=200,
        widget=forms.NumberInput(attrs={'class': 'filter-input-half', 'placeholder': 'Max height (cm)'})
    )
    
    height_range = forms.MultipleChoiceField(
        choices=[
            ('155-', 'Under 155cm'),
            ('156-160', '156-160cm'),
            ('161-165', '161-165cm'),
            ('166-170', '166-170cm'),
            ('171-175', '171-175cm'),
            ('176-180', '176-180cm'),
            ('181+', 'Over 181cm'),
        ],
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    # 🍑 SEINS
    breast = forms.MultipleChoiceField(
        choices=[
            ('natural', 'Natural'),
            ('silicone', 'Silicone'),
        ],
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    cup_size = forms.MultipleChoiceField(
        choices=[
            ('A', 'A'),
            ('B', 'B'),
            ('C', 'C'),
            ('D', 'D'),
            ('E', 'E'),
            ('F', 'F'),
            ('G+', 'G+'),
        ],
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    # 💰 SERVICES (via UnicornServices - généré depuis les modèles)
    services = forms.MultipleChoiceField(
        choices=[],  # Sera rempli dynamiquement depuis les modèles
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    # 🗣️ LANGUES (via UnicornAvailability - généré depuis les modèles)
    languages = forms.MultipleChoiceField(
        choices=[],  # Sera rempli dynamiquement depuis les modèles
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    # 📍 DISPONIBILITÉ
    incall = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    outcall = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    # 💰 TARIFS
    price_min = forms.IntegerField(
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'filter-input-half', 'placeholder': 'Min price (€)'})
    )
    
    price_max = forms.IntegerField(
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'filter-input-half', 'placeholder': 'Max price (€)'})
    )
    
    # ✅ STATUTS SPÉCIAUX
    verified = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    creator_certified = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    with_reviews = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    with_videos = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    # 🎯 TRI
    sort_by = forms.ChoiceField(
        choices=[
            ('created_at', 'Newest'),
            ('rating', 'Highest Rated'),
            ('reviews', 'Most Reviews'),
            ('name', 'Name'),
        ],
        required=False,
        initial='created_at',
        widget=forms.Select(attrs={'class': 'filter-select'})
    )
    
    order = forms.ChoiceField(
        choices=[
            ('asc', 'Ascending'),
            ('desc', 'Descending'),
        ],
        required=False,
        initial='desc',
        widget=forms.Select(attrs={'class': 'filter-select'})
    )
    
    def __init__(self, *args, **kwargs):
        """
        Initialise le formulaire avec les querysets dynamiques
        Les choix sont générés depuis les modèles Unicorn pour garantir la cohérence
        """
        country = kwargs.pop('country', None)
        city = kwargs.pop('city', None)
        
        super().__init__(*args, **kwargs)
        
        # Mettre à jour le queryset des villes si un pays est sélectionné
        if country:
            self.fields['city'].queryset = City.objects.filter(
                country=country,
                active=True
            ).order_by('code')
        
        # Mettre à jour le queryset des districts si une ville est sélectionnée
        if city:
            self.fields['district'].queryset = District.objects.filter(
                city=city,
                active=True
            ).order_by('code')
        
        # 🎯 Générer les choix depuis les modèles Unicorn
        from main.services.filter_service import filter_service
        choices = filter_service.get_filter_choices_from_models()
        
        # Mettre à jour les choix des champs
        if 'languages' in choices:
            self.fields['languages'].choices = choices['languages']
        
        if 'services' in choices:
            self.fields['services'].choices = choices['services']
        
        # Mettre à jour les choix des caractéristiques physiques depuis les modèles
        if 'ethnicity' in choices:
            self.fields['ethnicity'].choices = choices['ethnicity']
        
        if 'hair_color' in choices:
            self.fields['hair_color'].choices = choices['hair_color']
        
        if 'hair_length' in choices:
            self.fields['hair_length'].choices = choices['hair_length']
        
        if 'eye_color' in choices:
            self.fields['eye_color'].choices = choices['eye_color']
        
        if 'bust_type' in choices:
            # Mettre à jour le champ 'breast' avec les choix de bust_type
            self.fields['breast'].choices = choices['bust_type']
        
        if 'breast_size' in choices:
            self.fields['cup_size'].choices = choices['breast_size']

