"""
URLs pour les pages utilisateur (dashboard, auth, profiles, favorites, reviews, fans, blacklist, support, settings, comments, chat)
"""
from django.urls import path
from django.views.generic import RedirectView
from ..views.dashboard.private_area import private_area
from ..views.dashboard.auth_views import (
    login_view,
    signup_view,
    logout_view,
    password_reset as password_reset_view,
    email_verify,
    email_verification_required,
    verification_sent_view,
    resend_confirmation_email,
    confirm_email_custom,
    custom_signup_view,
    signup_escort_view,
    signup_member_view,
    signup_agency_view,
)
from ..views.dashboard.member_views import (
    my_favorites,
    my_reviews,
    my_fans,
)
from ..views.dashboard.stats_views import my_stats
from ..views.dashboard.blacklist_views import client_blacklist
from ..views.dashboard.profile_views import agency_profile
from ..views.user.escort_management_views import (
    manage_profiles,
    create_profile,
    edit_profile,
    delete_profile,
)
from ..views.unicorn_favorites_views import list_favorites
from ..views.dashboard.support_views import support
from ..views.dashboard.settings_views import settings_view
from ..views.dashboard.comment_views import comments
from ..views.dashboard.chat_views import chat
from ..views import profile_upgrade_api

# app_name défini dans main/urls/__init__.py
urlpatterns = [
    # Dashboard principal
    path('private-area/', private_area, name='private_area'),
    
    # Authentification
    path('private-area/login/', login_view, name='login'),
    path('private-area/signup/', signup_view, name='signup'),
    path('private-area/logout/', logout_view, name='logout'),
    path('private-area/password-reset/', password_reset_view, name='password_reset'),
    path('private-area/email/verify/<str:key>/', email_verify, name='email_verify'),
    path('private-area/email/verification-required/', email_verification_required, name='email_verification_required'),
    path('private-area/email/verification-sent/', verification_sent_view, name='verification_sent'),
    path('private-area/email/resend-confirmation/', resend_confirmation_email, name='resend_confirmation_email'),
    path('private-area/email/confirm/<str:key>/', confirm_email_custom, name='confirm_email_custom'),
    path('private-area/signup/custom/', custom_signup_view, name='custom_signup'),
    path('private-area/signup/escort/', signup_escort_view, name='signup_escort'),
    path('private-area/signup/member/', signup_member_view, name='signup_member'),
    path('private-area/signup/agency/', signup_agency_view, name='signup_agency'),
    
    # Gestion des profils
    path('private-area/manage-profiles/', manage_profiles, name='manage_profiles'),
    path('private-area/create-profile/', create_profile, name='create_profile'),
    path('private-area/edit-profile/<int:profile_id>/', edit_profile, name='edit_profile'),
    path('private-area/delete-profile/<int:profile_id>/', delete_profile, name='delete_profile'),
    
    # Profil d'agence
    path('private-area/agency-profile/', agency_profile, name='agency_profile'),
    
    # Ancien wizard - Redirection vers le système parfait
    path('private-area/escort-wizard/', RedirectView.as_view(url='/private-area/manage-profiles/', permanent=False), name='escort_wizard'),
    path('private-area/escort-wizard/edit/<int:profile_id>/', RedirectView.as_view(url='/private-area/manage-profiles/', permanent=False), name='escort_wizard_edit'),
    
    # Favoris et avis
    path('private-area/member-favorites/', list_favorites, name='member_favorites'),  # Redirect to Unicorn favorites
    path('private-area/member-reviews/', my_reviews, name='member_reviews'),
    
    # Fans
    path('private-area/my-fans/', my_fans, name='my_fans'),
    
    # Stats
    path('private-area/my-stats/', my_stats, name='my_stats'),
    
    # Liste noire
    path('private-area/client-blacklist/', client_blacklist, name='client_blacklist'),
    
    # Support
    path('private-area/support/', support, name='support'),
    
    # Settings
    path('private-area/settings/', settings_view, name='settings'),
    
    # Comments
    path('private-area/comments/', comments, name='comments'),
    
    # Chat
    path('private-area/chat/', chat, name='chat'),
    
    # Profile Upgrade API
    path('api/profile/upgrade/', profile_upgrade_api.upgrade_profile, name='profile_upgrade'),
    path('api/profile/<int:profile_id>/subscription/', profile_upgrade_api.get_subscription_info, name='get_subscription_info'),
]

