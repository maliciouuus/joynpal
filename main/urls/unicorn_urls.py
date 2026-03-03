"""
URLs pour les fonctionnalités Unicorn (wizard, sections, media, location, reviews, favorites)
"""
from django.urls import path
from django.views.generic import RedirectView
from ..views import unicorn_wizard
from ..views.unicorn_escort import unicorn_delete_profile
from ..views.unicorn_review_views import submit_review, edit_review, delete_review
from ..views.unicorn_favorites_views import toggle_favorite, list_favorites, clear_all_favorites
from ..views import unicorn_sections_api
from ..views import unicorn_media_api
from ..views import unicorn_location_api
from ..views.unicorn_api import UnicornAPIView
from ..views.agency_api import get_cities_by_country, get_countries_list

# app_name défini dans main/urls/__init__.py
urlpatterns = [
    # 🦄 Unicorn Profile Management (redirige vers wizard)
    path('private-area/unicorn/', RedirectView.as_view(url='/private-area/unicorn/wizard/step/1/', permanent=False), name='unicorn_manage_profiles'),
    path('private-area/unicorn/delete/<int:profile_id>/', unicorn_delete_profile, name='delete_unicorn_profile'),
    
    # 🧙 Unicorn Wizard (Step-by-step system)  
    path('private-area/unicorn/wizard/step/<int:step>/', unicorn_wizard.wizard_step, name='unicorn_wizard_step'),
    path('private-area/unicorn/wizard/complete/', unicorn_wizard.wizard_complete, name='unicorn_wizard_complete'),
    path('private-area/unicorn/wizard/reset/', unicorn_wizard.wizard_reset, name='unicorn_wizard_reset'),
    
    # 🦄 Unicorn Reviews
    path('escort/<slug:slug>/review/submit/', submit_review, name='submit_unicorn_review'),
    path('review/<int:review_id>/edit/', edit_review, name='edit_unicorn_review'),
    path('review/<int:review_id>/delete/', delete_review, name='delete_unicorn_review'),
    
    # 💖 Unicorn Favorites
    path('escort/<slug:slug>/favorite/toggle/', toggle_favorite, name='toggle_unicorn_favorite'),
    path('private-area/favorites/', list_favorites, name='unicorn_favorites_list'),
    path('private-area/favorites/clear/', clear_all_favorites, name='clear_unicorn_favorites'),
    
    # 🦄 Unicorn API
    path('api/unicorn/profile/', UnicornAPIView.as_view(), name='unicorn_api'),
    
    # 🎯 Unicorn Sections API (Section-by-section saving)
    path('api/unicorn/sections/basic-info/', unicorn_sections_api.save_basic_info, name='save_basic_info'),
    path('api/unicorn/sections/contact-info/', unicorn_sections_api.save_contact_info, name='save_contact_info'),
    path('api/unicorn/sections/services/', unicorn_sections_api.save_services, name='save_services'),
    path('api/unicorn/sections/pricing/', unicorn_sections_api.save_pricing, name='save_pricing'),
    path('api/unicorn/sections/availability/', unicorn_sections_api.save_availability, name='save_availability'),
    path('api/unicorn/sections/creator/', unicorn_sections_api.save_creator, name='save_creator'),
    path('api/unicorn/sections/location/', unicorn_sections_api.save_location, name='save_location'),
    path('api/unicorn/sections/languages/', unicorn_sections_api.save_languages, name='save_languages'),
    
    # 💾 Unicorn Draft API (Auto-save)
    path('api/unicorn/draft/', unicorn_sections_api.save_draft, name='save_draft'),
    
    # 📸 Media API URLs
    path('api/unicorn/media/', unicorn_media_api.MediaAPIView.as_view(), name='media_api'),
    path('api/unicorn/media/<int:media_id>/', unicorn_media_api.MediaDetailAPIView.as_view(), name='media_detail_api'),
    path('api/unicorn/media/reorder/', unicorn_media_api.reorder_photos, name='reorder_photos'),
    path('api/unicorn/media/session/', unicorn_media_api.create_upload_session, name='create_upload_session'),
    
    # 🦄 Unicorn Location API
    path('api/unicorn/location/countries/', unicorn_location_api.get_countries, name='unicorn_location_countries'),
    path('api/unicorn/location/cities/', unicorn_location_api.get_cities_by_country, name='unicorn_location_cities'),
    path('api/unicorn/location/districts/', unicorn_location_api.get_districts_by_city, name='unicorn_location_districts'),
    
    # 🏢 Agency API
    path('api/agency/cities/', get_cities_by_country, name='agency_cities_api'),
    path('api/agency/countries/', get_countries_list, name='agency_countries_api'),
]

