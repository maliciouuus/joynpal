"""
Template filters pour les médias Unicorn
"""
from django import template

register = template.Library()


@register.filter
def first_photo(media_queryset):
    """
    Retourne la première photo d'un queryset de médias
    Filtre automatiquement pour obtenir uniquement les photos (pas les vidéos)
    
    Usage dans un template:
        {{ profile.media_files.all|first_photo }}
    """
    if not media_queryset:
        return None
    
    # Filtrer pour obtenir uniquement les photos
    photos = media_queryset.filter(media_type='photo', is_active=True)
    
    # Retourner la première photo
    return photos.first() if photos.exists() else None


@register.filter
def get_photos(media_queryset):
    """
    Retourne toutes les photos d'un queryset de médias
    
    Usage dans un template:
        {% for photo in profile.media_files.all|get_photos %}
    """
    if not media_queryset:
        return []
    
    return media_queryset.filter(media_type='photo', is_active=True)


@register.filter
def get_videos(media_queryset):
    """
    Retourne toutes les vidéos d'un queryset de médias
    
    Usage dans un template:
        {% for video in profile.media_files.all|get_videos %}
    """
    if not media_queryset:
        return []
    
    return media_queryset.filter(media_type='video', is_active=True)


@register.filter
def profile_photo(media_queryset):
    """
    Retourne la photo de profil principale
    
    Usage dans un template:
        {{ profile.media_files.all|profile_photo }}
    """
    if not media_queryset:
        return None
    
    # Chercher d'abord une photo de profil marquée comme primaire
    primary_photo = media_queryset.filter(
        media_type='photo',
        photo_type='profile',
        is_primary=True,
        is_active=True
    ).first()
    
    if primary_photo:
        return primary_photo
    
    # Sinon, prendre n'importe quelle photo de profil
    profile_photo = media_queryset.filter(
        media_type='photo',
        photo_type='profile',
        is_active=True
    ).first()
    
    if profile_photo:
        return profile_photo
    
    # Sinon, prendre la première photo de galerie
    return media_queryset.filter(
        media_type='photo',
        is_active=True
    ).first()

