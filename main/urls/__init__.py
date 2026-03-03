"""
Package URLs - Point d'entrée pour toutes les routes
"""
from django.urls import path, include

app_name = 'main'

urlpatterns = [
    # Inclure les URLs par domaine
    path("", include('main.urls.core_urls')),
    path("", include('main.urls.escorts_urls')),
    path("", include('main.urls.unicorn_urls')),
    path("", include('main.urls.user_urls')),
    path("", include('main.urls.admin_urls')),
    
    # Inclure les URLs existantes (payment, etc.)
    path("", include('main.urls.payment_urls')),
]
