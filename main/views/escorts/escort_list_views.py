"""
🚀 VUES LISTE ESCORTS - MODULE SÉPARÉ
====================================
Toutes les vues liées aux listes d'escorts
- list_escorts
- list_escorts_district
- category_escorts_view
- boys_list, girls_list, trans_list
- pornstars_list
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, Http404
from django.core.paginator import Paginator
from django.utils import timezone
from django.utils.translation import get_language
from django.conf import settings
from django.db.models import Q, Count, Avg, Prefetch, Case, When, Value, IntegerField
# ⚠️ EscortProfile n'existe plus - Utiliser UnicornEscortProfile à la place
from ...models import UserProfile, MemberProfile, AgencyProfile
from ...models import Country, City, District
from ...models import UnicornEscortProfile
from ..core.core_views import age_verification_required
from main.services.filter_service import filter_service
from main.services.seo_international_service import SEOInternationalService
from main.forms.escort_filter_form import UnicornEscortFilterForm
import logging
import json
from datetime import datetime, timedelta


def generate_list_schema(category, country, city, count, profiles=None, district=None):
    """
    🎯 SEO: Generate Schema.org structured data for escort lists
    Includes ItemList with individual escort items for rich results
    Supports district pages for better SEO
    """
    # Construire le nom avec district si disponible
    location_part = ""
    if district:
        location_part = f" in {district.get_name('en')}, {city.get_name('en')}, {country.get_name('en')}"
    elif city:
        location_part = f" in {city.get_name('en')}, {country.get_name('en')}"
    elif country:
        location_part = f" in {country.get_name('en')}"
    else:
        location_part = " worldwide"
    
    schema = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "numberOfItems": count,
        "name": f"{category.capitalize() if category else 'Escorts'}{location_part}",
        "description": f"Browse {count} verified escorts{location_part}",
    }
    
    # 🎯 Ajouter les items individuels (premiers 10 pour performance)
    if profiles:
        items = []
        for idx, profile in enumerate(profiles[:10], 1):
            item = {
                "@type": "ListItem",
                "position": idx,
                "item": {
                    "@type": "Person",
                    "name": profile.escort_name,
                    "url": f"https://fucknroses.com/escort/{profile.slug}/",
                }
            }
            
            # Ajouter image si disponible
            try:
                if hasattr(profile, 'profile_photo_only') and profile.profile_photo_only:
                    item["item"]["image"] = profile.profile_photo_only[0].file.url
            except:
                pass
            
            # Ajouter localisation si disponible
            if hasattr(profile, 'location') and profile.location:
                if profile.location.city:
                    item["item"]["address"] = {
                        "@type": "PostalAddress",
                        "addressLocality": profile.location.city.get_name('en'),
                        "addressCountry": profile.location.country.code if profile.location.country else None,
                    }
            
            items.append(item)
        
        if items:
            schema["itemListElement"] = items
    
    return json.dumps(schema, ensure_ascii=False)


def generate_breadcrumbs(category=None, country=None, city=None, district=None):
    """Generate breadcrumbs for navigation and SEO"""
    current_language = get_language() or 'en'
    breadcrumbs = [
        {'name': 'Home', 'url': '/'},
        {'name': 'Escorts', 'url': '/escorts/'},
    ]
    
    if category:
        breadcrumbs.append({
            'name': category.capitalize(),
            'url': f'/escorts/{category}/'
        })
    
    if country:
        breadcrumbs.append({
            'name': country.get_name(language=current_language),
            'url': f'/escorts/{category + "/" if category else ""}{country.get_slug()}/'
        })
    
    if city:
        breadcrumbs.append({
            'name': city.get_name(language=current_language),
            'url': f'/escorts/{category + "/" if category else ""}{country.get_slug()}/{city.get_slug()}/' if country else f'/escorts/{city.get_slug()}/'
        })
    
    if district:
        breadcrumbs.append({
            'name': district.get_name(language=current_language),
            'url': None  # Current page, no link
        })
    
    return breadcrumbs


def shorten_district_name(district_name, max_length=None):
    """
    Raccourcit le nom d'un district pour les titles SEO
    - Enlève les parenthèses et leur contenu
    - Limite la longueur si max_length est fourni
    """
    if not district_name:
        return district_name
    
    # Enlever les parenthèses et leur contenu
    if '(' in district_name:
        district_name = district_name.split('(')[0].strip()
    
    # Limiter la longueur si nécessaire
    if max_length and len(district_name) > max_length:
        district_name = district_name[:max_length].strip()
    
    return district_name


def generate_district_seo_content(district, city, country, total_escorts, language='en'):
    """
    Génère le contenu SEO riche pour les pages de districts
    Retourne un dictionnaire avec toutes les sections de contenu
    """
    district_name = district.get_name(language=language)
    city_name = city.get_name(language=language)
    country_name = country.get_name(language=language)
    
    # Contenu en anglais
    if language == 'en':
        return {
            'title': f"Escorts in {district_name}, {city_name} - Verified Escort Directory",
            'intro': f"Discover verified premium escorts in {district_name}, {city_name}. FuckNRoses is the world's leading premium escort directory, featuring verified escort profiles with HD photos, authentic reviews, and secure booking. Browse our verified escorts directory to find premium escorts in {district_name}, {city_name} and connect with professional, verified escorts.",
            'verified_title': "Verified Profiles and Authentic Reviews",
            'verified_desc': "Each escort profile on FuckNRoses undergoes a comprehensive verification process. We verify identity, photos, and professional credentials to ensure authenticity. Our review system allows clients to share their experiences, helping you make informed decisions.",
            'services_title': "Premium Escort Services",
            'services_desc': f"Browse our premium escort directory to find verified escorts offering professional escort services in {district_name}, {city_name}. Each verified escort profile includes detailed information about services, rates, availability, and authentic client reviews. FuckNRoses connects you with verified, high-class escorts from our trusted escort directory.",
        }
    
    # Contenu en français
    elif language == 'fr':
        return {
            'title': f"Escorts à {district_name}, {city_name} - Annuaire d'Escorts Vérifiées",
            'intro': f"Découvrez des escorts premium vérifiées à {district_name}, {city_name}. FuckNRoses est le principal annuaire d'escorts premium au monde, proposant des profils d'escorts vérifiés avec photos HD, avis authentiques et réservation sécurisée. Parcourez notre annuaire d'escorts vérifiées pour trouver des escorts premium à {district_name}, {city_name} et entrer en contact avec des escorts professionnelles vérifiées.",
            'verified_title': "Profils Vérifiés et Avis Authentiques",
            'verified_desc': "Chaque profil d'escort sur FuckNRoses subit un processus de vérification complet. Nous vérifions l'identité, les photos et les références professionnelles pour garantir l'authenticité. Notre système d'avis permet aux clients de partager leurs expériences, vous aidant à prendre des décisions éclairées.",
            'services_title': "Services d'Escort Premium",
            'services_desc': f"Parcourez notre annuaire d'escorts premium pour trouver des escorts vérifiées proposant des services d'escort professionnels à {district_name}, {city_name}. Chaque profil d'escort vérifié comprend des informations détaillées sur les services, tarifs, disponibilité et avis clients authentiques. FuckNRoses vous connecte avec des escorts vérifiées de haut standing de notre annuaire d'escorts de confiance.",
            'escort_title': f"Escort {district_name}",
            'escort_desc_1': f"Prenez une large dose de plaisir à {district_name}, {city_name}.",
            'escort_desc_2': f"De séjour dans {city_name} pour quelques jours, vous avez envie de partager cette halte en compagnie de personnes raffinées ? Vous appréciez l'expérience en matière de jeux sexuels d'escort {district_name}, {city_name}, homme ou encore premium et VIP, n'hésitez pas à solliciter les services de nos membres. Vous êtes assuré de faire un choix pertinent.",
            'escort_experienced_title': f"Escort {district_name}",
            'escort_experienced_desc_1': "Des escort expérimentés pour des rencontres sous le signe de la sensualité",
            'escort_experienced_desc_2': f"Notre site est la plateforme idéale pour entrer en contact avec des professionnels du plaisir. Ceux-ci savent organiser des rendez-vous qui resteront des moments inoubliables durant votre séjour à {district_name}, {city_name}. Comme {city_name} recèle des ressources infinies en termes de lieux de rencontres en tous genres, votre escort girl, escort 69, wannonces, beurette ou homme vous convie à partager des spectacles insolites, des cocktails aux saveurs exotiques ou encore des ambiances de clubs très branchés où ils ont leurs entrées.",
            'escorts_title': f"Escorts {district_name}",
            'escorts_desc': f"Vous pénétrez dans des univers pleins de mystères et de délices de toutes sortes. Vous vous mêlez à la vie nocturne {city_name.lower()} avec des accompagnateurs qui font tout leur possible pour vous offrir des sensations uniques que vous aurez beaucoup de plaisir à évoquer ultérieurement au cours de confidences coquines. Vous serez encore empli de cette onde de plaisir sauvage, pleine d'impulsivité qui vous a gagné durant tout le temps passé en cette charmante compagnie. Faites le choix de vous faire guider par des professionnels du bien-être au cours de virées échevelées à travers {district_name}, {city_name}.",
            'premium_title': f"Des escort Premium {district_name} et escort VIP {district_name} pour maximiser votre séjour",
            'premium_desc': f"Nous mettons en ligne des profils divers d'escort parmi lesquels vous êtes assuré de trouver celui qui vous convient parfaitement. Nos profils certifiés avec des photos non retouchées vous garantissent de faire des rencontres authentiques. Lorsque vous surfez sur notre site, vous êtes déjà tenté par de nombreux profils de nos membres. Ils rivalisent de beauté et d'atouts. Nos escorts {district_name}, {city_name} possèdent des peaux satinées et des plastiques incomparables. Elles connaissent toutes les stratégies afin de valoriser leurs attributs et ils sont particulièrement nombreux. Vous tombez rapidement sous leur charme. Nos escorts Premium et VIP {district_name}, {city_name} font de leur raffinement leur principal avantage. Ils mettent en avant leurs talents d'accompagnateurs ainsi que leur maîtrise de la conversation. Ils savent se parer des plus beaux effets pour en produire de nombreux autres plus inattendus et savoureux. Escorté par de tels professionnels maniant l'art de la séduction avec autant d'expertise, vous êtes assuré de faire sensation où que vous alliez.",
            'final_desc': f"Tous les profils sont à votre portée sur notre site d'exception. Nous sommes une plateforme de qualité qui recrute toujours des experts dans le domaine de l'accompagnement et du plaisir. Nous anticipons vos désirs et pour ce faire, nous sélectionnons avec beaucoup de soin les membres qui sont véritablement fiables et dignes de figurer sur notre portail. Les membres que vous contactez virtuellement sont semblables à leurs annonces. Lors de votre premier rendez-vous, vous êtes convaincu par l'extrême pertinence de nos choix. N'hésitez pas à vous ouvrir de toutes vos préférences à notre membre. En tant que professionnel du plaisir, il fera tout pour vous procurer ce dont vous avez envie !",
        }
    
    # Pour les autres langues, utiliser l'anglais par défaut
    else:
        return generate_district_seo_content(district, city, country, total_escorts, language='en')


def list_escorts(request, country_name=None, city_name=None):
    """
    Vue pour lister les escorts - Utilise le service de filtres propre
    """
    # 🦄 Obtenir le queryset de base via le service de filtres
    base_escorts = filter_service.get_base_queryset()
    
    # 🌍 Filtrer par localisation si nécessaire
    country_obj = None
    selected_city = None
    city_has_districts = False
    
    if country_name:
        # Récupérer le pays
        country_obj = Country.get_by_slug(country_name, 'en')
        if not country_obj:
            country_code = country_name.replace('-', '_').lower()
            country_obj = Country.get_by_code(country_code)
        
        if not country_obj:
            raise Http404(f"Country '{country_name}' not found")
        
        # Filtrer par pays
        base_escorts = filter_service.filter_by_location(base_escorts, country=country_obj)
        
        if city_name:
            # Récupérer la ville
            current_language = get_language() or 'en'
            selected_city = City.get_by_slug(city_name, country_obj, current_language)
            
            if selected_city:
                # Filtrer par ville
                base_escorts = filter_service.filter_by_location(base_escorts, country=country_obj, city=selected_city)
                city_has_districts = District.objects.filter(city=selected_city).exists()
            else:
                raise Http404(f"City '{city_name}' not found in country '{country_name}'")
    
    # 🎛️ Appliquer les filtres depuis request.GET
    escorts = filter_service.apply_filters(base_escorts, request.GET)
    
    # Get total number of escorts
    total_escorts = escorts.count()
    
    # 📄 Pagination
    page = filter_service.paginate(escorts, request.GET.get('page', 1), per_page=24)
    
    # Get filter stats
    filter_stats = filter_service.get_filter_stats(escorts)
    
    # 🎛️ Créer le formulaire de filtres APRÈS avoir déterminé country_obj et selected_city
    filter_form = UnicornEscortFilterForm(
        request.GET,
        country=country_obj,
        city=selected_city
    )
    
    # Get all countries with their escort count - UNICORN SYSTEM
    countries = Country.objects.annotate(
        escort_count=Count(
            'unicornlocation__profile',
            filter=Q(
                unicornlocation__profile__is_active=True,
                unicornlocation__profile__moderation_status='ACTIVE'
            ),
            distinct=True
        )
    ).filter(active=True).order_by('code')
    
    # Get all cities for this country - UNICORN SYSTEM (avec compteur)
    cities = []
    if country_obj:
        cities = City.objects.select_related('country').filter(
            country=country_obj,
            active=True
        ).annotate(
            escort_count=Count(
                'unicornlocation__profile',
                filter=Q(
                    unicornlocation__profile__is_active=True,
                    unicornlocation__profile__moderation_status='ACTIVE'
                ),
                distinct=True
            )
        ).order_by('-escort_count', 'code')[:300]
    
    # Get districts for selected city with escort count - UNICORN SYSTEM
    districts = []
    if selected_city and city_has_districts:
        districts = District.objects.filter(
            city=selected_city
        ).annotate(
            escort_count=Count(
                'unicorn_location_district_1__profile',
                filter=Q(
                    unicorn_location_district_1__profile__is_active=True,
                    unicorn_location_district_1__profile__is_complete=True
                )
            ) + Count(
                'unicorn_location_district_2__profile',
                filter=Q(
                    unicorn_location_district_2__profile__is_active=True,
                    unicorn_location_district_2__profile__is_complete=True
                ),
                distinct=True
            )
        ).order_by('code')
    
    # Get current language for SEO
    current_language = get_language() or 'en'
    
    # 🎯 SEO: Generate optimized meta tags based on language and location
    def generate_seo_meta(country_obj, city_obj, language, total_count):
        """Generate SEO-optimized meta tags with priority keywords - UNIQUE DESCRIPTIONS"""
        if not country_obj:
            # Générer une description unique avec le nombre total d'escorts
            return {
                'title': "Premium Escorts Directory | FuckNRoses",
                'description': f"Discover {total_count} verified premium escorts worldwide. HD photos, verified reviews, secure booking. Premium escort directory - FuckNRoses.",
                'keywords': "escorts, premium escorts, verified escorts, escort directory"
            }
        
        country_name = country_obj.get_name(language=language)
        country_code = country_obj.code.upper()
        is_israel = country_obj.code.lower() == 'il'
        
        # ISRAËL - Mots-clés hébreux prioritaires
        if is_israel and city_obj:
            city_name_he = city_obj.get_name(language='he')
            city_name_en = city_obj.get_name(language='en')
            
            if language == 'he':
                # Hébreu - Mots-clés prioritaires - Titre limité à 60 caractères
                meta_title = f"נערות ליווי {city_name_he} | FuckNRoses"
                if len(meta_title) > 60:
                    # Raccourcir le nom de la ville si nécessaire
                    max_city_len = 60 - len("נערות ליווי  | FuckNRoses")
                    if max_city_len > 0 and len(city_name_he) > max_city_len:
                        city_name_he = city_name_he[:max_city_len].strip()
                        meta_title = f"נערות ליווי {city_name_he} | FuckNRoses"
                    else:
                        meta_title = "נערות ליווי ישראל | FuckNRoses"
                meta_description = f"מצא {total_count} נערות ליווי מאומתות ב{city_name_he}. פרופילים מאומתים, תמונות HD, ביקורות אמיתיות. Escorts {city_name_en} premium."
                meta_keywords = f"נערות ליווי {city_name_he}, ליווי {city_name_he}, זונות {city_name_he}, דירות דיסקרטיות {city_name_he}, נערות ליווי VIP {city_name_he}, escorts {city_name_en}, {city_name_en} escorts"
            else:
                # Anglais pour Israël - Titre limité à 60 caractères
                meta_title = f"Escorts in {city_name_en}, Israel | FuckNRoses"
                # Limiter à 60 caractères
                if len(meta_title) > 60:
                    # Raccourcir le nom de la ville si nécessaire
                    max_city_len = 60 - len("Escorts in , Israel | FuckNRoses")
                    if max_city_len > 0 and len(city_name_en) > max_city_len:
                        city_name_en = city_name_en[:max_city_len].strip()
                        meta_title = f"Escorts in {city_name_en}, Israel | FuckNRoses"
                    else:
                        meta_title = f"Escorts in {city_name_en} | FuckNRoses"
                # Meta description - Minimum 70 caractères, maximum 155
                meta_description = f"Escort Israel: {total_count} verified escorts in {city_name_en}. HD photos, reviews, secure booking."
                if len(meta_description) < 70:
                    meta_description = f"Discover {total_count} verified escorts in {city_name_en}, Israel. Premium profiles with HD photos, verified reviews, and secure booking on FuckNRoses."
                if len(meta_description) > 155:
                    meta_description = meta_description[:152] + "..."
                meta_keywords = f"escort israel, escorts israel, escorts {city_name_en}, {city_name_en} escorts, verified escorts {city_name_en}"
        elif is_israel:
            # Israël sans ville spécifique
            if language == 'he':
                # Optimisé selon les suggestions SEO on-page - Titre limité à 60 caractères
                meta_title = "נערות ליווי ישראל | FuckNRoses"
                # Note: Pour l'hébreu, 60 caractères peut être différent, mais on garde court
                meta_description = f"שירותי ליווי מובילים בחיפה, תל אביב וירושלים. דירות דיסקרטיות, עיסויים ארוטיים, טרנסג'נדרים ומלוות למבוגרים. שכור נערות ליווי פרטיות בישראל. מצא {total_count} נערות ליווי מאומתות."
                meta_keywords = "נערות ליווי ישראל, שירותי ליווי בישראל, ליווי פרטי ישראל, נערות ליווי תל אביב, נערות ליווי חיפה, נערות ליווי ירושלים, דירות דיסקרטיות, עיסויים ארוטיים, escort israel, escorts israel"
            else:
                # Titre limité à 60 caractères
                meta_title = "Escort Israel - Verified Directory | FuckNRoses"
                if len(meta_title) > 60:
                    meta_title = "Escort Israel - Directory | FuckNRoses"
                meta_description = f"Escort Israel: {total_count} verified escorts in Tel Aviv, Jerusalem, Haifa. VIP נערות ליווי, HD photos, reviews."
                meta_keywords = "escort israel, escorts israel, israeli escorts, vip escort israel, נערות ליווי ישראל, premium escorts israel"
        elif city_obj:
            # Autre pays avec ville - Description unique avec détails
            city_name = city_obj.get_name(language=language)
            meta_title = f"Escorts in {city_name}, {country_name} | FuckNRoses"
            # Limiter à 60 caractères
            if len(meta_title) > 60:
                # Raccourcir le nom de la ville si nécessaire
                max_city_len = 60 - len(f"Escorts in , {country_name} | FuckNRoses")
                if max_city_len > 0 and len(city_name) > max_city_len:
                    city_name = city_name[:max_city_len].strip()
                    meta_title = f"Escorts in {city_name}, {country_name} | FuckNRoses"
                else:
                    # Si même avec ville vide c'est trop long, utiliser juste le pays
                    meta_title = f"Escorts in {country_name} | FuckNRoses"
            # Description unique avec nombre d'escorts et détails spécifiques
            # Meta description - Minimum 70 caractères, maximum 155
            meta_description = f"Discover {total_count} verified premium escorts in {city_name}, {country_name}. HD photos, reviews, secure booking."
            if len(meta_description) < 70:
                meta_description = f"Browse {total_count} verified premium escorts in {city_name}, {country_name}. Premium profiles with HD photos, verified reviews, and secure booking on FuckNRoses."
            if len(meta_description) > 155:
                meta_description = meta_description[:152] + "..."
            meta_keywords = f"{city_name} escorts, {country_name} escorts, escorts {city_name}, verified escorts {city_name}, premium escorts {city_name}"
        else:
            # Autre pays sans ville - Description unique avec détails
            meta_title = f"Escorts in {country_name} | FuckNRoses"
            # Limiter à 60 caractères
            if len(meta_title) > 60:
                # Raccourcir le nom du pays si nécessaire
                max_country_len = 60 - len("Escorts in  | FuckNRoses")
                if max_country_len > 0 and len(country_name) > max_country_len:
                    country_name = country_name[:max_country_len].strip()
                    meta_title = f"Escorts in {country_name} | FuckNRoses"
                else:
                    meta_title = "Escorts Directory | FuckNRoses"
            # Description unique avec nombre d'escorts et détails spécifiques
            # Meta description - Minimum 70 caractères, maximum 155
            meta_description = f"Browse {total_count} verified premium escorts in {country_name}. Authentic profiles, HD photos, verified reviews, secure booking on FuckNRoses."
            if len(meta_description) > 155:
                meta_description = meta_description[:152] + "..."
            meta_keywords = f"{country_name} escorts, escorts {country_name}, verified escorts {country_name}, premium escorts {country_name}"
        
        return {
            'title': meta_title,
            'description': meta_description,
            'keywords': meta_keywords
        }
    
    seo_meta = generate_seo_meta(country_obj, selected_city, current_language, total_escorts)
    
    # 🌍 SEO INTERNATIONAL: Canonical URL (sans préfixe de langue)
    canonical_url = SEOInternationalService.get_canonical_url(
        request.path.split('?')[0]
    )
    
    # 🌍 SEO INTERNATIONAL: Générer hreflang tags (utilise les URLs canoniques)
    hreflang_tags = SEOInternationalService.get_hreflang_tags(request.path, canonical_url=canonical_url)
    
    # 🌍 SEO INTERNATIONAL: Breadcrumbs
    breadcrumbs = generate_breadcrumbs(None, country_obj, selected_city, None)
    breadcrumb_schema = SEOInternationalService.generate_breadcrumb_schema(breadcrumbs)
    
    # Prepare context pour les templates + flags SEO
    is_israel_focus = bool(country_obj and country_obj.code.lower() == 'il')
    is_france_focus = bool(country_obj and country_obj.code.lower() == 'fr')
    
    context = {
        'escorts': page,
        'page_obj': page,
        'filter_form': filter_form,
        'filter_stats': filter_stats,
        'countries': countries,
        'cities': cities,
        'selected_country': country_name,
        'selected_country_obj': country_obj,
        'selected_city': city_name,
        'selected_city_obj': selected_city,
        'districts': districts,
        'city_has_districts': city_has_districts,
        'total_escorts': total_escorts,
        'filters': request.GET,
        # 🎯 SEO META TAGS OPTIMISÉS
        'meta_title': seo_meta['title'],
        'meta_description': seo_meta['description'],
        'meta_keywords': seo_meta['keywords'],
        'canonical_url': canonical_url.replace('https://fucknroses.com', ''),
        'schema_data': generate_list_schema(None, country_obj, selected_city, total_escorts, list(escorts.object_list) if hasattr(escorts, 'object_list') else list(escorts[:10])),
        'breadcrumbs': breadcrumbs,
        'breadcrumb_schema': json.dumps(breadcrumb_schema, ensure_ascii=False) if breadcrumb_schema else None,
        'hreflang_tags': hreflang_tags,
        'is_israel_focus': is_israel_focus,
        'is_france_focus': is_france_focus,
    }
    
    if is_france_focus:
        country_name_en = country_obj.get_name(language='en')
        if selected_city:
            city_name_en = selected_city.get_name(language='en')
            # Titre limité à 60 caractères
            meta_title = f"Escorts in {city_name_en}, France | FuckNRoses"
            if len(meta_title) > 60:
                # Raccourcir le nom de la ville si nécessaire
                max_city_len = 60 - len("Escorts in , France | FuckNRoses")
                if max_city_len > 0 and len(city_name_en) > max_city_len:
                    city_name_en = city_name_en[:max_city_len].strip()
                    meta_title = f"Escorts in {city_name_en}, France | FuckNRoses"
                else:
                    meta_title = f"Escorts in {city_name_en} | FuckNRoses"
            context['meta_title'] = meta_title
            context['meta_description'] = (
                f"Escort France premium directory pour {city_name_en}. Parcours {total_escorts} escorts vérifiées avec photos HD, avis réels et réservation sécurisée sur FuckNRoses."
            )
            context['meta_keywords'] = (
                f"escort france, escorts france, {city_name_en} escort, escorts {city_name_en}, escort {country_name_en}, escorts {country_name_en}"
            )
        else:
            # Titre limité à 60 caractères
            context['meta_title'] = "Escort France - Premium Directory | FuckNRoses"
            context['meta_description'] = (
                f"Trouve {total_escorts} escorts vérifiées partout en France : Paris, Marseille, Lyon, Nice… Escort France by FuckNRoses avec photos HD, avis et services VIP."
            )
            context['meta_keywords'] = (
                "escort france, escorts france, escorts paris, escorts marseille, escorts lyon, escorts nice, annuaire escort france"
            )
    
    return render(request, 'escorts_grid.html', context)

def list_escorts_district(request, country_name=None, city_name=None, district_slug=None):
    """Vue pour afficher les escorts d'un arrondissement spécifique"""
    
    # Récupérer la langue actuelle
    current_language = get_language() or 'en'
    
    # Récupérer le pays via la méthode get_by_slug
    country_obj = Country.get_by_slug(country_name, 'en')
    if not country_obj:
        country_code = country_name.replace('-', '_').lower()
        country_obj = Country.get_by_code(country_code)
    
    if not country_obj:
        raise Http404(f"Country '{country_name}' not found")
    
    # Récupérer la ville via la méthode get_by_slug
    city_obj = City.get_by_slug(city_name, country_obj, current_language)
    if not city_obj:
        raise Http404(f"City '{city_name}' not found in country '{country_name}'")
    
    # Trouver le district par son slug
    # D'abord essayer avec le code directement (ex: 'south' -> 'south')
    district_code = district_slug.replace('-', '_').lower()
    try:
        district = District.objects.get(
            code=district_code,
            city=city_obj,
            active=True
        )
    except District.DoesNotExist:
        # Si échec, parcourir tous les districts et comparer les slugs EN ANGLAIS
        # car les slugs doivent rester cohérents dans toutes les langues
        from django.utils.text import slugify
        districts = District.objects.filter(city=city_obj, active=True)
        district = None
        for d in districts:
            district_name = d.get_name('en')  # TOUJOURS en anglais pour les slugs
            if slugify(district_name) == district_slug:
                district = d
                break
        
        if not district:
            raise Http404(f"District '{district_slug}' not found in {city_obj.get_name(current_language)}")
    
    # Base query avec les relations nécessaires
    # Filtrer par district via UnicornLocation (district_1 ou district_2) - UNICORN SYSTEM
    from django.db.models import Q
    base_escorts = UnicornEscortProfile.objects.filter(
        is_active=True,
        is_complete=True,
        moderation_status='ACTIVE',
        location__city=city_obj,
        location__district_1=district
    ) | UnicornEscortProfile.objects.filter(
        is_active=True,
        is_complete=True,
        moderation_status='ACTIVE',
        location__city=city_obj,
        location__district_2=district
    )
    
    # Get total number of escorts
    total_escorts = base_escorts.count()
    
    # Add the necessary relations
    escorts = base_escorts.select_related(
        'user',
        'location',
        'location__city',
        'location__country',
        'subscription',
    ).prefetch_related(
        'media_files',
    ).distinct()
    
    # Les escorts sont déjà prêts avec leurs relations - UNICORN SYSTEM
    # Pas besoin de escorts_with_photos, on utilise directement escorts
    
    # Get all countries - UNICORN SYSTEM
    countries = Country.objects.annotate(
        escort_count=Count(
            'unicornlocation__profile',
            filter=Q(
                unicornlocation__profile__is_active=True,
                unicornlocation__profile__is_complete=True
            )
        )
    ).filter(active=True).order_by('code')
    
    # Get all cities for this country
    cities = City.objects.filter(
        country=country_obj,
        active=True
    ).order_by('code')
    
    # Get all districts for this city with escort count - UNICORN SYSTEM
    districts = District.objects.filter(
        city=city_obj,
        active=True
    ).annotate(
        escort_count=Count(
            'unicorn_location_district_1__profile',
            filter=Q(
                unicorn_location_district_1__profile__is_active=True,
                unicorn_location_district_1__profile__is_complete=True
            )
        ) + Count(
            'unicorn_location_district_2__profile',
            filter=Q(
                unicorn_location_district_2__profile__is_active=True,
                unicorn_location_district_2__profile__is_complete=True
            ),
            distinct=True
        )
    ).order_by("code")
    
    is_israel_focus = country_obj.code.lower() == 'il'
    is_france_focus = country_obj.code.lower() == 'fr'
    
    # 🌍 SEO INTERNATIONAL: Canonical URL (générée en premier pour être utilisée dans hreflang)
    canonical_url = SEOInternationalService.get_canonical_url(request.path.split('?')[0])
    
    # 🎯 SEO META TAGS - Title optimisé (limité à 60 caractères)
    district_name = shorten_district_name(district.get_name(language=current_language))
    city_name = city_obj.get_name(language=current_language)
    meta_title = f"Escorts in {district_name}, {city_name} | FuckNRoses"
    # Limiter à 60 caractères
    if len(meta_title) > 60:
        # Raccourcir le nom du district
        max_district_len = 60 - len(f"Escorts in , {city_name} | FuckNRoses")
        if max_district_len > 0:
            district_name = shorten_district_name(district.get_name(language=current_language), max_district_len)
            meta_title = f"Escorts in {district_name}, {city_name} | FuckNRoses"
        else:
            # Si même avec district vide c'est trop long, utiliser juste la ville
            meta_title = f"Escorts in {city_name} | FuckNRoses"
    
    # 🎯 SEO CONTENT - Générer le contenu SEO riche pour le district
    district_seo_content = generate_district_seo_content(
        district, city_obj, country_obj, total_escorts, language=current_language
    )
    
    # Prepare context for template
    context = {
        'escorts': escorts,  # UNICORN SYSTEM - Direct escorts queryset
        'countries': countries,
        'cities': cities,
        'districts': districts,
        'selected_country': country_name,
        'selected_country_obj': country_obj,
        'selected_city': city_name,
        'selected_city_obj': city_obj,
        'selected_district': district,
        'city_has_districts': True,  # Toujours vrai pour cette vue
        'total_escorts': total_escorts,
        'filters': request.GET,
        # 🎯 SEO META TAGS - Description unique avec détails du district
        'meta_title': meta_title,
        'meta_description': f"Discover {total_escorts} verified premium escorts in {district.get_name(language=current_language)}, {city_obj.get_name(language=current_language)}. HD photos, reviews.",
        'meta_keywords': f"{district.get_name(language=current_language)} escorts, {city_obj.get_name(language=current_language)} escorts, {country_obj.get_name(language=current_language)} escorts, verified escorts",
        # 🎯 SEO CONTENT - Contenu riche pour les districts
        'district_seo_content': district_seo_content,
        # 🌍 SEO INTERNATIONAL
        'canonical_url': canonical_url.replace('https://fucknroses.com', ''),
        'schema_data': generate_list_schema(None, country_obj, city_obj, total_escorts, list(escorts[:10]), district=district),
        'breadcrumbs': generate_breadcrumbs(None, country_obj, city_obj, district),
        'breadcrumb_schema': json.dumps(SEOInternationalService.generate_breadcrumb_schema(generate_breadcrumbs(None, country_obj, city_obj, district)), ensure_ascii=False) if generate_breadcrumbs(None, country_obj, city_obj, district) else None,
        'hreflang_tags': SEOInternationalService.get_hreflang_tags(request.path, canonical_url=canonical_url),
        'is_israel_focus': is_israel_focus,
        'is_france_focus': is_france_focus,
    }
    
    if is_israel_focus:
        # Utiliser le nom du district dans la langue actuelle, avec fallback sur 'en'
        district_name = district.get_name(language=current_language) or district.get_name(language='en')
        # Nettoyer le nom du district (enlever parenthèses, etc.)
        district_name = shorten_district_name(district_name)
        city_name = city_obj.get_name(language=current_language) or city_obj.get_name(language='en')
        
        # Titre optimisé pour Israël avec district
        israel_title = f"Escorts in {district_name}, {city_name} | FuckNRoses"
        
        # Limiter à 60 caractères
        if len(israel_title) > 60:
            max_district_len = 60 - len(f"Escorts in , {city_name} | FuckNRoses")
            if max_district_len > 0:
                district_name = shorten_district_name(district.get_name(language=current_language) or district.get_name(language='en'), max_district_len)
                israel_title = f"Escorts in {district_name}, {city_name} | FuckNRoses"
            else:
                # Si même avec district vide c'est trop long, utiliser juste la ville
                israel_title = f"Escorts in {city_name} | FuckNRoses"
        
        context['meta_title'] = israel_title
        meta_desc = f"Escort Israel: {total_escorts} verified escorts in {district_name}, {city_name}. HD photos, reviews."
        if len(meta_desc) > 155:
            meta_desc = meta_desc[:152] + "..."
        context['meta_description'] = meta_desc
        context['meta_keywords'] = (
            f"escort israel, escorts israel, {district_name} escorts, {city_name} escorts"
        )
    elif is_france_focus:
        # Pour la France, utiliser le nom du district dans la langue actuelle
        district_name = shorten_district_name(district.get_name(language=current_language))
        city_name = city_obj.get_name(language=current_language)
        
        # Format optimisé pour la France avec district
        if current_language == 'fr':
            france_title = f"Escorts à {district_name}, {city_name} | FuckNRoses"
        else:
            france_title = f"Escorts in {district_name}, {city_name} | FuckNRoses"
        
        # Limiter à 60 caractères
        if len(france_title) > 60:
            max_district_len = 60 - len(f"Escorts à , {city_name} | FuckNRoses") if current_language == 'fr' else 60 - len(f"Escorts in , {city_name} | FuckNRoses")
            if max_district_len > 0:
                district_name = shorten_district_name(district.get_name(language=current_language), max_district_len)
                if current_language == 'fr':
                    france_title = f"Escorts à {district_name}, {city_name} | FuckNRoses"
                else:
                    france_title = f"Escorts in {district_name}, {city_name} | FuckNRoses"
            else:
                # Si même avec district vide c'est trop long, utiliser juste la ville
                if current_language == 'fr':
                    france_title = f"Escorts à {city_name} | FuckNRoses"
                else:
                    france_title = f"Escorts in {city_name} | FuckNRoses"
        context['meta_title'] = france_title
        meta_desc = f"Escort France: {total_escorts} escorts vérifiées à {district_name_en}, {city_name_en}. Photos HD, avis, VIP."
        if len(meta_desc) > 155:
            meta_desc = meta_desc[:152] + "..."
        context['meta_description'] = meta_desc
        context['meta_keywords'] = (
            f"escort france, escorts france, {district_name_en} escorts, {city_name_en} escorts, escort {city_name_en}"
        )
    
    return render(request, 'escorts_grid.html', context)


