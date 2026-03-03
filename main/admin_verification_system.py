"""
🚀 SYSTÈME DE VÉRIFICATION RAPIDE - ADMIN DJANGO
Système simple et automatisable pour vérifier les profils et photos
"""

# Ce fichier contient les améliorations à ajouter dans main/admin.py

# ================================================================================
# 🎯 AMÉLIORATIONS POUR UnicornEscortProfileAdmin
# ================================================================================

# 1. Ajouter dans list_display :
list_display_improved = [
    'escort_name', 
    'user', 
    'get_location_display', 
    'status_badges', 
    'creator_check',  # ✅ NOUVEAU : Vérifie si creator mais pas certifié
    'photo_verification_status',  # ✅ NOUVEAU : Statut des photos
    'media_stats', 
    'review_stats', 
    'is_complete', 
    'is_active', 
    'verified_id', 
    'creator_certified', 
    'quick_actions',  # ✅ NOUVEAU : Actions rapides
    'created_at'
]

# 2. Ajouter dans list_filter :
list_filter_improved = [
    'is_complete', 
    'is_active', 
    'verified_id', 
    'creator_certified',
    'needs_creator_certification',  # ✅ NOUVEAU : Filtre pour profils avec creator mais pas certifié
    'has_unverified_photos',  # ✅ NOUVEAU : Filtre pour photos non vérifiées
    'gender', 
    'created_at', 
    'location__country', 
    'subscription__plan__plan_type'
]

# 3. Ajouter dans actions :
actions_improved = [
    'mark_as_complete', 
    'mark_as_incomplete', 
    'activate_profiles', 
    'deactivate_profiles', 
    'verify_id', 
    'certify_creator',
    'auto_certify_creators',  # ✅ NOUVEAU : Auto-certifie les creators avec plateformes
    'auto_verify_profiles_with_photos',  # ✅ NOUVEAU : Auto-vérifie les profils avec photos OK
    'reject_inappropriate_photos',  # ✅ NOUVEAU : Rejette les photos hors contexte
    'export_to_csv'
]

# ================================================================================
# 🎯 MÉTHODES À AJOUTER DANS UnicornEscortProfileAdmin
# ================================================================================

def creator_check(self, obj):
    """
    🎬 Vérifie si le profil a des plateformes creator mais n'est pas certifié
    """
    has_creator_platforms = False
    if hasattr(obj, 'creator_platforms'):
        creator = obj.creator_platforms
        has_creator_platforms = bool(creator.onlyfans or creator.mym or creator.pornhub)
    
    if has_creator_platforms and not obj.creator_certified:
        return format_html(
            '<span style="background: #ff9800; color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">⚠️ NEEDS CREATOR CERTIFICATION</span>'
        )
    elif has_creator_platforms and obj.creator_certified:
        return format_html(
            '<span style="background: #ff69b4; color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">✅ CREATOR CERTIFIED</span>'
        )
    return format_html('<span style="color: #9ca3af;">—</span>')
creator_check.short_description = '🎬 Creator Status'

def photo_verification_status(self, obj):
    """
    📸 Affiche le statut de vérification des photos
    """
    if not hasattr(obj, 'media_files'):
        return format_html('<span style="color: #9ca3af;">No photos</span>')
    
    photos = obj.media_files.filter(media_type='photo', is_active=True)
    total_photos = photos.count()
    verified_photos = photos.filter(is_verified=True).count()
    unverified_photos = total_photos - verified_photos
    
    if total_photos == 0:
        return format_html('<span style="color: #9ca3af;">📸 0 photos</span>')
    
    if unverified_photos > 0:
        return format_html(
            '<span style="background: #ff9800; color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">⚠️ {} unverified</span>',
            unverified_photos
        )
    else:
        return format_html(
            '<span style="background: #10b981; color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">✅ All verified</span>'
        )
photo_verification_status.short_description = '📸 Photo Status'

def quick_actions(self, obj):
    """
    ⚡ Actions rapides en 1 clic
    """
    actions = []
    
    # Action: Certifier creator si plateformes présentes
    if hasattr(obj, 'creator_platforms'):
        creator = obj.creator_platforms
        if (creator.onlyfans or creator.mym or creator.pornhub) and not obj.creator_certified:
            actions.append(
                format_html(
                    '<a href="javascript:void(0)" onclick="'
                    "if(confirm('Certify as Creator?')) {{ "
                    "fetch('/admin/main/unicornescortprofile/{}/certify_creator/', {{method: 'POST', headers: {{'X-CSRFToken': '{{ csrf_token }}'}}}}).then(() => location.reload()); "
                    '}}" '
                    'style="background: #ff69b4; color: white; padding: 4px 8px; border-radius: 4px; text-decoration: none; font-size: 11px; font-weight: bold; margin-right: 5px;">🎬 Certify</a>',
                    obj.id
                )
            )
    
    # Action: Vérifier ID si photos de vérification présentes
    if not obj.verified_id:
        verification_photos = obj.media_files.filter(
            media_type='photo', 
            photo_type='verification', 
            is_active=True
        ).count()
        if verification_photos > 0:
            actions.append(
                format_html(
                    '<a href="javascript:void(0)" onclick="'
                    "if(confirm('Verify ID?')) {{ "
                    "fetch('/admin/main/unicornescortprofile/{}/verify_id/', {{method: 'POST', headers: {{'X-CSRFToken': '{{ csrf_token }}'}}}}).then(() => location.reload()); "
                    '}}" '
                    'style="background: #007bff; color: white; padding: 4px 8px; border-radius: 4px; text-decoration: none; font-size: 11px; font-weight: bold; margin-right: 5px;">✅ Verify ID</a>',
                    obj.id
                )
            )
    
    if not actions:
        return format_html('<span style="color: #9ca3af;">—</span>')
    
    return format_html(''.join(actions))
