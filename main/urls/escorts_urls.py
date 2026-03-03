"""
URLs pour les pages escorts (list, detail, category, search, trending, reviews, agencies)
"""
from django.urls import path
from django.views.generic import RedirectView
from django.shortcuts import redirect
from ..views.escorts.escort_list_views import list_escorts, list_escorts_district, trending_escorts_list, category_escorts_view
from ..views.escorts.escort_category_views import (
    girls_list,
    boys_list,
    trans_list,
    pornstars_list
)
from ..views.core.agency_views import agencies_list, agency_detail
from ..views.review_views import all_reviews
from ..views.escorts.search_views import advanced_search, autocomplete_search
from ..views.unicorn_detail_view import unicorn_escort_detail
from ..views import report_views

# app_name défini dans main/urls/__init__.py
urlpatterns = [
    # URLs des escorts - LES SPÉCIFIQUES EN PREMIER !
    # URLs pour les catégories (girls, boys, trans, creators) avec localisation
    path("escorts/girls/", girls_list, name="girls_list"),
    path("escorts/girls/<str:country_name>/", lambda r, **kw: category_escorts_view(r, category='girls', **kw), name="girls_country"),
    path("escorts/girls/<str:country_name>/<str:city_name>/", lambda r, **kw: category_escorts_view(r, category='girls', **kw), name="girls_city"),
    path("escorts/girls/<str:country_name>/<str:city_name>/<str:district_slug>/", lambda r, **kw: category_escorts_view(r, category='girls', **kw), name="girls_district"),
    
    path("escorts/boys/", boys_list, name="boys_list"),
    path("escorts/boys/<str:country_name>/", lambda r, **kw: category_escorts_view(r, category='boys', **kw), name="boys_country"),
    path("escorts/boys/<str:country_name>/<str:city_name>/", lambda r, **kw: category_escorts_view(r, category='boys', **kw), name="boys_city"),
    path("escorts/boys/<str:country_name>/<str:city_name>/<str:district_slug>/", lambda r, **kw: category_escorts_view(r, category='boys', **kw), name="boys_district"),
    
    path("escorts/trans/", trans_list, name="trans_list"),
    path("escorts/trans/<str:country_name>/", lambda r, **kw: category_escorts_view(r, category='trans', **kw), name="trans_country"),
    path("escorts/trans/<str:country_name>/<str:city_name>/", lambda r, **kw: category_escorts_view(r, category='trans', **kw), name="trans_city"),
    path("escorts/trans/<str:country_name>/<str:city_name>/<str:district_slug>/", lambda r, **kw: category_escorts_view(r, category='trans', **kw), name="trans_district"),
    
    path("escorts/creators/", pornstars_list, name="creators_list"),
    path("escorts/creators/<str:country_name>/", lambda r, **kw: category_escorts_view(r, category='creators', **kw), name="creators_country"),
    path("escorts/creators/<str:country_name>/<str:city_name>/", lambda r, **kw: category_escorts_view(r, category='creators', **kw), name="creators_city"),
    path("escorts/creators/<str:country_name>/<str:city_name>/<str:district_slug>/", lambda r, **kw: category_escorts_view(r, category='creators', **kw), name="creators_district"),
    
    # Legacy URLs - Redirect pornstars to creators
    path("escorts/pornstars/", RedirectView.as_view(url='/escorts/creators/', permanent=True), name="pornstars_list"),
    path("escorts/pornstars/<path:path>/", RedirectView.as_view(pattern_name='main:creators_list', permanent=True), name="pornstars_redirect"),
    
    # URLs génériques (sans catégorie)
    path("escorts/", list_escorts, name="list_escorts"),
    path("escorts/<str:country_name>/", list_escorts, name="list_escorts_country"),
    path("escorts/<str:country_name>/<str:city_name>/", list_escorts, name="list_escorts_city"),
    path("escorts/<str:country_name>/<str:city_name>/<str:district_slug>/", list_escorts_district, name="list_escorts_district"),
    path("trending/", trending_escorts_list, name="trending_escorts_list"),
    
    # 🦄 Unicorn Escort Detail (Public)
    path('escort/<slug:slug>/', unicorn_escort_detail, name='unicorn_escort_detail'),
    
    # URLs des agences
    path("agencies/", agencies_list, name="agencies"),
    path("agencies/<slug:slug>/", agency_detail, name="agency_detail"),
    
    # URLs des avis
    path("reviews/", all_reviews, name="all_reviews"),
    
    # 🔍 Advanced Search
    path('search/', advanced_search, name='advanced_search'),
    path('api/search/autocomplete/', autocomplete_search, name='search_autocomplete'),
    
    # 🚨 Report System
    path('escort/<slug:profile_slug>/report/', report_views.report_profile, name='report_profile'),
    path('my-reports/', report_views.my_reports, name='my_reports'),
    path('report/<int:report_id>/status/', report_views.report_status, name='report_status'),
]

