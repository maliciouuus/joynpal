"""
API Views for Unicorn Location Form
Gestion des requêtes AJAX pour le formulaire de localisation
"""
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.utils import translation
from django.utils.translation import get_language
import json

from ..models import Country, City, District


def get_countries(request):
    """Vue pour récupérer tous les pays actifs"""
    try:
        # Récupérer la langue depuis la session/cookie de la requête
        current_language = (
            request.session.get('django_language') or 
            request.COOKIES.get('django_language') or
            request.LANGUAGE_CODE or 
            get_language() or 
            'en'
        )
        if '-' in current_language:
            current_language = current_language.split('-')[0]
        
        # Récupérer tous les pays actifs
        countries = Country.objects.filter(active=True).order_by('-priority', 'code')
        
        # Formater les données avec les noms traduits
        countries_data = []
        for country in countries:
            countries_data.append({
                'id': country.id,
                'code': country.code,
                'name': country.get_name(current_language),  # Utilise le système de traduction JSON
                'priority': country.priority
            })
        
        return JsonResponse({
            'success': True,
            'countries': countries_data
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


def get_cities_by_country(request):
    """Vue pour récupérer les villes d'un pays via country_id"""
    country_id = request.GET.get('country_id')
    
    if not country_id:
        return JsonResponse({'success': False, 'error': 'Country ID required'})
    
    try:
        # Récupérer la langue depuis la session/cookie de la requête
        # Vérifier dans l'ordre : session, cookie, Accept-Language header, défaut 'en'
        current_language = (
            request.session.get('django_language') or 
            request.COOKIES.get('django_language') or
            request.LANGUAGE_CODE or 
            get_language() or 
            'en'
        )
        
        # Normaliser le code de langue (ex: 'he-IL' -> 'he')
        if '-' in current_language:
            current_language = current_language.split('-')[0]
        
        print(f"🌍 API Language detected: {current_language}")  # Debug
        
        # Récupérer le pays
        country = Country.objects.get(id=country_id, active=True)
        
        # Récupérer les villes du pays
        cities = City.objects.filter(
            country=country,
            active=True
        ).order_by('code')
        
        # Formater les données avec les noms traduits
        cities_data = []
        for city in cities:
            cities_data.append({
                'id': city.id,
                'code': city.code,
                'name': city.get_name(current_language),  # Utilise le système de traduction JSON
                'has_districts': city.has_districts
            })
        
        return JsonResponse({
            'success': True,
            'cities': cities_data,
            'country_name': country.get_name(current_language)
        })
        
    except Country.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Country not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


def get_districts_by_city(request):
    """Vue pour récupérer les quartiers d'une ville via city_id"""
    city_id = request.GET.get('city_id')
    
    if not city_id:
        return JsonResponse({'success': False, 'error': 'City ID required'})
    
    try:
        # Récupérer la langue depuis la session/cookie de la requête
        current_language = (
            request.session.get('django_language') or 
            request.COOKIES.get('django_language') or
            request.LANGUAGE_CODE or 
            get_language() or 
            'en'
        )
        if '-' in current_language:
            current_language = current_language.split('-')[0]
        
        print(f"🌍 API Language detected: {current_language}")  # Debug
        
        # Récupérer la ville
        city = City.objects.get(id=city_id, active=True)
        
        # Vérifier si la ville a des quartiers
        if not city.has_districts:
            return JsonResponse({
                'success': True,
                'districts': [],
                'city_name': city.get_name(current_language),
                'message': 'This city has no districts'
            })
        
        # Récupérer les quartiers de la ville
        districts = District.objects.filter(
            city=city,
            active=True
        ).order_by('code')
        
        # Formater les données avec les noms traduits
        districts_data = []
        for district in districts:
            districts_data.append({
                'id': district.id,
                'code': district.code,
                'name': district.get_name(current_language),  # Utilise le système de traduction JSON
                'postal_code': district.postal_code or ''
            })
        
        return JsonResponse({
            'success': True,
            'districts': districts_data,
            'city_name': city.get_name(current_language)
        })
        
    except City.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'City not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})