quick_actions.short_description = '⚡ Quick Actions'

# ================================================================================
# 🎯 ACTIONS EN MASSE INTELLIGENTES
# ================================================================================

def auto_certify_creators(self, request, queryset):
    """
    🎬 Auto-certifie les creators qui ont des plateformes mais ne sont pas certifiés
    """
    count = 0
    for profile in queryset:
        if hasattr(profile, 'creator_platforms'):
            creator = profile.creator_platforms
            has_platforms = bool(creator.onlyfans or creator.mym or creator.pornhub)
            if has_platforms and not profile.creator_certified:
                profile.creator_certified = True
                profile.save()
                count += 1
    
    self.message_user(request, f'✅ {count} profile(s) auto-certified as creator.')
auto_certify_creators.short_description = '🎬 Auto-Certify Creators'

def auto_verify_profiles_with_photos(self, request, queryset):
    """
    ✅ Auto-vérifie les profils qui ont des photos de vérification valides
    """
    count = 0
    for profile in queryset:
        if not profile.verified_id:
            # Vérifier si le profil a au moins une photo de vérification
            verification_photos = profile.media_files.filter(
                media_type='photo',
                photo_type='verification',
                is_active=True
            ).count()
            
            if verification_photos > 0:
                profile.verified_id = True
                profile.save()
                # Marquer les photos de vérification comme vérifiées
                profile.media_files.filter(
                    media_type='photo',
                    photo_type='verification',
                    is_active=True
                ).update(is_verified=True)
                count += 1
    
    self.message_user(request, f'✅ {count} profile(s) auto-verified.')
auto_verify_profiles_with_photos.short_description = '✅ Auto-Verify Profiles with Photos'

def reject_inappropriate_photos(self, request, queryset):
    """
    🚫 Rejette les photos hors contexte (à améliorer avec IA plus tard)
    """
    count = 0
    for profile in queryset:
        # Pour l'instant, on désactive les photos qui ne sont pas vérifiées
        # Plus tard, on pourra utiliser une API IA pour détecter le contenu
        unverified_photos = profile.media_files.filter(
            media_type='photo',
            is_verified=False,
            is_active=True
        )
        
        for photo in unverified_photos:
            photo.is_active = False
            photo.save()
            count += 1
    
    self.message_user(request, f'🚫 {count} photo(s) rejected.')
reject_inappropriate_photos.short_description = '🚫 Reject Inappropriate Photos'

# ================================================================================
# 🎯 FILTRES PERSONNALISÉS
# ================================================================================

class NeedsCreatorCertificationFilter(admin.SimpleListFilter):
    """
    Filtre pour voir les profils qui ont des plateformes creator mais ne sont pas certifiés
    """
    title = '🎬 Needs Creator Certification'
    parameter_name = 'needs_creator_certification'
    
    def lookups(self, request, model_admin):
        return (
            ('yes', 'Yes - Has platforms but not certified'),
            ('no', 'No - Already certified or no platforms'),
        )
    
    def queryset(self, request, queryset):
        if self.value() == 'yes':
            # Profils avec creator_platforms mais pas certifié
            return queryset.filter(
                creator_platforms__isnull=False
            ).exclude(
                creator_certified=True
            ).filter(
                Q(creator_platforms__onlyfans__isnull=False) |
                Q(creator_platforms__mym__isnull=False) |
                Q(creator_platforms__pornhub__isnull=False)
            )
        elif self.value() == 'no':
            return queryset.exclude(
                creator_platforms__isnull=False
            ).exclude(
                Q(creator_platforms__onlyfans__isnull=False) |
                Q(creator_platforms__mym__isnull=False) |
                Q(creator_platforms__pornhub__isnull=False)
            ) | queryset.filter(creator_certified=True)

