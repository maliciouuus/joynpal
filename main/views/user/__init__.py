"""
Vues pour les pages utilisateur (profiles, dashboard, etc.)
"""
from .escort_management_views import manage_profiles, create_profile, edit_profile, delete_profile

__all__ = [
    'manage_profiles',
    'create_profile',
    'edit_profile',
    'delete_profile',
]

