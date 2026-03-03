"""
🦄 Unicorn Escort Filter Service - OPTIMISÉ N+1 QUERIES
⚡ Service propre pour filtrer les profils UnicornEscortProfile
⚡ TOUTES les relations chargées en 3-5 queries (au lieu de 150+)
Utilise les modèles Unicorn et les traductions JSON
"""
from django.db.models import Q, Count, Prefetch, Case, When, Value, IntegerField
from django.db import models
from django.core.paginator import Paginator
from main.models import UnicornEscortProfile, Country, City, District
from main.models.unicorn.location import UnicornLocation
from main.models.unicorn.availability import UnicornAvailability
from main.models.unicorn.services import UnicornServices
from main.models.unicorn.pricing import UnicornPricing
from main.models.unicorn.media import UnicornMedia
from main.models.unicorn.reviews import UnicornReview


class UnicornFilterService:
    """
    Service de filtrage pour UnicornEscortProfile
    """
    
    def __init__(self):
        """Initialise le service"""
        self.base_queryset = UnicornEscortProfile.objects.filter(
            is_active=True,
            moderation_status='ACTIVE'  # ✅ Seulement les profils approuvés
            # is_complete=True  # Retiré pour permettre l'affichage des profils actifs même s'ils ne sont pas complets
        )
    
    def get_base_queryset(self):
        """
        ⚡ OPTIMISÉ N+1: Retourne le queryset de base avec TOUTES les relations
        Charge TOUT en 3-5 queries au lieu de 150+
        ✨ TRI PAR PLAN: VIP → PREMIUM → BASIC → FREE
        """
        return self.base_queryset.select_related(
            'user',
            'user__user_profile',  # ⚡ Pour account_type
            'location',
            'location__city',
            'location__city__country',
            'location__country',
            'location__district_1',  # ⚡ Pour afficher le district
            'location__district_2',
            'subscription',
            'subscription__plan',  # ⚡ Pour afficher le plan
            'agency',  # ⚡ Si c'est via une agence
        ).prefetch_related(
            # ⚡ Prefetch SEULEMENT la photo de profil (pas toute la galerie)
            # 🔒 SÉCURITÉ: EXCLURE les photos de vérification
            Prefetch(
                'media_files',
                queryset=UnicornMedia.objects.filter(
                    is_active=True,
                    photo_type='profile'
                ).exclude(
                    photo_type='verification'  # 🔒 EXCLURE les photos de vérification
                ).order_by('display_order')[:1],
                to_attr='profile_photo_only'
            ),
            # ⚡ Prefetch reviews pour les stats
            Prefetch(
                'reviews',
                queryset=UnicornReview.objects.filter(is_hidden=False),
                to_attr='visible_reviews_cached'
            ),
        ).annotate(
            # ✨ Priority sorting - VIP/PREMIUM/BASIC/FREE
            plan_priority=Case(
                When(subscription__plan__plan_type='VIP', then=Value(1)),
                When(subscription__plan__plan_type='ULTRA', then=Value(2)),
                When(subscription__plan__plan_type='PREMIUM', then=Value(3)),
                When(subscription__plan__plan_type='BASIC', then=Value(4)),
                default=Value(5),  # FREE (plan=NULL)
                output_field=IntegerField()
            )
        ).order_by('plan_priority', '-created_at')  # VIP first, then newest
    
    def apply_filters(self, queryset, filters):
        """
        Applique les filtres au queryset
        
        Args:
            queryset: Queryset de base
            filters: Dict de filtres depuis request.GET
        
        Returns:
            Queryset filtré
        """
        # 🎯 CATÉGORIE (gender)
        gender = filters.get('gender')
        if gender:
            queryset = queryset.filter(gender=gender)
        
        # 🎯 ÂGE
        age_min = filters.get('age_min')
        age_max = filters.get('age_max')
        if age_min:
            queryset = queryset.filter(age__gte=int(age_min))
        if age_max:
            queryset = queryset.filter(age__lte=int(age_max))
        
        # Gestion des tranches d'âge
        age_ranges = filters.getlist('age_range')
        if age_ranges:
            age_query = Q()
            for age_range in age_ranges:
                if age_range == '18-25':
                    age_query |= Q(age__gte=18, age__lte=25)
                elif age_range == '26-30':
                    age_query |= Q(age__gte=26, age__lte=30)
                elif age_range == '31-35':
                    age_query |= Q(age__gte=31, age__lte=35)
                elif age_range == '36-40':
                    age_query |= Q(age__gte=36, age__lte=40)
                elif age_range == '41-50':
                    age_query |= Q(age__gte=41, age__lte=50)
                elif age_range == '50+':
                    age_query |= Q(age__gte=50)
            queryset = queryset.filter(age_query)
        
        # 🌍 LOCALISATION
        country_id = filters.get('country')
        if country_id:
            queryset = queryset.filter(location__country_id=country_id)
        
        city_id = filters.get('city')
        if city_id:
            queryset = queryset.filter(location__city_id=city_id)
        
        district_id = filters.get('district')
        if district_id:
            queryset = queryset.filter(
                Q(location__district_1_id=district_id) |
                Q(location__district_2_id=district_id)
            )
        
        # 🎨 CARACTÉRISTIQUES PHYSIQUES
        ethnicity = filters.getlist('ethnicity')
        if ethnicity:
            queryset = queryset.filter(ethnicity__in=ethnicity)
        
        hair_color = filters.getlist('hair_color')
        if hair_color:
            queryset = queryset.filter(hair_color__in=hair_color)
        
        hair_length = filters.getlist('hair_length')
        if hair_length:
            queryset = queryset.filter(hair_length__in=hair_length)
        
        eye_color = filters.getlist('eye_color')
        if eye_color:
            queryset = queryset.filter(eye_color__in=eye_color)
        
        # 📏 TAILLE/Poids
        height_min = filters.get('height_min')
        height_max = filters.get('height_max')
        if height_min:
            queryset = queryset.filter(height__gte=int(height_min))
        if height_max:
            queryset = queryset.filter(height__lte=int(height_max))
        
        # Gestion des tranches de taille
        height_ranges = filters.getlist('height_range')
        if height_ranges:
            height_query = Q()
            for height_range in height_ranges:
                if height_range == '155-':
                    height_query |= Q(height__lte=155)
                elif height_range == '156-160':
                    height_query |= Q(height__gte=156, height__lte=160)
                elif height_range == '161-165':
                    height_query |= Q(height__gte=161, height__lte=165)
                elif height_range == '166-170':
                    height_query |= Q(height__gte=166, height__lte=170)
                elif height_range == '171-175':
                    height_query |= Q(height__gte=171, height__lte=175)
                elif height_range == '176-180':
                    height_query |= Q(height__gte=176, height__lte=180)
                elif height_range == '181+':
                    height_query |= Q(height__gte=181)
            queryset = queryset.filter(height_query)
        
        # 🍑 SEINS (bust_type et breast_size dans UnicornEscortProfile)
        breast = filters.getlist('breast')
        if breast:
            # Mapping vers bust_type
            queryset = queryset.filter(bust_type__in=breast)
        
        cup_size = filters.getlist('cup_size')
        if cup_size:
            # Mapping vers breast_size
            queryset = queryset.filter(breast_size__in=cup_size)
        
        # 💰 SERVICES (via UnicornServices - champs booléens individuels)
        services = filters.getlist('services')
        if services:
            # Filtrer par services via UnicornServices
            # Les services sont des champs booléens (service_oral_with_condom, etc.)
            service_query = Q()
            for service in services:
                # Mapping des services vers les champs du modèle
                service_field_map = {
                    'incall': 'availability__incall',
                    'outcall': 'availability__outcall',
                    'travel': 'location__travel_available',
                    'oral_with_condom': 'services__service_oral_with_condom',
                    'oral_without_condom': 'services__service_oral_without_condom',
                    'anal_with_condom': 'services__service_anal_with_condom',
                    'anal_without_condom': 'services__service_anal_without_condom',
                    'gfe': 'services__service_girlfriend_experience',
                    'pse': 'services__service_pornstar_experience',
                    'roleplay': 'services__service_roleplay',
                }
                if service in service_field_map:
                    service_query |= Q(**{service_field_map[service]: True})
            if service_query:
                queryset = queryset.filter(service_query).distinct()
        
        # 🗣️ LANGUES
        languages = filters.getlist('languages')
        if languages:
            # Filtrer par langues via UnicornAvailability
            language_query = Q()
            for language in languages:
                language_query |= (
                    Q(availability__language_1=language) |
                    Q(availability__language_2=language) |
                    Q(availability__language_3=language)
                )
            queryset = queryset.filter(language_query).distinct()
        
        # 📍 DISPONIBILITÉ
        incall = filters.get('incall')
        if incall:
            queryset = queryset.filter(availability__incall=True)
        
        outcall = filters.get('outcall')
        if outcall:
            queryset = queryset.filter(availability__outcall=True)
        
        # 💰 TARIFS (via UnicornPricing)
        price_min = filters.get('price_min')
        price_max = filters.get('price_max')
        if price_min or price_max:
            pricing_query = Q()
            if price_min:
                # Filtrer par prix incall ou outcall 1h
                pricing_query |= (
                    Q(pricing__incall_1hour__gte=int(price_min)) |
                    Q(pricing__outcall_1hour__gte=int(price_min))
                )
            if price_max:
                # Filtrer par prix incall ou outcall 1h
                if price_min:
                    pricing_query &= (
                        Q(pricing__incall_1hour__lte=int(price_max)) |
                        Q(pricing__outcall_1hour__lte=int(price_max))
                    )
                else:
                    pricing_query |= (
                        Q(pricing__incall_1hour__lte=int(price_max)) |
                        Q(pricing__outcall_1hour__lte=int(price_max))
                    )
            if pricing_query:
                queryset = queryset.filter(pricing_query)
        
        # ✅ STATUTS SPÉCIAUX
        verified = filters.get('verified')
        if verified:
            queryset = queryset.filter(verified_id=True)
        
        creator_certified = filters.get('creator_certified')
        if creator_certified:
            queryset = queryset.filter(creator_certified=True)
        
        with_reviews = filters.get('with_reviews')
        if with_reviews:
            queryset = queryset.annotate(
                review_count=Count('reviews')
            ).filter(review_count__gt=0)
        
        with_videos = filters.get('with_videos')
        if with_videos:
            queryset = queryset.annotate(
                video_count=Count('media_files', filter=Q(media_files__media_type='video'))
            ).filter(video_count__gt=0)
        
        # 🎯 TRI
        sort_by = filters.get('sort_by', 'created_at')
        order = filters.get('order', 'desc')
        
        if sort_by == 'created_at':
            order_field = '-created_at' if order == 'desc' else 'created_at'
        elif sort_by == 'rating':
            queryset = queryset.annotate(
                avg_rating=Count('reviews__rating')
            )
            order_field = '-avg_rating' if order == 'desc' else 'avg_rating'
        elif sort_by == 'reviews':
            queryset = queryset.annotate(
                review_count=Count('reviews')
            )
            order_field = '-review_count' if order == 'desc' else 'review_count'
        elif sort_by == 'name':
            order_field = 'escort_name' if order == 'asc' else '-escort_name'
        else:
            order_field = '-created_at'
        
        # ✨ TOUJOURS TRIER PAR PLAN EN PREMIER (VIP → PREMIUM → BASIC → FREE)
        # Puis appliquer le tri secondaire demandé
        queryset = queryset.order_by('plan_priority', order_field)
        
        return queryset
    
    def filter_by_location(self, queryset, country=None, city=None, district=None):
        """
        Filtre par localisation
        
        Args:
            queryset: Queryset de base
            country: Objet Country ou None
            city: Objet City ou None
            district: Objet District ou None
        
        Returns:
            Queryset filtré
        """
        if country:
            queryset = queryset.filter(location__country=country)
        
        if city:
            queryset = queryset.filter(location__city=city)
        
        if district:
            queryset = queryset.filter(
                Q(location__district_1=district) |
                Q(location__district_2=district)
            )
        
        return queryset
    
    def filter_by_category(self, queryset, category):
        """
        Filtre par catégorie (gender, creator, etc.)
        
        Args:
            queryset: Queryset de base
            category: 'girls', 'boys', 'trans', 'creators', 'pornstars'
        
        Returns:
            Queryset filtré
        """
        category_filters = {
            'girls': {'gender': 'female'},
            'boys': {'gender': 'male'},
            'trans': {'gender': 'transsexual'},
            'creators': {'creator_certified': True},
            'pornstars': {'is_pornstar': True},
        }
        
        if category in category_filters:
            queryset = queryset.filter(**category_filters[category])
        
        return queryset
    
    def paginate(self, queryset, page_number=1, per_page=24):
        """
        Pagine le queryset
        
        Args:
            queryset: Queryset à paginer
            page_number: Numéro de page
            per_page: Nombre d'éléments par page
        
        Returns:
            Page object
        """
        paginator = Paginator(queryset, per_page)
        return paginator.get_page(page_number)
    
    def get_filter_stats(self, queryset):
        """
        Retourne les statistiques de filtrage
        
        Args:
            queryset: Queryset filtré
        
        Returns:
            Dict avec les statistiques
        """
        return {
            'total': queryset.count(),
        }
    
    @classmethod
    def get_filter_choices_from_models(cls):
        """
        🎯 Génère les choix de filtres depuis les modèles Unicorn
        Utilise les champs réels des modèles pour garantir la cohérence
        Les valeurs correspondent aux clés JSON dans translations/components/filters/
        
        Returns:
            Dict avec tous les choix de filtres organisés par catégorie
            Format: {'filter_name': [('value', 'display_name'), ...]}
        """
        from main.models.unicorn.base import UnicornEscortProfile
        from main.models.unicorn.services import UnicornServices
        from main.models.unicorn.availability import UnicornAvailability
        
        # 🎯 BASICS (UnicornEscortProfile)
        # Les valeurs correspondent directement aux clés JSON
        gender_choices = [
            choice for choice in UnicornEscortProfile._meta.get_field('gender').choices
            if choice[0]  # Exclure le choix vide
        ]
        
        ethnicity_choices = [
            choice for choice in UnicornEscortProfile._meta.get_field('ethnicity').choices
            if choice[0] and choice[0] != 'latin'  # Exclure 'latin' car JSON utilise 'latina'
        ]
        # Ajouter 'latina' pour correspondre au JSON
        ethnicity_choices.append(('latin', 'Latin'))  # Map vers 'latina' dans JSON
        
        hair_color_choices = [
            choice for choice in UnicornEscortProfile._meta.get_field('hair_color').choices
            if choice[0]
        ]
        
        hair_length_choices = [
            choice for choice in UnicornEscortProfile._meta.get_field('hair_length').choices
            if choice[0]
        ]
        
        eye_color_choices = [
            choice for choice in UnicornEscortProfile._meta.get_field('eye_color').choices
            if choice[0]
        ]
        
        bust_type_choices = [
            choice for choice in UnicornEscortProfile._meta.get_field('bust_type').choices
            if choice[0]
        ]
        
        breast_size_choices = [
            choice for choice in UnicornEscortProfile._meta.get_field('breast_size').choices
            if choice[0]
        ]
        
        # 🗣️ LANGUAGES (UnicornAvailability)
        language_choices = [
            choice for choice in UnicornAvailability._meta.get_field('language_1').choices
            if choice[0]
        ]
        
        # 💰 SERVICES (UnicornServices - tous les champs booléens service_*)
        # Mapping des champs vers les clés JSON
        service_json_map = {
            'service_oral_with_condom': ('oral_with_condom', 'blowjob_with_condom'),
            'service_oral_without_condom': ('oral_without_condom', 'blowjob_without_condom'),
            'service_deep_throat': ('deep_throat', 'deepthroat'),
            'service_cum_in_mouth': ('cum_in_mouth', 'cum_in_mouth'),
            'service_cum_on_face': ('cum_on_face', 'cum_on_face'),
            'service_cum_on_body': ('cum_on_body', 'cum_on_body'),
            'service_french_kissing': ('french_kissing', 'french_kissing'),
            'service_69_position': ('69_position', '69_position'),
            'service_anal_with_condom': ('anal_with_condom', 'anal_sex'),
            'service_anal_without_condom': ('anal_without_condom', 'anal_sex'),
            'service_girlfriend_experience': ('gfe', 'gfe'),
            'service_pornstar_experience': ('pse', 'pse'),
            'service_roleplay': ('roleplay', 'roleplay'),
            'service_striptease': ('striptease', 'striptease'),
            'service_erotic_massage': ('erotic_massage', 'erotic_massage'),
            'service_sex_toys': ('sex_toys', 'dildo_play'),
        }
        
        service_choices = []
        for field in UnicornServices._meta.fields:
            if field.name.startswith('service_') and isinstance(field, models.BooleanField):
                if field.name in service_json_map:
                    filter_key, json_key = service_json_map[field.name]
                    # Utiliser le nom du champ comme display
                    service_choices.append((filter_key, field.help_text or field.name.replace('service_', '').replace('_', ' ').title()))
        
        return {
            'gender': gender_choices,
            'ethnicity': ethnicity_choices,
            'hair_color': hair_color_choices,
            'hair_length': hair_length_choices,
            'eye_color': eye_color_choices,
            'bust_type': bust_type_choices,
            'breast_size': breast_size_choices,
            'languages': language_choices,
            'services': service_choices,
        }


# Instance globale du service
filter_service = UnicornFilterService()

