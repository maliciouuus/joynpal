"""
🌍 SYSTÈME DE TRADUCTION MODULAIRE ENTERPRISE
Système ultra-optimisé pour startup 10M$ avec cache intelligent et fallback
"""

from django import template
from django.utils.safestring import mark_safe
from django.core.cache import cache
from django.utils import translation
import redis
import json
from pathlib import Path
from django.conf import settings
import time

register = template.Library()

# Configuration Redis Enterprise
try:
    redis_config = {
        'host': getattr(settings, 'REDIS_HOST', 'localhost'),
        'port': getattr(settings, 'REDIS_PORT', 6379),
        'db': getattr(settings, 'REDIS_TRANSLATION_DB', 2),
        'decode_responses': True,
        'socket_timeout': 5,
        'socket_connect_timeout': 5,
        'retry_on_timeout': True,
        'health_check_interval': 30,  # Enterprise health check
    }
    
    redis_password = getattr(settings, 'REDIS_PASSWORD', '')
    if redis_password and redis_password != 'fucknroses_redis_2025':
        redis_config['password'] = redis_password
    
    redis_client = redis.Redis(**redis_config)
    redis_client.ping()
    REDIS_AVAILABLE = True
    print("✅ Redis Enterprise connecté pour traductions modulaires")
except Exception as e:
    REDIS_AVAILABLE = False
    print(f"⚠️ Redis non disponible ({e}), utilisation du cache Django")

