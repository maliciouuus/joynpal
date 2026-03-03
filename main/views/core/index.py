from django.shortcuts import render
from django.utils.translation import get_language
from django.db import OperationalError, DatabaseError, connection, close_old_connections
from main.models import City, Country, UnicornEscortProfile
from main.templatetags.modular_json_translation import ModularTranslationSystem
from main.services.seo_international_service import SEOInternationalService
import json
import logging
import time

logger = logging.getLogger(__name__)

def index(request):
    """Vue de la page d'accueil - SEO OPTIMISÉ"""
    # Fermer les anciennes connexions avant de réessayer
    close_old_connections()
    
    # Gestion d'erreur pour les problèmes de connexion DB avec retry
    max_retries = 3
    retry_delay = 1
    
    for attempt in range(max_retries):
        try:
            # Récupérer tous les pays actifs
            countries = Country.objects.filter(active=True).order_by('-priority', 'code')
            
            # Statistiques pour SEO
            total_escorts = UnicornEscortProfile.objects.filter(is_active=True, moderation_status='ACTIVE').count()
            total_countries = countries.count()
            break  # Succès, sortir de la boucle
        except (OperationalError, DatabaseError) as e:
            logger.warning(f"Tentative {attempt + 1}/{max_retries} - Erreur de connexion DB: {str(e)}")
            if attempt < max_retries - 1:
                # Fermer la connexion et réessayer
                close_old_connections()
                time.sleep(retry_delay * (attempt + 1))  # Backoff exponentiel
                continue
            else:
                # Dernière tentative échouée, utiliser des valeurs par défaut
                logger.error(f"Échec de connexion après {max_retries} tentatives: {str(e)}")
                countries = Country.objects.none()
                total_escorts = 0
                total_countries = 0
        except Exception as e:
            logger.error(f"Erreur inattendue dans index view: {str(e)}", exc_info=True)
            countries = Country.objects.none()
            total_escorts = 0
            total_countries = 0
            break
    
    # Langue actuelle
    current_language = get_language() or 'en'
    translator = ModularTranslationSystem()
    
    # 🎯 SEO: Meta tags optimisés avec traductions
    def get_seo_meta(language):
        """Génère les meta tags SEO selon la langue"""
        if language == 'he':
            # Hébreu - Mots-clés prioritaires Israël
            return {
                'title': 'נערות ליווי VIP ישראל | FuckNRoses',
                'description': f'מצא {total_escorts} נערות ליווי מאומתות בישראל. פרופילים מאומתים, תמונות HD, ביקורות אמיתיות. Escorts premium Tel Aviv, Jerusalem, Haifa. נערות ליווי VIP.',
                'keywords': 'נערות ליווי ישראל, נערות ליווי תל אביב, ליווי פרטי ישראל, נערות ליווי VIP, זונות תל אביב, דירות דיסקרטיות תל אביב, escorts israel, escorts tel aviv'
            }
        elif language == 'ru':
            # Russe
            return {
                'title': 'Элитные эскорт-услуги | FuckNRoses',
                'description': f'Найдите {total_escorts} проверенных эскорт-девушек по всему миру. Премиум профили, HD фото, реальные отзывы. Элитные эскорт-услуги в Израиле, России, Франции.',
                'keywords': 'эскорт, элитные проститутки, эскорт москва, эскорт израиль, девочки по вызову, индивидуалки'
            }
        elif language == 'ar':
            # Arabe
            return {
                'title': 'مرافقات VIP | دليل المرافقات المميزة | FuckNRoses',
                'description': f'اكتشف {total_escorts} مرافقة موثقة حول العالم. ملفات مميزة، صور عالية الجودة، تقييمات حقيقية. مرافقات VIP في إسرائيل، فرنسا، روسيا.',
                'keywords': 'مرافقات, مرافقات VIP, مرافقات إسرائيل, مرافقات تل أبيب'
            }
        elif language == 'fr':
            # Français
            return {
                'title': 'Escorts Premium VIP | Annuaire Escort de Luxe | FuckNRoses',
                'description': f'Découvrez {total_escorts} escorts vérifiées dans le monde entier. Profils premium, photos HD, avis authentiques. Escorts VIP en France, Israël, Russie.',
                'keywords': 'escorts, escorts premium, escorts paris, escorts france, escorts israel, escort de luxe'
            }
        else:
            # Anglais (par défaut) - Titre limité à 60 caractères
            return {
                'title': 'Premium Escort Directory | FuckNRoses',
                'description': f'Discover {total_escorts} verified premium escorts worldwide. Browse verified profiles, HD photos, real reviews. VIP escorts in Israel, France, Russia.',
                'keywords': 'escorts, premium escorts, verified escorts, escort directory, escorts israel, escorts tel aviv, vip escorts, luxury escorts'
            }
    
    seo_meta = get_seo_meta(current_language)
    
    # 🎯 SEO: Schema.org Organization
    schema_data = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "FuckNRoses",
        "url": "https://fucknroses.com",
        "logo": "https://fucknroses.com/static/images/logo.png",
        "description": seo_meta['description'],
        "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": "4.8",
            "reviewCount": str(total_escorts)
        },
        "address": {
            "@type": "PostalAddress",
            "addressCountry": "IL"
        },
        "sameAs": [
            "https://twitter.com/fucknroses",
            "https://instagram.com/fucknroses"
        ]
    }
    
    # 🎯 SEO: ItemList pour les pays populaires
    popular_countries = countries[:10]  # Top 10 pays
    country_list = []
    for idx, country in enumerate(popular_countries, 1):
        country_list.append({
            "@type": "ListItem",
            "position": idx,
            "item": {
                "@type": "Country",
                "name": country.get_name(language=current_language),
                "url": f"https://fucknroses.com/escorts/{country.get_slug()}/"
            }
        })
    
    if country_list:
        schema_data["hasOfferCatalog"] = {
            "@type": "OfferCatalog",
            "name": "Escort Services by Country",
            "itemListElement": country_list
        }
    
    # 🌍 SEO INTERNATIONAL: Canonical URL (sans préfixe de langue)
    canonical_url = SEOInternationalService.get_canonical_url(
        request.path
    )
    
    # 🌍 SEO INTERNATIONAL: Générer hreflang tags (utilise les URLs canoniques)
    hreflang_tags = SEOInternationalService.get_hreflang_tags(request.path, canonical_url=canonical_url)
    
    # 🌍 SEO INTERNATIONAL: Générer WebSite schema
    website_schema = SEOInternationalService.generate_website_schema(current_language)
    
    # 🌍 SEO INTERNATIONAL: Breadcrumbs
    breadcrumbs = [
        {'name': 'Home', 'url': '/'},
    ]
    breadcrumb_schema = SEOInternationalService.generate_breadcrumb_schema(breadcrumbs)
    
    context = {
        'countries': countries,
        'total_escorts': total_escorts,
        'total_countries': total_countries,
        # 🎯 SEO META TAGS
        'meta_title': seo_meta['title'],
        'meta_description': seo_meta['description'],
        'meta_keywords': seo_meta['keywords'],
        'canonical_url': canonical_url.replace('https://fucknroses.com', ''),
        'schema_data': json.dumps(schema_data, ensure_ascii=False),
        'website_schema': json.dumps(website_schema, ensure_ascii=False),
        'breadcrumb_schema': json.dumps(breadcrumb_schema, ensure_ascii=False) if breadcrumb_schema else None,
        'hreflang_tags': hreflang_tags,
        'og_type': 'website',
        'geo_region': 'IL',
        'geo_placename': 'Tel Aviv',
    }
    
    return render(request, 'index.html', context)
