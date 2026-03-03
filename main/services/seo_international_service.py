"""
🌍 SERVICE SEO INTERNATIONAL
Optimisation SEO pour site multilingue et multi-pays
"""
from django.utils.translation import get_language
from django.conf import settings
from urllib.parse import urlparse, urlunparse
import json


class SEOInternationalService:
    """Service pour optimiser le SEO international"""
    
    # Mapping des langues vers les codes de locale Open Graph
    OG_LOCALE_MAP = {
        'en': 'en_US',
        'ru': 'ru_RU',
        'he': 'he_IL',
        'ar': 'ar_SA',
        'fr': 'fr_FR',
        'es': 'es_ES',
        'de': 'de_DE',
        'it': 'it_IT',
        'pt': 'pt_PT',
        'ja': 'ja_JP',
        'ko': 'ko_KR',
        'zh': 'zh_CN',
    }
    
    # Langues supportées avec variantes régionales
    SUPPORTED_LANGUAGES = [
        'en',  # English (default)
        'ru',  # Russian
        'he',  # Hebrew
        'ar',  # Arabic
        'fr',  # French
        'es',  # Spanish
        'de',  # German
        'it',  # Italian
        'pt',  # Portuguese
        'ja',  # Japanese
        'ko',  # Korean
        'zh',  # Chinese
    ]
    
    @classmethod
    def get_hreflang_tags(cls, request_path, base_url='https://fucknroses.com', canonical_url=None):
        """
        Génère tous les tags hreflang pour SEO international
        IMPORTANT: Utilise les URLs canoniques pour éviter les problèmes de duplicate content
        
        Args:
            request_path: Le chemin de la requête (ex: '/en/escorts/paris/')
            base_url: L'URL de base du site
            canonical_url: URL canonique de la page actuelle (optionnel, sera générée si non fournie)
            
        Returns:
            list: Liste de dictionnaires avec 'hreflang' et 'href' (utilisant les URLs canoniques)
        """
        # Nettoyer le chemin (enlever les paramètres GET)
        clean_path = request_path.split('?')[0]
        
        # Extraire le chemin de base sans préfixe de langue
        base_path = clean_path
        for lang in cls.SUPPORTED_LANGUAGES:
            if clean_path.startswith(f'/{lang}/'):
                base_path = '/' + clean_path[len(f'/{lang}/'):]
                break
            elif clean_path == f'/{lang}':
                base_path = '/'
                break
        
        # Si aucun préfixe de langue trouvé, utiliser le chemin tel quel
        if base_path == clean_path:
            base_path = clean_path
        
        hreflang_tags = []
        
        # Déterminer la langue actuelle depuis le chemin ou utiliser 'en' par défaut
        current_lang = 'en'
        for lang in cls.SUPPORTED_LANGUAGES:
            if clean_path.startswith(f'/{lang}/') or clean_path == f'/{lang}':
                current_lang = lang
                break
        
        # Générer l'URL canonique de la page actuelle (sans préfixe de langue)
        if canonical_url:
            # Si l'URL canonique est fournie, extraire le chemin
            if canonical_url.startswith(base_url):
                # URL complète fournie
                canonical_base_path = canonical_url.replace(base_url, '')
            elif canonical_url.startswith('/'):
                # Chemin relatif fourni
                canonical_base_path = canonical_url
            else:
                # Utiliser tel quel
                canonical_base_path = canonical_url
        else:
            # Générer l'URL canonique sans préfixe de langue à partir du base_path
            canonical_base_path = base_path
        
        # S'assurer que le chemin commence par /
        if not canonical_base_path.startswith('/'):
            canonical_base_path = '/' + canonical_base_path
        
        # L'URL canonique doit être sans préfixe de langue
        canonical_base_url = f"{base_url}{canonical_base_path}"
        
        # Générer les tags hreflang pour toutes les langues supportées
        # Chaque hreflang pointe vers l'URL canonique + préfixe de langue
        # IMPORTANT: Ne pas créer de doublons - chaque langue doit apparaître une seule fois
        seen_languages = set()
        
        for lang in cls.SUPPORTED_LANGUAGES:
            # Construire l'URL avec préfixe de langue basée sur l'URL canonique
            if canonical_base_path == '/':
                lang_url = f"{base_url}/{lang}/"
            else:
                lang_url = f"{base_url}/{lang}{canonical_base_path}"
            
            # Vérifier qu'on n'ajoute pas de doublon
            if lang not in seen_languages:
                hreflang_tags.append({
                    'hreflang': lang,
                    'href': lang_url
                })
                seen_languages.add(lang)
        
        # Ajouter x-default (version par défaut) - utiliser l'URL canonique sans préfixe
        hreflang_tags.append({
            'hreflang': 'x-default',
            'href': canonical_base_url
        })
        
        # ✅ AUTO-RÉFÉRENCE: S'assurer que la langue actuelle est incluse
        # La langue actuelle est déjà dans la liste, mais on s'assure qu'elle pointe vers la bonne URL
        # Google recommande d'inclure explicitement l'auto-référence pour chaque page
        current_lang_url = None
        for tag in hreflang_tags:
            if tag['hreflang'] == current_lang:
                current_lang_url = tag['href']
                break
        
        # Si la langue actuelle n'est pas trouvée, l'ajouter
        if not current_lang_url:
            if canonical_base_path == '/':
                current_lang_url = f"{base_url}/{current_lang}/"
            else:
                current_lang_url = f"{base_url}/{current_lang}{canonical_base_path}"
            hreflang_tags.append({
                'hreflang': current_lang,
                'href': current_lang_url
            })
        
        return hreflang_tags
    
    @classmethod
    def get_og_locale(cls, language_code=None):
        """
        Retourne le code de locale Open Graph pour une langue
        
        Args:
            language_code: Code de langue (ex: 'en', 'fr')
            
        Returns:
            str: Code de locale OG (ex: 'en_US', 'fr_FR')
        """
        if language_code is None:
            language_code = get_language() or 'en'
        
        # Normaliser le code de langue (enlever les variantes régionales)
        base_lang = language_code.split('-')[0].split('_')[0].lower()
        
        return cls.OG_LOCALE_MAP.get(base_lang, 'en_US')
    
    @classmethod
    def get_alternate_og_locales(cls):
        """
        Retourne toutes les locales Open Graph alternatives
        
        Returns:
            list: Liste de codes de locale OG
        """
        return list(cls.OG_LOCALE_MAP.values())
    
    @classmethod
    def generate_website_schema(cls, current_language='en'):
        """
        Génère le Schema.org WebSite pour le structured data
        
        Args:
            current_language: Langue actuelle
            
        Returns:
            dict: Schema.org WebSite JSON-LD
        """
        # URLs de recherche pour chaque langue
        search_urls = {
            'en': 'https://fucknroses.com/en/search/',
            'ru': 'https://fucknroses.com/ru/search/',
            'he': 'https://fucknroses.com/he/search/',
            'ar': 'https://fucknroses.com/ar/search/',
            'fr': 'https://fucknroses.com/fr/search/',
            'es': 'https://fucknroses.com/es/search/',
            'de': 'https://fucknroses.com/de/search/',
            'it': 'https://fucknroses.com/it/search/',
            'pt': 'https://fucknroses.com/pt/search/',
            'ja': 'https://fucknroses.com/ja/search/',
            'ko': 'https://fucknroses.com/ko/search/',
            'zh': 'https://fucknroses.com/zh/search/',
        }
        
        return {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": "FuckNRoses",
            "url": "https://fucknroses.com",
            "alternateName": [
                "FuckNRoses Premium Escort Directory",
                "FuckNRoses International",
            ],
            "description": "Premium verified escort directory worldwide",
            "inLanguage": current_language,
            "potentialAction": {
                "@type": "SearchAction",
                "target": {
                    "@type": "EntryPoint",
                    "urlTemplate": search_urls.get(current_language, search_urls['en']) + "?q={search_term_string}"
                },
                "query-input": "required name=search_term_string"
            },
            "sameAs": [
                "https://twitter.com/fucknroses",
                "https://instagram.com/fucknroses",
                "https://facebook.com/fucknroses"
            ]
        }
    
    @classmethod
    def generate_breadcrumb_schema(cls, breadcrumbs):
        """
        Génère le Schema.org BreadcrumbList
        
        Args:
            breadcrumbs: Liste de dictionnaires avec 'name' et 'url'
            
        Returns:
            dict: Schema.org BreadcrumbList JSON-LD
        """
        if not breadcrumbs:
            return None
        
        items = []
        for idx, crumb in enumerate(breadcrumbs, 1):
            item = {
                "@type": "ListItem",
                "position": idx,
                "name": crumb.get('name', ''),
            }
            
            if crumb.get('url'):
                item["item"] = f"https://fucknroses.com{crumb['url']}"
            
            items.append(item)
        
        return {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": items
        }
    
    @classmethod
    def get_canonical_url(cls, request_path, base_url='https://fucknroses.com', language_code=None):
        """
        Génère l'URL canonique optimale (SANS préfixe de langue)
        Les URLs canoniques doivent être sans préfixe de langue pour éviter la duplication
        
        IMPORTANT: Ne génère pas d'URL canonique pour les pages non indexables
        (admin, private-area, api, etc.)
        
        Args:
            request_path: Le chemin de la requête
            base_url: L'URL de base
            language_code: Code de langue (ignoré - les canoniques sont toujours sans préfixe)
            
        Returns:
            str: URL canonique (sans préfixe de langue) ou None si page non indexable
        """
        # Nettoyer le chemin (enlever les paramètres GET)
        clean_path = request_path.split('?')[0]
        
        # Vérifier si la page est non indexable (ne pas générer de canonical)
        non_indexable_paths = [
            '/admin/', '/dashboard/', '/private-area/', '/settings/', '/wallet/',
            '/api/', '/login/', '/register/', '/logout/', '/password-reset/',
            '/activate/', '/wizard/', '/media/upload/', '/media/delete/'
        ]
        
        for non_indexable in non_indexable_paths:
            if clean_path.startswith(non_indexable):
                return None  # Pas de canonical pour les pages non indexables
        
        # Retirer le préfixe de langue pour obtenir l'URL canonique
        for lang in cls.SUPPORTED_LANGUAGES:
            if clean_path.startswith(f'/{lang}/'):
                clean_path = clean_path[len(f'/{lang}'):]
                break
            elif clean_path == f'/{lang}':
                clean_path = '/'
                break
        
        # Retourner l'URL canonique sans préfixe de langue
        return f"{base_url}{clean_path}"