class ModularTranslationSystem:
    """
    Système de traduction modulaire Enterprise avec:
    - Cache multi-niveau intelligent
    - Fallback automatique multi-modules (Einstein Mode 🧠)
    - Métriques de performance
    - Support A/B testing
    """
    
    _loaded_modules = {}
    _performance_metrics = {
        'cache_hits': 0,
        'cache_misses': 0,
        'total_requests': 0,
        'avg_response_time': 0
    }
    
    @classmethod
    def normalize_language_code(cls, language_code):
        """
        Normalise les codes de langue pour compatibilité
        en-us -> en, fr-FR -> fr, etc.
        """
        if not language_code:
            return 'en'
        
        # Extraire le code principal (avant le tiret)
        main_code = language_code.split('-')[0].split('_')[0].lower()
        
        # Mapping des codes supportés
        supported_codes = ['en', 'fr', 'es', 'de', 'it', 'ru', 'he', 'ar', 'pt']
        
        if main_code in supported_codes:
            return main_code
        
        # Fallback vers anglais
        return 'en'
    
    @classmethod
    def load_module(cls, module_path, language='en'):
        """
        Charger un module de traduction avec cache intelligent
        """
        start_time = time.time()
        normalized_lang = cls.normalize_language_code(language)
        cache_key = f"mod_trans:{normalized_lang}:{module_path}"
        
        # Vérifier le cache Redis d'abord (Enterprise)
        if REDIS_AVAILABLE:
            try:
                cached = redis_client.get(cache_key)
                if cached:
                    cls._performance_metrics['cache_hits'] += 1
                    cls._performance_metrics['total_requests'] += 1
                    return json.loads(cached)
            except Exception:
                pass
        
        # Vérifier le cache local
        local_key = f"{normalized_lang}:{module_path}"
        if local_key in cls._loaded_modules:
            cls._performance_metrics['cache_hits'] += 1
            cls._performance_metrics['total_requests'] += 1
            return cls._loaded_modules[local_key]
        
        # Charger depuis le fichier avec fallback intelligent
        translations_dir = Path(settings.BASE_DIR) / 'translations'
        json_file = translations_dir / module_path / f'{normalized_lang}.json'
        
        # Fallback vers anglais si fichier manquant
        if not json_file.exists() and normalized_lang != 'en':
            json_file = translations_dir / module_path / 'en.json'
        
        if json_file.exists():
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    translations = json.load(f)
                
                # Mettre en cache local
                cls._loaded_modules[local_key] = translations
                
                # Cache Redis Enterprise (expire après 2 heures)
                if REDIS_AVAILABLE:
                    try:
                        redis_client.setex(cache_key, 7200, json.dumps(translations))
                    except Exception:
                        pass
                
                cls._performance_metrics['cache_misses'] += 1
                cls._performance_metrics['total_requests'] += 1
                
                # Calculer le temps de réponse
                response_time = (time.time() - start_time) * 1000
                cls._update_avg_response_time(response_time)
                
                return translations
            except Exception as e:
                print(f"❌ Erreur chargement {json_file}: {e}")
        
        cls._performance_metrics['cache_misses'] += 1
        cls._performance_metrics['total_requests'] += 1
        return {}
    
    @classmethod
    def _update_avg_response_time(cls, new_time):
        """Mettre à jour le temps de réponse moyen"""
        total = cls._performance_metrics['total_requests']
        current_avg = cls._performance_metrics['avg_response_time']
        cls._performance_metrics['avg_response_time'] = ((current_avg * (total - 1)) + new_time) / total
    
    @classmethod
    def get_translation(cls, key, module_path, language='en', fallback=None):
        """
        Récupérer une traduction avec fallback intelligent multi-modules
        🧠 SYSTÈME EINSTEIN : Cherche automatiquement dans TOUS les modules si pas trouvé
        """
        start_time = time.time()
        normalized_lang = cls.normalize_language_code(language)
        
        if fallback is None:
            fallback = key
        
        # Cache ultra-rapide pour les traductions individuelles
        cache_key = f"trans:{normalized_lang}:{module_path}:{key}"
        
        if REDIS_AVAILABLE:
            try:
                cached = redis_client.get(cache_key)
                if cached:
                    cls._performance_metrics['cache_hits'] += 1
                    cls._performance_metrics['total_requests'] += 1
                    return cached
            except Exception:
                pass
        
        # 1️⃣ Chercher dans le module spécifié
        module_translations = cls.load_module(module_path, normalized_lang)
        translation = module_translations.get(key)
        
        # 2️⃣ Si pas trouvé, chercher dans TOUS les autres modules (EINSTEIN MODE 🧠)
        if not translation or translation == key:
            translation = cls._search_all_modules(key, normalized_lang, module_path)
        
        # 3️⃣ Fallback vers anglais si pas trouvé dans la langue demandée
        if (not translation or translation == key) and normalized_lang != 'en':
            # Chercher dans le module en anglais
            english_translations = cls.load_module(module_path, 'en')
            translation = english_translations.get(key)
            
            # Si toujours pas trouvé, chercher dans tous les modules en anglais
            if not translation or translation == key:
                translation = cls._search_all_modules(key, 'en', module_path)
        
        # 4️⃣ Dernier fallback : utiliser la valeur par défaut
        if not translation or translation == key:
            translation = fallback
        
        # Mettre en cache la traduction individuelle
        if REDIS_AVAILABLE:
            try:
                redis_client.setex(cache_key, 7200, translation)
            except Exception:
                pass
        
        cls._performance_metrics['cache_misses'] += 1
        cls._performance_metrics['total_requests'] += 1
        
        # Calculer le temps de réponse
        response_time = (time.time() - start_time) * 1000
        cls._update_avg_response_time(response_time)
        
        return translation
    
    @classmethod
    def _search_all_modules(cls, key, language, exclude_module=None):
        """
        🧠 EINSTEIN MODE : Chercher une clé dans TOUS les modules disponibles
        Cette méthode permet de réutiliser automatiquement les traductions existantes
        """
        translations_dir = Path(settings.BASE_DIR) / 'translations' / 'components'
        
        if not translations_dir.exists():
            return None
        
        # Parcourir tous les dossiers de composants
        for component_dir in translations_dir.iterdir():
            if not component_dir.is_dir():
                continue
            
            # Extraire le nom du module
            module_name = component_dir.name
            module_relative_path = f"components/{module_name}"
            
            # Ne pas chercher dans le module d'origine
            if exclude_module and module_relative_path == exclude_module:
                continue
            
            # Charger ce module
            module_translations = cls.load_module(module_relative_path, language)
            
            # Chercher la clé
            if key in module_translations:
                translation = module_translations[key]
                # Vérifier que ce n'est pas juste le fallback
                if translation and translation != key:
                    return translation
        
        return None
    
    @classmethod
    def get_performance_metrics(cls):
        """Retourner les métriques de performance pour monitoring"""
        return cls._performance_metrics.copy()
    
    @classmethod
    def clear_all_caches(cls):
        """Vider tous les caches (Enterprise)"""
        cls._loaded_modules.clear()
        if REDIS_AVAILABLE:
            try:
                # Supprimer toutes les clés de traduction
                keys = redis_client.keys('mod_trans:*')
                keys.extend(redis_client.keys('trans:*'))
                if keys:
                    redis_client.delete(*keys)
            except Exception:
                pass

