"""
API endpoints pour les agences
"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from ..models import City, Country
import json


@login_required
@require_http_methods(["GET"])
def get_cities_by_country(request):
    """
    API endpoint pour récupérer les villes d'un pays
    GET /api/agency/cities/?country_id=123
    """
    try:
        country_id = request.GET.get('country_id')
        language = request.GET.get('lang', getattr(request, 'LANGUAGE_CODE', 'en'))
        
        if not country_id:
            return JsonResponse({
                'success': False,
                'error': 'country_id parameter is required'
            }, status=400)
        
        # Vérifier que le pays existe
        try:
            country = Country.objects.get(id=country_id, active=True)
        except Country.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Country not found or inactive'
            }, status=404)
        
        # Récupérer les villes du pays
        cities = City.objects.filter(
            country_id=country_id,
            active=True
        ).order_by('code')
        
        # Formater la réponse avec traduction
        cities_data = []
        for city in cities:
            # Utiliser la langue de la requête pour la traduction
            city_name = city.get_name(language=language)
            cities_data.append({
                'id': city.id,
                'code': city.code,
                'name': city_name,
                'has_districts': city.has_districts
            })
        
        # Traduire aussi le nom du pays
        country_name = country.get_name(language=language)
        
        return JsonResponse({
            'success': True,
            'cities': cities_data,
            'country_name': country_name
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Server error: {str(e)}'
        }, status=500)


@login_required
@require_http_methods(["GET"])
def get_countries_list(request):
    """
    API endpoint pour récupérer la liste des pays
    GET /api/agency/countries/
    """
    try:
        language = request.GET.get('lang', getattr(request, 'LANGUAGE_CODE', 'en'))
        countries = Country.objects.filter(active=True).order_by('code')
        
        countries_data = []
        for country in countries:
            # Utiliser la langue de la requête pour la traduction
            country_name = country.get_name(language=language)
            countries_data.append({
                'id': country.id,
                'code': country.code,
                'name': country_name
            })
        
        return JsonResponse({
            'success': True,
            'countries': countries_data
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Server error: {str(e)}'
        }, status=500)