def category_escorts_view(request, category, country_name=None, city_name=None, district_slug=None, gender_filter=None, pornstar_filter=False, recent_filter=False):
    """
    Vue générique pour les catégories d'escorts avec support hiérarchique
    Utilise le service de filtres propre
    """
    from datetime import datetime, timedelta
    from django.shortcuts import get_object_or_404
    from main.models import Country, City, District, UnicornEscortProfile
    
    # 🎛️ Créer le formulaire de filtres
    filter_form = UnicornEscortFilterForm(request.GET)
    
    # 🦄 Obtenir le queryset de base via le service de filtres
    base_escorts = filter_service.get_base_queryset()
    
    # 🎯 Filtrer par catégorie
    base_escorts = filter_service.filter_by_category(base_escorts, category)
    
    # 🌍 GESTION GÉOGRAPHIQUE HIÉRARCHIQUE
    selected_country = None
    selected_city = None
    selected_district = None
    city_has_districts = False
    
    # Filtrage par pays
    if country_name:
        selected_country = Country.get_by_slug(country_name, 'en')
        if not selected_country:
            selected_country = Country.get_by_code(country_name.lower())
        
        if not selected_country:
            return redirect(f'/escorts/{category}/')
        
        base_escorts = filter_service.filter_by_location(base_escorts, country=selected_country)
    
    # Filtrage par ville
    if city_name and selected_country:
        current_language = get_language() or 'en'
        selected_city = City.get_by_slug(city_name, selected_country, current_language)
        
        if not selected_city:
            selected_city = City.objects.filter(
                country=selected_country,
                name__iexact=city_name.replace('-', ' ')
            ).first()
        
        if not selected_city:
            return redirect(f'/escorts/{category}/{country_name}/')
        
        base_escorts = filter_service.filter_by_location(base_escorts, country=selected_country, city=selected_city)
        city_has_districts = District.objects.filter(city=selected_city).exists()
    
    # Filtrage par district
    if district_slug and selected_city:
        district_code = district_slug.replace('-', '_').lower()
        try:
            selected_district = District.objects.get(
                code=district_code,
                city=selected_city,
                active=True
            )
        except District.DoesNotExist:
            from django.utils.text import slugify
            districts = District.objects.filter(city=selected_city, active=True)
            selected_district = None
            for d in districts:
                if slugify(d.get_name('en')) == district_slug:
                    selected_district = d
                    break
            
            if not selected_district:
                return redirect(f'/escorts/{category}/{country_name}/{city_name}/')
        
        base_escorts = filter_service.filter_by_location(base_escorts, country=selected_country, city=selected_city, district=selected_district)
    
    # 🎛️ Appliquer les filtres depuis request.GET
    escorts = filter_service.apply_filters(base_escorts, request.GET)
    
    # 🎯 AJOUTER LE TRI PAR PLAN (VIP → PREMIUM → BASIC → FREE)
    escorts = escorts.select_related('subscription', 'subscription__plan').annotate(
        plan_priority=Case(
            When(subscription__plan__plan_type='VIP', then=Value(1)),
            When(subscription__plan__plan_type='ULTRA', then=Value(2)),
            When(subscription__plan__plan_type='PREMIUM', then=Value(3)),
            When(subscription__plan__plan_type='BASIC', then=Value(4)),
            default=Value(5),  # FREE (plan=NULL)
            output_field=IntegerField()
        )
    ).order_by('plan_priority', '-created_at')
    
    # 📄 Pagination
    escorts_page = filter_service.paginate(escorts, request.GET.get('page', 1), per_page=24)
    
    # Get filter stats
    filter_stats = filter_service.get_filter_stats(escorts)
    
    # 🌍 DONNÉES GÉOGRAPHIQUES POUR LA SIDEBAR
    # Get all countries + counts
    countries = Country.objects.annotate(
        escort_count=Count(
            'unicornlocation__profile',
            filter=Q(
                unicornlocation__profile__is_active=True,
                unicornlocation__profile__moderation_status='ACTIVE'
            ),
            distinct=True
        )
    ).filter(active=True).order_by('code')
    
    # Get cities for selected country (avec compteur)
    cities = []
    if selected_country:
        cities = City.objects.select_related('country').filter(
            country=selected_country,
            active=True
        ).annotate(
            escort_count=Count(
                'unicornlocation__profile',
                filter=Q(
                    unicornlocation__profile__is_active=True,
                    unicornlocation__profile__moderation_status='ACTIVE'
                ),
                distinct=True
            )
        ).order_by('-escort_count', 'code')[:300]
    
    # Get districts for selected city with escort count - UNICORN SYSTEM
    districts = []
    if selected_city and city_has_districts:
        districts = District.objects.filter(
            city=selected_city
        ).annotate(
            escort_count=Count(
                'unicorn_location_district_1__profile',
                filter=Q(
                    unicorn_location_district_1__profile__is_active=True,
                    unicorn_location_district_1__profile__is_complete=True
                )
            ) + Count(
                'unicorn_location_district_2__profile',
                filter=Q(
                    unicorn_location_district_2__profile__is_active=True,
                    unicorn_location_district_2__profile__is_complete=True
                ),
                distinct=True
            )
        ).order_by('code')
    
    # Get filter choices from EscortProfile/UnicornEscortProfile models
    # Ces champs sont dans UnicornEscortProfile, pas EscortProfile
    # Pour l'instant, on les désactive car ils ne sont pas utilisés dans cette vue
    hair_color_choices = []
    hair_length_choices = []
    ethnicity_choices = []
    breast_choices = []
    cup_size_choices = []
    gender_choices = []
    eye_color_choices = []
    pubic_hair_choices = []
    sexual_orientation_choices = []
    smoking_choices = []
    drinking_choices = []
    tattoo_choices = []
    piercings_choices = []
    category_choices = []
    registration_type_choices = []
    plan_type_choices = []
    services_offered_for_choices = []

    # Mettre à jour filter_stats avec le total depuis la pagination
    filter_stats['total'] = escorts.count()

    # 🎯 TITRE DYNAMIQUE POUR LA PAGE
    category_title = None
    # Get current language
    current_language = get_language() or 'en'
    
    if category == 'girls':
        if selected_district:
            district_name = shorten_district_name(selected_district.get_name(language=current_language))
            category_title = f"Girls in {district_name}, {selected_city.get_name(language=current_language)}"
        elif selected_city:
            category_title = f"Girls in {selected_city.get_name(language=current_language)}, {selected_country.get_name(language=current_language)}"
        elif selected_country:
            category_title = f"Girls in {selected_country.get_name(language=current_language)}"
        else:
            category_title = "All Girls"
    elif category == 'boys':
        if selected_district:
            district_name = shorten_district_name(selected_district.get_name(language=current_language))
            category_title = f"Boys in {district_name}, {selected_city.get_name(language=current_language)}"
        elif selected_city:
            category_title = f"Boys in {selected_city.get_name(language=current_language)}, {selected_country.get_name(language=current_language)}"
        elif selected_country:
            category_title = f"Boys in {selected_country.get_name(language=current_language)}"
        else:
            category_title = "All Boys"
    elif category == 'trans':
        if selected_district:
            district_name = shorten_district_name(selected_district.get_name(language=current_language))
            category_title = f"Trans in {district_name}, {selected_city.get_name(language=current_language)}"
        elif selected_city:
            category_title = f"Trans in {selected_city.get_name(language=current_language)}, {selected_country.get_name(language=current_language)}"
        elif selected_country:
            category_title = f"Trans in {selected_country.get_name(language=current_language)}"
        else:
            category_title = "All Trans"
    elif category == 'pornstars':
        if selected_district:
            district_name = shorten_district_name(selected_district.get_name(language=current_language))
            category_title = f"Pornstars in {district_name}, {selected_city.get_name(language=current_language)}"
        elif selected_city:
            category_title = f"Pornstars in {selected_city.get_name(language=current_language)}, {selected_country.get_name(language=current_language)}"
        elif selected_country:
            category_title = f"Pornstars in {selected_country.get_name(language=current_language)}"
        else:
            category_title = "All Pornstars"
    else:
        category_title = f"All {category.capitalize()}"

    # 🌍 DONNÉES GÉOGRAPHIQUES POUR LA SIDEBAR
    countries = Country.objects.filter(active=True).order_by('code')
    
    cities = []
    if selected_country:
        cities = City.objects.filter(
            country=selected_country,
            active=True
        ).annotate(
            escort_count=Count(
                'unicornlocation__profile',
                filter=Q(
                    unicornlocation__profile__is_active=True,
                    unicornlocation__profile__moderation_status='ACTIVE'
                )
            )
        ).order_by('-escort_count', 'code')  # ✅ TRIER PAR NOMBRE D'ESCORTS DÉCROISSANT
    
    districts = []
    if selected_city and city_has_districts:
        districts = District.objects.filter(
            city=selected_city
        ).annotate(
            escort_count=Count(
                'unicorn_location_district_1__profile',
                filter=Q(
                    unicorn_location_district_1__profile__is_active=True,
                    unicorn_location_district_1__profile__is_complete=True
                )
            ) + Count(
                'unicorn_location_district_2__profile',
                filter=Q(
                    unicorn_location_district_2__profile__is_active=True,
                    unicorn_location_district_2__profile__is_complete=True
                ),
                distinct=True
            )
        ).order_by('code')
    
    # 🎯 TITRE DYNAMIQUE POUR LA PAGE
    category_title = None
    current_language = get_language() or 'en'
    
    if category == 'girls':
        if selected_district:
            district_name = shorten_district_name(selected_district.get_name(language=current_language))
            category_title = f"Girls in {district_name}, {selected_city.get_name(language=current_language)}"
        elif selected_city:
            category_title = f"Girls in {selected_city.get_name(language=current_language)}, {selected_country.get_name(language=current_language)}"
        elif selected_country:
            category_title = f"Girls in {selected_country.get_name(language=current_language)}"
        else:
            category_title = "All Girls"
    elif category == 'boys':
        if selected_district:
            district_name = shorten_district_name(selected_district.get_name(language=current_language))
            category_title = f"Boys in {district_name}, {selected_city.get_name(language=current_language)}"
        elif selected_city:
            category_title = f"Boys in {selected_city.get_name(language=current_language)}, {selected_country.get_name(language=current_language)}"
        elif selected_country:
            category_title = f"Boys in {selected_country.get_name(language=current_language)}"
        else:
            category_title = "All Boys"
    elif category == 'trans':
        if selected_district:
            district_name = shorten_district_name(selected_district.get_name(language=current_language))
            category_title = f"Trans in {district_name}, {selected_city.get_name(language=current_language)}"
        elif selected_city:
            category_title = f"Trans in {selected_city.get_name(language=current_language)}, {selected_country.get_name(language=current_language)}"
        elif selected_country:
            category_title = f"Trans in {selected_country.get_name(language=current_language)}"
        else:
            category_title = "All Trans"
    elif category == 'pornstars':
        if selected_district:
            district_name = shorten_district_name(selected_district.get_name(language=current_language))
            category_title = f"Pornstars in {district_name}, {selected_city.get_name(language=current_language)}"
        elif selected_city:
            category_title = f"Pornstars in {selected_city.get_name(language=current_language)}, {selected_country.get_name(language=current_language)}"
        elif selected_country:
            category_title = f"Pornstars in {selected_country.get_name(language=current_language)}"
        else:
            category_title = "All Pornstars"
    else:
        category_title = f"All {category.capitalize()}"

    # Prepare context for template
    is_israel_focus = bool(selected_country and selected_country.code.lower() == 'il')
    is_france_focus = bool(selected_country and selected_country.code.lower() == 'fr')
    
    # 🎯 SEO: Générer location_str pour meta description unique (inclut districts si disponible)
    if selected_district and selected_city:
        location_str = f" in {selected_district.get_name(language=current_language)}, {selected_city.get_name(language=current_language)}"
    elif selected_city:
        location_str = f" in {selected_city.get_name(language=current_language)}, {selected_country.get_name(language=current_language)}"
    elif selected_country:
        location_str = f" in {selected_country.get_name(language=current_language)}"
    else:
        location_str = " worldwide"
    
    context = {
        'escorts': escorts_page,
        'page_obj': escorts_page,
        'filter_form': filter_form,
        'filter_stats': filter_stats,
        'countries': countries,
        'cities': cities,
        'districts': districts,
        'selected_country': selected_country.get_name(language=current_language) if selected_country else None,
        'selected_country_obj': selected_country,
        'selected_city': selected_city.get_name(language=current_language) if selected_city else None,
        'selected_city_obj': selected_city,
        'selected_district': selected_district,
        'city_has_districts': city_has_districts,
        'total_escorts': filter_stats['total'],
        'category': category,
        'current_category': category,
        'category_title': category_title,
        'gender_filter': gender_filter,
        'pornstar_filter': pornstar_filter,
        'recent_filter': recent_filter,
        'filters': request.GET,
    }
    
    # 🎯 SEO META TAGS - Description unique avec catégorie et localisation - Limité à 60 caractères
    meta_title = f"{category_title} - Verified | FuckNRoses"
    if len(meta_title) > 60:
        meta_title = f"{category_title} | FuckNRoses"
        if len(meta_title) > 60:
            # Raccourcir category_title si nécessaire
            max_title_len = 60 - len(" | FuckNRoses")
            if max_title_len > 0 and len(category_title) > max_title_len:
                category_title_short = category_title[:max_title_len].strip()
                meta_title = f"{category_title_short} | FuckNRoses"
            else:
                meta_title = f"{category.capitalize()} Escorts | FuckNRoses"
    context['meta_title'] = meta_title
    # Meta description - Minimum 70 caractères, maximum 155
    context['meta_description'] = f"Browse {filter_stats['total']} verified {category} escorts{location_str}. HD photos, reviews, secure booking on FuckNRoses."
    if len(context['meta_description']) < 70:
        context['meta_description'] = f"Discover {filter_stats['total']} verified {category} escorts{location_str}. Premium profiles with HD photos, verified reviews, and secure booking on FuckNRoses."
    if len(context['meta_description']) > 155:
        context['meta_description'] = context['meta_description'][:152] + "..."
    context['meta_keywords'] = f"{category} escorts, " + \
                        (f"{selected_city.get_name(language=current_language)} escorts, " if selected_city else "") + \
                        (f"{selected_country.get_name(language=current_language)} escorts, " if selected_country else "") + \
                        "verified escorts, premium escorts, escort directory"
    context['canonical_url'] = request.path.split('?')[0]  # Remove query params
    context['schema_data'] = generate_list_schema(category, selected_country, selected_city, filter_stats['total'], list(escorts.object_list) if hasattr(escorts, 'object_list') else list(escorts[:10]))
    context['breadcrumbs'] = generate_breadcrumbs(category, selected_country, selected_city, selected_district)
    context['is_israel_focus'] = is_israel_focus
    context['is_france_focus'] = is_france_focus
    
    if is_israel_focus:
        country_name_en = selected_country.get_name(language='en')
        if selected_city:
            city_name_en = selected_city.get_name(language='en')
            # Titre optimisé et limité à 60 caractères
            israel_title = f"{category.capitalize()} in {city_name_en} | FuckNRoses"
            if len(israel_title) > 60:
                # Raccourcir le nom de la ville si nécessaire
                max_city_len = 60 - len(f"{category.capitalize()} in  | FuckNRoses")
                if max_city_len > 0 and len(city_name_en) > max_city_len:
                    city_name_en = city_name_en[:max_city_len].strip()
                    israel_title = f"{category.capitalize()} in {city_name_en} | FuckNRoses"
                else:
                    israel_title = f"{category.capitalize()} Escorts | FuckNRoses"
            context['meta_title'] = israel_title
            context['meta_description'] = (
                f"Escort Israel {category} directory: {filter_stats['total']} verified escorts in {city_name_en}. HD photos, reviews."
            )
            if len(context['meta_description']) > 155:
                context['meta_description'] = context['meta_description'][:152] + "..."
            context['meta_keywords'] = (
                f"escort israel, escorts israel, {category} escorts israel, {city_name_en} escorts, premium escorts"
            )
        else:
            # Titre optimisé et limité à 60 caractères
            israel_title = f"{category.capitalize()} Escorts Israel | FuckNRoses"
            if len(israel_title) > 60:
                israel_title = f"{category.capitalize()} Escorts | FuckNRoses"
            context['meta_title'] = israel_title
            context['meta_description'] = (
                f"Escort Israel {category} directory: {filter_stats['total']} verified escorts in Tel Aviv, Jerusalem, Haifa. HD photos, reviews."
            )
            if len(context['meta_description']) > 155:
                context['meta_description'] = context['meta_description'][:152] + "..."
            context['meta_keywords'] = (
                f"escort israel, escorts israel, {category} escorts israel, israeli escorts, vip escort israel"
            )
    elif is_france_focus:
        country_name_en = selected_country.get_name(language='en')
        if selected_district and selected_city:
            # Inclure le district dans le titre pour la France
            district_name = shorten_district_name(selected_district.get_name(language=current_language))
            city_name = selected_city.get_name(language=current_language)
            if current_language == 'fr':
                france_title = f"{category.capitalize()} à {district_name}, {city_name} | FuckNRoses"
            else:
                france_title = f"{category.capitalize()} in {district_name}, {city_name} | FuckNRoses"
            # Limiter à 60 caractères
            if len(france_title) > 60:
                max_district_len = 60 - len(f"{category.capitalize()} à , {city_name} | FuckNRoses") if current_language == 'fr' else 60 - len(f"{category.capitalize()} in , {city_name} | FuckNRoses")
                if max_district_len > 0:
                    district_name = shorten_district_name(selected_district.get_name(language=current_language), max_district_len)
                    if current_language == 'fr':
                        france_title = f"{category.capitalize()} à {district_name}, {city_name} | FuckNRoses"
                    else:
                        france_title = f"{category.capitalize()} in {district_name}, {city_name} | FuckNRoses"
                else:
                    # Si même avec district vide c'est trop long, utiliser juste la ville
                    if current_language == 'fr':
                        france_title = f"{category.capitalize()} à {city_name} | FuckNRoses"
                    else:
                        france_title = f"{category.capitalize()} in {city_name} | FuckNRoses"
            context['meta_title'] = france_title
            context['meta_description'] = (
                f"Escort France {category} directory à {district_name}, {city_name}. {filter_stats['total']} escorts vérifiées, photos HD, avis, services VIP."
            )
            context['meta_keywords'] = (
                f"escort france, escorts france, {category} escorts france, {district_name} escorts, {city_name} escorts, escort {city_name}, premium escorts {country_name_en}"
            )
        elif selected_city:
            city_name = selected_city.get_name(language=current_language) or selected_city.get_name(language='en')
            # Titre optimisé et limité à 60 caractères
            if current_language == 'fr':
                france_title = f"{category.capitalize()} à {city_name} | FuckNRoses"
            else:
                france_title = f"{category.capitalize()} in {city_name} | FuckNRoses"
            if len(france_title) > 60:
                # Raccourcir le nom de la ville si nécessaire
                max_city_len = 60 - len(f"{category.capitalize()} à  | FuckNRoses") if current_language == 'fr' else 60 - len(f"{category.capitalize()} in  | FuckNRoses")
                if max_city_len > 0 and len(city_name) > max_city_len:
                    city_name = city_name[:max_city_len].strip()
                    if current_language == 'fr':
                        france_title = f"{category.capitalize()} à {city_name} | FuckNRoses"
                    else:
                        france_title = f"{category.capitalize()} in {city_name} | FuckNRoses"
                else:
                    france_title = f"{category.capitalize()} Escorts | FuckNRoses"
            context['meta_title'] = france_title
            context['meta_description'] = (
                f"Escort France {category} directory à {city_name}. {filter_stats['total']} escorts vérifiées, photos HD, avis."
            )
            if len(context['meta_description']) > 155:
                context['meta_description'] = context['meta_description'][:152] + "..."
            context['meta_keywords'] = (
                f"escort france, escorts france, {category} escorts france, {city_name} escorts, escort {city_name}, premium escorts"
            )
        else:
            # Titre optimisé et limité à 60 caractères
            france_title = f"{category.capitalize()} Escorts France | FuckNRoses"
            if len(france_title) > 60:
                france_title = f"{category.capitalize()} Escorts | FuckNRoses"
            context['meta_title'] = france_title
            context['meta_description'] = (
                f"Escort France {category} directory: {filter_stats['total']} escorts vérifiées dans Paris, Lyon, Marseille, Nice. Photos HD, avis."
            )
            if len(context['meta_description']) > 155:
                context['meta_description'] = context['meta_description'][:152] + "..."
            context['meta_keywords'] = (
                f"escort france, escorts france, {category} escorts france, escorts paris, escorts lyon, escorts marseille"
            )
    
    return render(request, 'escorts_grid.html', context)