# Instance globale Enterprise
modular_translator = ModularTranslationSystem()

@register.simple_tag(takes_context=True)
def tm(context, key, module_path, fallback=""):
    """
    Template tag modulaire Enterprise
    Usage: {% tm "home" "components/header" "Accueil" %}
    """
    # Utiliser la langue activée par Django i18n (LocaleMiddleware)
    language = translation.get_language() or 'en'
    
    # Normaliser le code de langue
    normalized_lang = modular_translator.normalize_language_code(language)
    
    translation_result = modular_translator.get_translation(
        key, module_path, normalized_lang, fallback or key
    )
    return mark_safe(translation_result)


@register.filter
def translate_choice(value, module_path="components/filters"):
    """
    Filtre intelligent pour traduire un label de choice avec support des préfixes
    Usage: {{ choice.choice_label|translate_choice }}
    
    Cherche automatiquement avec différentes variations:
    - "Blonde" → "blonde", "hair_blonde", "color_blonde"
    - "Blue" → "blue", "eyes_blue", "eye_color_blue"
    - "Caucasian" → "caucasian", "ethnicity_caucasian"
    """
    if not value:
        return ""
    
    # Normaliser la valeur en clé (lowercase, espaces -> underscores)
    base_key = str(value).lower().replace(' ', '_').replace('-', '_').replace('+', 'plus')
    
    language = translation.get_language() or 'en'
    normalized_lang = modular_translator.normalize_language_code(language)
    
    # Essayer différentes variations de clés avec préfixes communs
    key_variations = [
        base_key,                           # "blonde"
        f"hair_{base_key}",                # "hair_blonde"
        f"eyes_{base_key}",                # "eyes_blue"
        f"eye_color_{base_key}",           # "eye_color_blue"
        f"ethnicity_{base_key}",           # "ethnicity_caucasian"
        f"nationality_{base_key}",         # "nationality_bulgarian"
        f"pubic_{base_key}",               # "pubic_natural"
        f"bust_{base_key}",                # "bust_natural"
        f"hair_length_{base_key}",         # "hair_length_medium"
        f"body_type_{base_key}",           # "body_type_slim"
    ]
    
    # Essayer chaque variation jusqu'à trouver une traduction
    for key in key_variations:
        translation_result = modular_translator.get_translation(
            key, module_path, normalized_lang, None  # None = pas de fallback
        )
        
        # Si on trouve une traduction valide (pas la clé elle-même), la retourner
        if translation_result and translation_result != key:
            return mark_safe(translation_result)
    
    # Si rien trouvé après toutes les tentatives, retourner la valeur originale
    return mark_safe(value)

@register.simple_tag(takes_context=True)
def load_translations(context, module_path):
    """
    Charger toutes les traductions d'un module pour JavaScript
    Usage: {% load_translations "components/header" %}
    """
    # Utiliser la langue activée par Django i18n
    language = translation.get_language() or 'en'
    normalized_lang = modular_translator.normalize_language_code(language)
    translations = modular_translator.load_module(module_path, normalized_lang)
    return mark_safe(json.dumps(translations, ensure_ascii=False))

@register.inclusion_tag('includes/translation_script.html', takes_context=True)
def translation_script(context, *module_paths):
    """
    Générer un script JavaScript avec les traductions
    Usage: {% translation_script "components/header" "pages/home" %}
    """
    # Utiliser la langue activée par Django i18n
    language = translation.get_language() or 'en'
    normalized_lang = modular_translator.normalize_language_code(language)
    
    all_translations = {}
    for module_path in module_paths:
        module_translations = modular_translator.load_module(module_path, normalized_lang)
        all_translations.update(module_translations)
    
    return {
        'translations': json.dumps(all_translations, ensure_ascii=False),
        'language': normalized_lang
    }

