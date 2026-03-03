"""
Service de traduction intelligent pour le système multilingue.
"""
import json
import os
from threading import RLock
from django.conf import settings
from django.utils.translation import get_language


COUNTRY_FOLDER_MAP = {
    'il': 'israel',
    'fr': 'france',
    'de': 'germany',
    'es': 'spain',
    'it': 'italy',
    'pt': 'portugal',
    'ru': 'russia',
    'us': 'usa',
    'uk': 'uk',
    'gb': 'uk',
    'ca': 'canada',
}

_JSON_CACHE = {}
_JSON_CACHE_LOCK = RLock()


def _resolve_country_folder(country_key: str) -> str:
    if not country_key:
        return ''
    return COUNTRY_FOLDER_MAP.get(country_key.lower(), country_key.lower())


def _load_json_file(file_path: str):
    """
    Charge un fichier JSON avec cache basé sur le mtime du fichier.
    Réduit drastiquement les accès disque lors du rendu des listes
    (ex: 300 villes françaises).
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)

    file_mtime = os.path.getmtime(file_path)

    with _JSON_CACHE_LOCK:
        cached = _JSON_CACHE.get(file_path)
        if cached and cached['mtime'] == file_mtime:
            return cached['data']

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    with _JSON_CACHE_LOCK:
        _JSON_CACHE[file_path] = {'mtime': file_mtime, 'data': data}

    return data


class TranslationService:
    """
    Service intelligent pour gérer les traductions multilingues.
    """
    
    @staticmethod
    def get_country_name(country_key, language=None):
        """
        Récupère le nom d'un pays dans une langue donnée avec fallback intelligent.
        
        Args:
            country_key (str): Clé du pays (ex: 'france', 'germany')
            language (str): Code de langue (ex: 'fr', 'en', 'ru', 'ar', 'he')
            
        Returns:
            str: Nom du pays traduit
        """
        if not language:
            language = get_language() or 'en'
        
        # Normaliser le code de langue
        if '-' in language:
            language = language.split('-')[0]
        
        # Liste des langues prioritaires pour le fallback
        fallback_languages = [language, 'en']
        
        for lang in fallback_languages:
            countries_file = os.path.join(
                settings.BASE_DIR,
                'translations',
                'countries',
                f'{lang}.json'
            )
            
            try:
                countries = _load_json_file(countries_file)
                translation = countries.get(country_key)
                if translation:
                    return translation
            except (FileNotFoundError, json.JSONDecodeError):
                continue
        
        # Si aucune traduction trouvée, retourner la clé
        return country_key
    
    @staticmethod
    def get_city_name(country_key, city_key, language=None):
        """
        Récupère le nom d'une ville dans une langue donnée avec fallback intelligent.
        
        Args:
            country_key (str): Clé du pays (ex: 'israel')
            city_key (str): Clé de la ville (ex: 'tel_aviv', 'jerusalem')
            language (str): Code de langue
            
        Returns:
            str: Nom de la ville traduit
        """
        if not language:
            language = get_language() or 'en'
        
        # Normaliser le code de langue
        if '-' in language:
            language = language.split('-')[0]
        
        # Liste des langues prioritaires pour le fallback
        fallback_languages = [language, 'en']
        
        country_folder = _resolve_country_folder(country_key)
        
        for lang in fallback_languages:
            cities_file = os.path.join(
                settings.BASE_DIR,
                'translations',
                country_folder,
                'cities',
                f'{lang}.json'
            )
            
            try:
                cities = _load_json_file(cities_file)
                translation = cities.get(city_key)
                if translation:
                    return translation
            except (FileNotFoundError, json.JSONDecodeError):
                continue
        
        # Si aucune traduction trouvée, retourner la clé
        return city_key
    
    @staticmethod
    def get_district_name(country_key, city_key, district_key, language=None):
        """
        Récupère le nom d'un quartier dans une langue donnée avec fallback intelligent.
        
        Args:
            country_key (str): Clé du pays (ex: 'israel')
            city_key (str): Clé de la ville (ex: 'tel_aviv')
            district_key (str): Clé du quartier (ex: 'center', 'florentin')
            language (str): Code de langue
            
        Returns:
            str: Nom du quartier traduit
        """
        if not language:
            language = get_language() or 'en'
        
        # Normaliser le code de langue
        if '-' in language:
            language = language.split('-')[0]
        
        # Liste des langues prioritaires pour le fallback
        fallback_languages = [language, 'en']
        
        country_folder = _resolve_country_folder(country_key)
        
        for lang in fallback_languages:
            districts_file = os.path.join(
                settings.BASE_DIR,
                'translations',
                country_folder,
                'districts',
                f'{lang}.json'
            )
            
            try:
                districts = _load_json_file(districts_file)
                city_districts = districts.get(city_key, {})
                translation = city_districts.get(district_key)
                if translation:
                    return translation
            except (FileNotFoundError, json.JSONDecodeError):
                continue
        
        # Si aucune traduction trouvée, retourner la clé
        return district_key
    
    @staticmethod
    def get_countries_list(language=None):
        """
        Récupère la liste de tous les pays disponibles.
        
        Args:
            language (str): Code de langue
            
        Returns:
            dict: Dictionnaire des pays {clé: nom_traduit}
        """
        if not language:
            language = get_language() or 'en'
        
        # Normaliser le code de langue
        if '-' in language:
            language = language.split('-')[0]
        
        countries_file = os.path.join(
            settings.BASE_DIR,
            'translations',
            'countries',
            f'{language}.json'
        )
        
        try:
            return _load_json_file(countries_file)
        except (FileNotFoundError, json.JSONDecodeError):
            # Fallback vers l'anglais
            en_file = os.path.join(
                settings.BASE_DIR,
                'translations',
                'countries',
                'en.json'
            )
            try:
                return _load_json_file(en_file)
            except (FileNotFoundError, json.JSONDecodeError):
                return {}
    
    @staticmethod
    def get_cities_list(country_key, language=None):
        """
        Récupère la liste de toutes les villes d'un pays.
        
        Args:
            country_key (str): Clé du pays
            language (str): Code de langue
            
        Returns:
            dict: Dictionnaire des villes {clé: nom_traduit}
        """
        if not language:
            language = get_language() or 'en'
        
        # Normaliser le code de langue
        if '-' in language:
            language = language.split('-')[0]
        
        country_folder = _resolve_country_folder(country_key)
        cities_file = os.path.join(
            settings.BASE_DIR,
            'translations',
            country_folder,
            'cities',
            f'{language}.json'
        )
        
        try:
            return _load_json_file(cities_file)
        except (FileNotFoundError, json.JSONDecodeError):
            # Fallback vers l'anglais
            en_file = os.path.join(
                settings.BASE_DIR,
                'translations',
                country_folder,
                'cities',
                'en.json'
            )
            try:
                return _load_json_file(en_file)
            except (FileNotFoundError, json.JSONDecodeError):
                return {}
    
    @staticmethod
    def get_districts_list(country_key, city_key, language=None):
        """
        Récupère la liste de tous les quartiers d'une ville.
        
        Args:
            country_key (str): Clé du pays
            city_key (str): Clé de la ville
            language (str): Code de langue
            
        Returns:
            dict: Dictionnaire des quartiers {clé: nom_traduit}
        """
        if not language:
            language = get_language() or 'en'
        
        # Normaliser le code de langue
        if '-' in language:
            language = language.split('-')[0]
        
        country_folder = _resolve_country_folder(country_key)
        districts_file = os.path.join(
            settings.BASE_DIR,
            'translations',
            country_folder,
            'districts',
            f'{language}.json'
        )
        
        try:
            districts = _load_json_file(districts_file)
            return districts.get(city_key, {})
        except (FileNotFoundError, json.JSONDecodeError):
            # Fallback vers l'anglais
            en_file = os.path.join(
                settings.BASE_DIR,
                'translations',
                country_folder,
                'districts',
                'en.json'
            )
            try:
                districts = _load_json_file(en_file)
                return districts.get(city_key, {})
            except (FileNotFoundError, json.JSONDecodeError):
                return {}