"""
URLs pour les pages core (index, age verification, pages statiques, sitemap)
"""
from django.urls import path
from ..views.seo_views import sitemap_index_view, sitemap_section_view
from ..views.core.index import index
from ..views.core.age_verification import age_verification
from ..views.core.static_views import (
    faq,
    privacy_policy,
    terms_of_service,
    human_trafficking_report,
    dispute_abuse,
    cookie_policy,
    banner,
)
from ..views.core.video_views import (
    video_gallery,
    video_player,
    video_api,
    toggle_video_like,
)

# app_name défini dans main/urls/__init__.py
urlpatterns = [
    # URLs principales
    path("", index, name="index"),
    path("age-verification/", age_verification, name="age_verification"),
    
    # Videos - TikTok Style
    path("videos/", video_gallery, name="video_gallery"),
    path("video/<int:video_id>/", video_player, name="video_player"),
    path("api/videos/", video_api, name="video_api"),
    path("api/videos/<int:video_id>/like/", toggle_video_like, name="toggle_video_like"),
    
    # Pages statiques
    path("faq/", faq, name="faq"),
    path("privacy-policy/", privacy_policy, name="privacy_policy"),
    path("terms-of-service/", terms_of_service, name="terms_of_service"),
    path("human-trafficking-report/", human_trafficking_report, name="human_trafficking_report"),
    path("dispute-abuse/", dispute_abuse, name="dispute_abuse"),
    path("cookie-policy/", cookie_policy, name="cookie_policy"),
    path("banner/", banner, name="banner"),
    
    # 🗺️ SEO - Sitemaps (index + sections)
    path('sitemap.xml', sitemap_index_view, name='sitemap-index'),
    path('sitemap-<str:section>.xml', sitemap_section_view, name='sitemap-section'),
]