# Fonction utilitaire pour les vues
def tm_get(key, module_path, language='en', fallback=None):
    """
    Fonction pour les vues Django
    Usage: tm_get('welcome', 'pages/home', 'fr')
    """
    normalized_lang = modular_translator.normalize_language_code(language)
    return modular_translator.get_translation(key, module_path, normalized_lang, fallback)

# Template tag pour les métriques de performance (Enterprise)
@register.simple_tag()
def translation_metrics():
    """
    Afficher les métriques de performance du système de traduction
    Usage: {% translation_metrics %}
    """
    metrics = modular_translator.get_performance_metrics()
    cache_hit_rate = (metrics['cache_hits'] / max(metrics['total_requests'], 1)) * 100
    
    return f"""
    <div style="font-size: 10px; color: #666; margin: 10px 0;">
        🌍 Translation System: {metrics['total_requests']} requests | 
        Cache: {cache_hit_rate:.1f}% | 
        Avg: {metrics['avg_response_time']:.2f}ms
    </div>
    """

# Template tag spécialisé pour les villes
@register.simple_tag(takes_context=True)
def city_name(context, city, country=None):
    """
    Affiche le nom de la ville selon la langue et le pays
    Usage: {% city_name city %}
    """
    if not city:
        return ""
    
    # Utiliser la langue activée par Django i18n
    language = translation.get_language() or 'en'
    normalized_lang = modular_translator.normalize_language_code(language)
    
    # Déterminer le pays pour la traduction
    if country:
        country_code = country.code
    elif hasattr(city, 'country') and city.country:
        country_code = city.country.code
    else:
        # Fallback sur le code de la ville
        return city.code
    
    # Mapping des codes de pays vers les noms de dossiers
    country_mapping = {
        'il': 'israel',
        'fr': 'france',
        'de': 'germany',
        'es': 'spain',
        'it': 'italy',
        'gb': 'united_kingdom',
        'us': 'united_states',
        'ca': 'canada',
        'au': 'australia',
        'jp': 'japan',
        'kr': 'south_korea',
        'cn': 'china',
        'in': 'india',
        'br': 'brazil',
        'mx': 'mexico',
        'ar': 'argentina',
        'ru': 'russia',
        'pl': 'poland',
        'nl': 'netherlands',
        'be': 'belgium',
        'ch': 'switzerland',
        'at': 'austria',
        'pt': 'portugal',
        'gr': 'greece',
        'tr': 'turkey',
        'sa': 'saudi_arabia',
        'ae': 'united_arab_emirates',
        'eg': 'egypt',
        'za': 'south_africa',
        'ng': 'nigeria',
        'ke': 'kenya',
        'ma': 'morocco',
        'tn': 'tunisia',
        'dz': 'algeria',
        'lb': 'lebanon',
        'jo': 'jordan',
        'iq': 'iraq',
        'ir': 'iran',
        'af': 'afghanistan',
        'pk': 'pakistan',
        'bd': 'bangladesh',
        'lk': 'sri_lanka',
        'np': 'nepal',
        'bt': 'bhutan',
        'mv': 'maldives',
        'my': 'malaysia',
        'sg': 'singapore',
        'th': 'thailand',
        'vn': 'vietnam',
        'la': 'laos',
        'kh': 'cambodia',
        'mm': 'myanmar',
        'ph': 'philippines',
        'id': 'indonesia',
        'bn': 'brunei',
        'tl': 'east_timor'
    }
    
    # Utiliser le nom du pays pour le chemin
    country_name = country_mapping.get(country_code, country_code)
    city_code = city.code
    
    # Essayer de charger la traduction pour ce pays
    try:
        module_path = f"{country_name}/cities"
        city_translation = modular_translator.get_translation(city_code, module_path, normalized_lang)
        if city_translation and city_translation != city_code:
            return city_translation
    except:
        pass
    
    # Fallback sur le code original
    return city_code