def boys_list(request):
    """Vue pour la catégorie BOYS - utilise escorts_grid avec filtre gender"""
    return category_escorts_view(request, category='boys', gender_filter='male')

@age_verification_required
def girls_list(request):
    """Vue pour la catégorie GIRLS - utilise escorts_grid avec filtre gender"""
    return category_escorts_view(request, category='girls', gender_filter='female')

@age_verification_required
def trans_list(request):
    """Vue pour la catégorie TRANS - utilise escorts_grid avec filtre gender"""
    return category_escorts_view(request, category='trans', gender_filter='trans')

@age_verification_required



@age_verification_required
def pornstars_list(request):
    """Vue pour la catégorie PORNSTARS - utilise escorts_grid avec filtre pornstar"""
    return category_escorts_view(request, category='pornstars', pornstar_filter=True) 

@age_verification_required
def trending_escorts_list(request):
    """Vue pour la page TENDANCE - Algorithme personnalisé basé sur l'activité avec Vue.js"""
    from django.shortcuts import render
    from django.db.models import Count, Q, Avg
    from django.core.paginator import Paginator
    from django.utils import timezone
    from datetime import timedelta
    from main.models import UnicornEscortProfile
    import json
    
    # Date limite pour l'activité récente (7 derniers jours)
    recent_date = timezone.now() - timedelta(days=7)
    
    # Récupérer les escorts avec leurs statistiques
    escorts = UnicornEscortProfile.objects.filter(
        is_active=True,
        moderation_status='ACTIVE'
    ).select_related(
        'user',
        'location',
        'location__city',
        'location__country',
        'subscription',
        'subscription__plan'
    ).prefetch_related(
        'media_files',
        'reviews',
        'favorited_by'
    ).annotate(
        # Nombre de favoris (nouveaux followers)
        new_favorites=Count('favorited_by', filter=Q(favorited_by__created_at__gte=recent_date)),
        total_favorites=Count('favorited_by'),
        
        # Nombre de vues (approximé par le nombre de reviews récentes)
        new_views=Count('reviews', filter=Q(reviews__created_at__gte=recent_date)),
        
        # Interactions utilisateur (reviews + favoris récents)
        new_interactions=Count('reviews', filter=Q(reviews__created_at__gte=recent_date)) + Count('favorited_by', filter=Q(favorited_by__created_at__gte=recent_date)),
        
        # Rating moyen
        avg_rating=Avg('reviews__rating'),
        total_reviews=Count('reviews')
    ).filter(
        # Au moins une activité (reviews OU favoris)
        Q(total_reviews__gt=0) | Q(total_favorites__gt=0)
    ).order_by(
        '-new_favorites',
        '-new_views',
        '-total_favorites',
        '-total_reviews'
    )
    
    # Pagination (20 escorts par page)
    paginator = Paginator(escorts, 20)
    page_number = request.GET.get('page')
    escorts_page = paginator.get_page(page_number)
    
    context = {
        "escorts": escorts_page,
        "page_obj": escorts_page,
        "total_escorts": paginator.count,
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': 'Trending Escorts - Most Popular Verified Profiles | FuckNRoses',
        'meta_description': f'Discover {paginator.count} trending verified escorts. Most popular profiles with highest ratings, newest reviews, most favorites. Hot escorts in Israel, France, Russia, worldwide.',
        'meta_keywords': 'trending escorts, popular escorts, hot escorts, verified escorts, escort directory, premium escorts',
    }
    
    return render(request, "trending_escorts.html", context)