class HasUnverifiedPhotosFilter(admin.SimpleListFilter):
    """
    Filtre pour voir les profils avec des photos non vérifiées
    """
    title = '📸 Has Unverified Photos'
    parameter_name = 'has_unverified_photos'
    
    def lookups(self, request, model_admin):
        return (
            ('yes', 'Yes - Has unverified photos'),
            ('no', 'No - All photos verified'),
        )
    
    def queryset(self, request, queryset):
        if self.value() == 'yes':
            from django.db.models import Exists, OuterRef
            from main.models import UnicornMedia
            
            return queryset.annotate(
                has_unverified=Exists(
                    UnicornMedia.objects.filter(
                        profile=OuterRef('pk'),
                        media_type='photo',
                        is_active=True,
                        is_verified=False
                    )
                )
            ).filter(has_unverified=True)
        elif self.value() == 'no':
            from django.db.models import Exists, OuterRef
            from main.models import UnicornMedia
            
            return queryset.annotate(
                has_unverified=Exists(
                    UnicornMedia.objects.filter(
                        profile=OuterRef('pk'),
                        media_type='photo',
                        is_active=True,
                        is_verified=False
                    )
                )
            ).filter(has_unverified=False)

# ================================================================================
# 🎯 AMÉLIORATIONS POUR UnicornMediaAdmin
# ================================================================================

# Ajouter dans list_display :
media_list_display_improved = [
    'thumbnail_preview', 
    'profile_link', 
    'media_type', 
    'sub_type', 
    'content_check',  # ✅ NOUVEAU : Vérification du contenu
    'file_size_display', 
    'dimensions', 
    'status_display', 
    'quick_media_actions',  # ✅ NOUVEAU : Actions rapides
    'created_at'
]

def content_check(self, obj):
    """
    🔍 Vérifie si la photo est appropriée (à améliorer avec IA)
    """
    if obj.media_type != 'photo':
        return format_html('<span style="color: #9ca3af;">—</span>')
    
    if obj.is_verified:
        return format_html(
            '<span style="background: #10b981; color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">✅ Verified</span>'
        )
    else:
        return format_html(
            '<span style="background: #ff9800; color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">⏳ Pending</span>'
        )
content_check.short_description = '🔍 Content Check'

def quick_media_actions(self, obj):
    """
    ⚡ Actions rapides pour les médias
    """
    if obj.media_type != 'photo':
        return format_html('<span style="color: #9ca3af;">—</span>')
    
    actions = []
    
    if not obj.is_verified:
        actions.append(
            format_html(
                '<a href="javascript:void(0)" onclick="'
                "if(confirm('Verify this photo?')) {{ "
                "fetch('/admin/main/unicornmedia/{}/verify/', {{method: 'POST', headers: {{'X-CSRFToken': '{{ csrf_token }}'}}}}).then(() => location.reload()); "
                '}}" '
                'style="background: #10b981; color: white; padding: 4px 8px; border-radius: 4px; text-decoration: none; font-size: 11px; font-weight: bold; margin-right: 5px;">✅ Verify</a>',
                obj.id
            )
        )
    
    if obj.is_active:
        actions.append(
            format_html(
                '<a href="javascript:void(0)" onclick="'
                "if(confirm('Reject this photo (inappropriate content)?')) {{ "
                "fetch('/admin/main/unicornmedia/{}/reject/', {{method: 'POST', headers: {{'X-CSRFToken': '{{ csrf_token }}'}}}}).then(() => location.reload()); "
                '}}" '
                'style="background: #ef4444; color: white; padding: 4px 8px; border-radius: 4px; text-decoration: none; font-size: 11px; font-weight: bold;">🚫 Reject</a>',
                obj.id
            )
        )
    
    if not actions:
        return format_html('<span style="color: #9ca3af;">—</span>')
    
    return format_html(''.join(actions))
quick_media_actions.short_description = '⚡ Actions'

# ================================================================================
# 🚀 AUTOMATISATION FUTURE (IA)
# ================================================================================

"""
Pour automatiser complètement plus tard, tu peux ajouter :

1. **Google Vision API** pour détecter le contenu des photos :
   - Détecter si c'est une personne
   - Détecter si c'est du contenu explicite
   - Détecter si c'est approprié pour un escort directory

2. **Web Scraping** pour vérifier les plateformes creator :
   - Vérifier si les URLs OnlyFans/MYM/Pornhub sont valides
   - Vérifier si le profil existe vraiment
   - Auto-certifier si les URLs sont valides

3. **Machine Learning** pour apprendre des patterns :
   - Apprendre quelles photos sont acceptées/rejetées
   - Auto-vérifier les nouvelles photos selon les patterns
   - Réduire le temps de modération de 90%

Exemple de code pour Google Vision API :
```python
from google.cloud import vision

def check_photo_with_ai(photo_url):
    client = vision.ImageAnnotatorClient()
    image = vision.Image()
    image.source.image_uri = photo_url
    
    # Détecter les visages
    faces = client.face_detection(image=image).face_annotations
    
    # Détecter le contenu explicite
    safe_search = client.safe_search_detection(image=image).safe_search_annotation
    
    # Détecter les labels
    labels = client.label_detection(image=image).label_annotations
    
    # Retourner True si approprié
    return (
        len(faces) > 0 and  # Au moins un visage
        safe_search.adult == vision.Likelihood.VERY_UNLIKELY and  # Pas explicite
        safe_search.violence == vision.Likelihood.VERY_UNLIKELY  # Pas violent
    )
```
"""