# Template tag pour les pays
@register.simple_tag(takes_context=True)
def country_name(context, country):
    """
    Affiche le nom du pays selon la langue
    Usage: {% country_name country %}
    """
    if not country:
        return ""
    
    # Si c'est déjà une chaîne, la retourner directement
    if isinstance(country, str):
        return country
    
    # Utiliser la langue activée par Django i18n
    language = translation.get_language() or 'en'
    normalized_lang = modular_translator.normalize_language_code(language)
    
    # Utiliser le code du pays comme clé de traduction
    country_code = country.code
    
    # Essayer de charger la traduction pour les pays
    try:
        module_path = "countries"
        country_translation = modular_translator.get_translation(country_code, module_path, normalized_lang)
        if country_translation and country_translation != country_code:
            return country_translation
    except:
        pass
    
    # Fallback sur le code du pays
    return country_code

# Template tag pour les arrondissements/quartiers
@register.simple_tag(takes_context=True)
def district_name(context, district, city=None):
    """
    Affiche le nom du quartier selon la langue et la ville
    Usage: {% district_name district %}
    """
    if not district:
        return ""
    
    # Utiliser la langue activée par Django i18n
    language = translation.get_language() or 'en'
    normalized_lang = modular_translator.normalize_language_code(language)
    
    # Déterminer la ville et le pays pour la traduction
    if city:
        city_obj = city
    elif hasattr(district, 'city') and district.city:
        city_obj = district.city
    else:
        # Fallback sur le code du quartier
        return district.code
    
    # Récupérer le pays de la ville
    if not hasattr(city_obj, 'country') or not city_obj.country:
        return district.code
    
    country_code = city_obj.country.code
    city_code = city_obj.code
    district_code = district.code
    
    # Mapping des codes de pays vers les noms de dossiers (même que pour city_name)
    country_mapping = {
        'il': 'israel',
        'fr': 'france',
        'de': 'germany',
        'es': 'spain',
        'it': 'italy',
        'gb': 'united_kingdom',
        'us': 'united_states',
        'ca': 'canada',
        'au': 'australia',
        'jp': 'japan',
        'kr': 'south_korea',
        'cn': 'china',
        'in': 'india',
        'br': 'brazil',
        'mx': 'mexico',
        'ar': 'argentina',
        'ru': 'russia',
        'pl': 'poland',
        'nl': 'netherlands',
        'be': 'belgium',
        'ch': 'switzerland',
        'at': 'austria',
        'pt': 'portugal',
        'gr': 'greece',
        'tr': 'turkey',
        'sa': 'saudi_arabia',
        'ae': 'united_arab_emirates',
        'eg': 'egypt',
        'za': 'south_africa',
        'ng': 'nigeria',
        'ke': 'kenya',
        'ma': 'morocco',
        'tn': 'tunisia',
        'dz': 'algeria',
        'lb': 'lebanon',
        'jo': 'jordan',
        'iq': 'iraq',
        'ir': 'iran',
        'af': 'afghanistan',
        'pk': 'pakistan',
        'bd': 'bangladesh',
        'lk': 'sri_lanka',
        'np': 'nepal',
        'bt': 'bhutan',
        'mv': 'maldives',
        'my': 'malaysia',
        'sg': 'singapore',
        'th': 'thailand',
        'vn': 'vietnam',
        'la': 'laos',
        'kh': 'cambodia',
        'mm': 'myanmar',
        'ph': 'philippines',
        'id': 'indonesia',
        'bn': 'brunei',
        'tl': 'east_timor'
    }
    
    # Utiliser le nom du pays pour le chemin
    country_name = country_mapping.get(country_code, country_code)
    
    # Essayer de charger la traduction pour ce quartier
    # Format: translations/{country}/districts/{language}.json
    # Contenu: { "city_code": { "district_code": "Nom traduit" } }
    try:
        module_path = f"{country_name}/districts"
        # Charger le fichier de districts
        import json
        import os
        from django.conf import settings
        
        districts_file = os.path.join(
            settings.BASE_DIR,
            'translations',
            country_name,
            'districts',
            f'{normalized_lang}.json'
        )
        
        with open(districts_file, 'r', encoding='utf-8') as f:
            districts_data = json.load(f)
            city_districts = districts_data.get(city_code, {})
            district_translation = city_districts.get(district_code)
            if district_translation:
                return district_translation
    except:
        pass
    
    # Fallback sur le code original
    return district_code
