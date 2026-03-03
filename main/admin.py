from django.contrib import admin, messages
from django.utils.html import format_html
from django.urls import path, reverse
from django.utils.safestring import mark_safe
from django.db.models import Q, Count, Exists, OuterRef
from django.utils import timezone
from django.contrib.auth import login as auth_login
from django.shortcuts import get_object_or_404, redirect

from .models import (
    UserProfile, MemberProfile, AgencyProfile,  # ⚠️ EscortProfile n'existe plus
    BlacklistedClient,
    Country, City, District, SubscriptionPlan, AffiliateTracking,
    AffiliateConversion, UnicornEscortProfile, UnicornContactInfo,
    UnicornServices, UnicornPricing, UnicornAvailability, UnicornLocation,
    UnicornMedia, UnicornSubscription, UnicornReview, UnicornFavorite,
    UnicornLanguages, UnicornCreator
    # ProfileChangeRequest, ModerationLog  # ⚠️ REMOVED 9 Nov 2025
)

class UnicornLocationInline(admin.StackedInline):
    model = UnicornLocation
    can_delete = False
    verbose_name = "📍 Location Details"
    verbose_name_plural = "📍 Location Details"
    fields = ['country', 'city', 'district_1', 'district_2']
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Permet de vider les districts en ajoutant une option vide"""
        if db_field.name in ['district_1', 'district_2']:
            kwargs['required'] = False
            # Ajouter une option vide pour permettre la désélection
            kwargs['empty_label'] = '-----'
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

class UnicornContactInfoInline(admin.StackedInline):
    model = UnicornContactInfo
    can_delete = False
    verbose_name = "🦄 Contact Info"
    verbose_name_plural = "🦄 Contact Info"


class UnicornServicesInline(admin.StackedInline):
    model = UnicornServices
    can_delete = False
    verbose_name = "🦄 Services"
    verbose_name_plural = "🦄 Services"

class UnicornPricingInline(admin.StackedInline):
    model = UnicornPricing
    can_delete = False
    verbose_name = "🦄 Pricing"
    verbose_name_plural = "🦄 Pricing"

class UnicornAvailabilityInline(admin.StackedInline):
    model = UnicornAvailability
    can_delete = False
    verbose_name = "🦄 Availability"
    verbose_name_plural = "🦄 Availability"

class UnicornLanguagesInline(admin.StackedInline):
    model = UnicornLanguages
    can_delete = False
    verbose_name = "🗣️ Languages"
    verbose_name_plural = "🗣️ Languages"
    fields = ['language_1', 'language_1_level', 'language_2', 'language_2_level']
    
    def get_queryset(self, request):
        """Optimisation pour éviter cursor issues avec Supabase"""
        qs = super().get_queryset(request)
        return qs.select_related('profile')

class UnicornCreatorInline(admin.StackedInline):
    model = UnicornCreator
    can_delete = False
    verbose_name = "🎬 Creator Platforms"
    verbose_name_plural = "🎬 Creator Platforms"
    fields = ['onlyfans', 'mym', 'pornhub']
    
    def get_queryset(self, request):
        """Optimisation pour éviter cursor issues avec Supabase"""
        qs = super().get_queryset(request)
        return qs.select_related('profile')

# Inline pour voir les subscriptions dans l'admin du profil
class UnicornSubscriptionInline(admin.StackedInline):
    model = UnicornSubscription
    can_delete = False
    verbose_name = "💎 Subscription"
    verbose_name_plural = "💎 Subscription"
    fields = [
        'plan', 
        'billing_cycle', 
        'is_active', 
        'activated_at', 
        'expires_at', 
        'price_paid', 
        'auto_renew'
    ]
    readonly_fields = []  # Admin peut tout modifier
    
    def get_extra(self, request, obj=None, **kwargs):
        """Si pas de subscription, en créer une automatiquement"""
        if obj and not hasattr(obj, 'subscription'):
            return 1
        return 0

class UnicornMediaInline(admin.TabularInline):
    model = UnicornMedia
    extra = 0
    readonly_fields = ['media_preview', 'file_info', 'media_actions', 'created_at']
    fields = ['media_type', 'photo_type', 'video_type', 'media_preview', 'file_info', 'media_actions', 'is_primary', 'is_verified', 'is_active', 'display_order', 'created_at']
    verbose_name = "📸 Media File"
    verbose_name_plural = "📸 Media Files"
    
    def media_preview(self, obj):
        """Affiche une prévisualisation de l'image/vidéo"""
        if obj and obj.supabase_url:
            if obj.media_type == 'photo':
                # Photo plus grande avec badge selon le type
                badge_color = "#10b981" if obj.photo_type == 'verification' else "#3b82f6" if obj.photo_type == 'profile' else "#8b5cf6"
                badge_text = "🛡️ VERIFICATION" if obj.photo_type == 'verification' else "👤 PROFILE" if obj.photo_type == 'profile' else "🖼️ GALLERY"
                
                return format_html(
                    '<div style="position: relative; display: inline-block;">'
                    '<img src="{}" style="max-width: 150px; max-height: 150px; border-radius: 12px; border: 2px solid {}; object-fit: cover;" />'
                    '<div style="position: absolute; top: 8px; right: 8px; background: {}; color: white; padding: 4px 8px; border-radius: 6px; font-size: 10px; font-weight: bold;">{}</div>'
                    '</div>',
                    obj.supabase_url, badge_color, badge_color, badge_text
                )
            elif obj.media_type == 'video':
                # Vidéo avec player intégré
                return format_html(
                    '<div style="position: relative; width: 200px; height: 120px; background: linear-gradient(135deg, #1f2937, #374151); border-radius: 12px; border: 2px solid #3b82f6; display: flex; flex-direction: column; align-items: center; justify-content: center;">'
                    '<div style="color: white; font-size: 32px; margin-bottom: 8px;">🎥</div>'
                    '<div style="color: #60a5fa; font-size: 12px; font-weight: bold;">VIDEO PROFILE</div>'
                    '<div style="color: #9ca3af; font-size: 10px;">Click to play</div>'
                    '</div>'
                )
        return format_html('<div style="width: 150px; height: 100px; background: #f3f4f6; border: 2px dashed #d1d5db; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: #6b7280;">No preview</div>')
    media_preview.short_description = "Preview"
    
    def file_info(self, obj):
        """Affiche les informations détaillées du fichier"""
        if obj:
            info_parts = []
            
            # Nom du fichier
            if obj.file_name:
                info_parts.append(f"📁 <strong>{obj.file_name}</strong>")
            
            # Type et sous-type
            type_info = f"🎯 {obj.get_media_type_display()}"
            if obj.photo_type:
                type_info += f" • {obj.get_photo_type_display()}"
            elif obj.video_type:
                type_info += f" • {obj.get_video_type_display()}"
            info_parts.append(type_info)
            
            # Taille et dimensions
            if obj.file_size:
                info_parts.append(f"💾 {obj.get_formatted_size()}")
            if obj.width and obj.height:
                info_parts.append(f"📐 {obj.width}×{obj.height}px")
            if obj.duration:
                info_parts.append(f"⏱️ {obj.get_formatted_duration()}")
            
            # URL Supabase
            if obj.supabase_url:
                info_parts.append(f"🔗 <a href='{obj.supabase_url}' target='_blank' style='color: #3b82f6; text-decoration: none;'>View Full Size</a>")
            
            return format_html("<br>".join(info_parts))
        return "No info"
    file_info.short_description = "File Details"
    
    def media_actions(self, obj):
        """Affiche les actions possibles sur le média"""
        if obj and obj.supabase_url:
            actions = []
            
            # Lien vers l'image complète
            if obj.media_type == 'photo':
                actions.append(f"<a href='{obj.supabase_url}' target='_blank' style='color: #10b981; text-decoration: none; font-weight: bold;'>🖼️ View Full</a>")
            elif obj.media_type == 'video':
                actions.append(f"<a href='{obj.supabase_url}' target='_blank' style='color: #3b82f6; text-decoration: none; font-weight: bold;'>🎥 Play Video</a>")
            
            # Téléchargement
            actions.append(f"<a href='{obj.supabase_url}' download style='color: #8b5cf6; text-decoration: none; font-weight: bold;'>⬇️ Download</a>")
            
            return format_html("<br>".join(actions))
        return "No actions"
    media_actions.short_description = "Actions"

class UnicornGalleryPhotosInline(admin.TabularInline):
    model = UnicornMedia
    extra = 0
    readonly_fields = ['gallery_preview', 'gallery_info', 'gallery_actions']
    fields = ['gallery_preview', 'gallery_info', 'gallery_actions', 'is_primary', 'display_order']
    verbose_name = "🖼️ Gallery Photo"
    verbose_name_plural = "🖼️ Gallery Photos"
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(media_type='photo', photo_type='gallery')
    
    def gallery_preview(self, obj):
        """Prévisualisation des photos de galerie"""
        if obj and obj.supabase_url:
            return format_html(
                '<img src="{}" style="width: 120px; height: 120px; border-radius: 8px; border: 2px solid #8b5cf6; object-fit: cover;" />',
                obj.supabase_url
            )
        return "No image"
    gallery_preview.short_description = "Preview"
    
    def gallery_info(self, obj):
        """Infos de la photo de galerie"""
        if obj:
            return format_html(
                "📁 <strong>{}</strong><br>📐 {}×{}px<br>💾 {}<br>📅 {}",
                obj.file_name, obj.width, obj.height, obj.get_formatted_size(), obj.created_at.strftime('%d/%m/%Y')
            )
        return "No info"
    gallery_info.short_description = "Info"
    
    def gallery_actions(self, obj):
        """Actions pour la galerie"""
        if obj and obj.supabase_url:
            return format_html(
                '<a href="{}" target="_blank" style="color: #8b5cf6; text-decoration: none; font-weight: bold;">🖼️ View</a><br>'
                '<a href="{}" download style="color: #10b981; text-decoration: none; font-weight: bold;">⬇️ Download</a>',
                obj.supabase_url, obj.supabase_url
            )
        return "No actions"
    gallery_actions.short_description = "Actions"

class UnicornVerificationPhotosInline(admin.TabularInline):
    model = UnicornMedia
    extra = 0
    readonly_fields = ['verification_preview', 'verification_info', 'verification_actions']
    fields = ['verification_preview', 'verification_info', 'verification_actions', 'is_verified']
    verbose_name = "🛡️ Verification Photo"
    verbose_name_plural = "🛡️ Verification Photos"
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(media_type='photo', photo_type='verification')
    
    def verification_preview(self, obj):
        """Prévisualisation des photos de vérification"""
        if obj and obj.supabase_url:
            return format_html(
                '<div style="position: relative;">'
                '<img src="{}" style="width: 150px; height: 150px; border-radius: 12px; border: 3px solid #10b981; object-fit: cover;" />'
                '<div style="position: absolute; top: 8px; right: 8px; background: #10b981; color: white; padding: 4px 8px; border-radius: 6px; font-size: 10px; font-weight: bold;">🛡️ VERIFICATION</div>'
                '</div>',
                obj.supabase_url
            )
        return "No verification photo"
    verification_preview.short_description = "Preview"
    
    def verification_info(self, obj):
        """Infos de la photo de vérification"""
        if obj:
            status = "✅ Verified" if obj.is_verified else "⏳ Pending"
            return format_html(
                "📁 <strong>{}</strong><br>📐 {}×{}px<br>💾 {}<br>📅 {}<br>{}",
                obj.file_name, obj.width, obj.height, obj.get_formatted_size(), obj.created_at.strftime('%d/%m/%Y'), status
            )
        return "No info"
    verification_info.short_description = "Info"
    
    def verification_actions(self, obj):
        """Actions pour la vérification"""
        if obj and obj.supabase_url:
            return format_html(
                '<a href="{}" target="_blank" style="color: #10b981; text-decoration: none; font-weight: bold;">🖼️ View Full</a><br>'
                '<a href="{}" download style="color: #3b82f6; text-decoration: none; font-weight: bold;">⬇️ Download</a>',
                obj.supabase_url, obj.supabase_url
            )
        return "No actions"
    verification_actions.short_description = "Actions"

class UnicornVideosInline(admin.TabularInline):
    model = UnicornMedia
    extra = 0
    readonly_fields = ['video_preview', 'video_info', 'video_actions']
    fields = ['video_preview', 'video_info', 'video_actions', 'is_active']
    verbose_name = "🎥 Video"
    verbose_name_plural = "🎥 Videos"
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(media_type='video')
    
    def video_preview(self, obj):
        """Prévisualisation des vidéos"""
        if obj and obj.supabase_url:
            return format_html(
                '<div style="position: relative; width: 180px; height: 120px; background: linear-gradient(135deg, #1f2937, #374151); border-radius: 12px; border: 3px solid #3b82f6; display: flex; flex-direction: column; align-items: center; justify-content: center; cursor: pointer;" onclick="window.open(\'{}\', \'_blank\')">'
                '<div style="color: white; font-size: 28px; margin-bottom: 6px;">🎥</div>'
                '<div style="color: #60a5fa; font-size: 11px; font-weight: bold;">VIDEO PROFILE</div>'
                '<div style="color: #9ca3af; font-size: 9px;">Click to play</div>'
                '</div>',
                obj.supabase_url
            )
        return "No video"
    video_preview.short_description = "Preview"
    
    def video_info(self, obj):
        """Infos de la vidéo"""
        if obj:
            return format_html(
                "📁 <strong>{}</strong><br>⏱️ {}<br>💾 {}<br>📅 {}<br>🎯 {}",
                obj.file_name, obj.get_formatted_duration(), obj.get_formatted_size(), obj.created_at.strftime('%d/%m/%Y'), obj.get_video_type_display()
            )
        return "No info"
    video_info.short_description = "Info"
    
    def video_actions(self, obj):
        """Actions pour la vidéo"""
        if obj and obj.supabase_url:
            return format_html(
                '<a href="{}" target="_blank" style="color: #3b82f6; text-decoration: none; font-weight: bold;">🎥 Play Video</a><br>'
                '<a href="{}" download style="color: #10b981; text-decoration: none; font-weight: bold;">⬇️ Download</a>',
                obj.supabase_url, obj.supabase_url
            )
        return "No actions"
    video_actions.short_description = "Actions"

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "account_type", "is_verified", "is_active", "created_at"]
    list_filter = ["account_type", "is_verified", "is_active", "created_at"]
    search_fields = ["user__username", "user__email", "phone"]
    readonly_fields = ["created_at", "updated_at"]

# ================================================================================
# 🎯 FILTRES PERSONNALISÉS POUR VÉRIFICATION RAPIDE
# ================================================================================

class NeedsCreatorCertificationFilter(admin.SimpleListFilter):
    """Filtre pour voir les profils qui ont des plateformes creator mais ne sont pas certifiés"""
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
    """Filtre pour voir les profils avec des photos non vérifiées"""
    title = '📸 Has Unverified Photos'
    parameter_name = 'has_unverified_photos'
    
    def lookups(self, request, model_admin):
        return (
            ('yes', 'Yes - Has unverified photos'),
            ('no', 'No - All photos verified'),
        )
    
    def queryset(self, request, queryset):
        if self.value() == 'yes':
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


@admin.register(UnicornEscortProfile)
class UnicornEscortProfileAdmin(admin.ModelAdmin):
    inlines = [
        UnicornSubscriptionInline,
        UnicornGalleryPhotosInline,
        UnicornVerificationPhotosInline,
        UnicornVideosInline,
        UnicornLocationInline,
        UnicornContactInfoInline,
        UnicornServicesInline,
        UnicornPricingInline,
        UnicornAvailabilityInline,
        UnicornLanguagesInline,
        UnicornCreatorInline
    ]
    # 🎨 AFFICHAGE SIMPLE - WordPress Style
    list_display = ['escort_name', 'get_location_display', 'moderation_status_badge', 'media_count_display', 'time_since_modification', 'created_at']
    list_filter = ['moderation_status', 'is_first_approval', 'is_complete', 'gender', 'created_at', 'location__country']
    search_fields = ['escort_name', 'user__username', 'user__email', 'location__city__name_en']
    
    # 🔒 Champs en lecture seule
    readonly_fields = [
        'created_at', 'updated_at', 'moderation_status', 'last_approved_by',
        'last_approved_at', 'moderation_history_display', 'impersonate_user_button'
    ]
    
    # 🎯 Actions bulk (approve/reject en masse)
    actions = ['bulk_approve', 'mark_as_complete', 'export_to_csv']
    
    # ❌ Pas d'édition inline (trop complexe)
    list_editable = []
    
    # 🎨 Template personnalisé avec boutons moderation
    change_form_template = 'admin/moderation_change_form.html'
    
    # 📋 FIELDSETS - Organisation de la page de modification
    fieldsets = (
        ('🛡️ MODERATION STATUS & BADGES', {
            'fields': (
                'moderation_status', 
                'last_approved_by', 
                'last_approved_at', 
                ('is_complete', 'is_active'),  # Sur la même ligne
                ('verified_id', 'creator_certified'),  # Sur la même ligne
                'moderation_history_display'
            ),
            'description': '<div style="background: #fff3cd; padding: 15px; border-radius: 5px; margin-bottom: 20px;"><strong>⚡ Coche les badges ci-dessous puis Save, ou utilise les boutons en bas de page pour Approve/Reject<br>💎 La subscription est modifiable dans la section "Subscription" ci-dessous</strong></div>',
        }),
        ('👤 BASIC INFO', {
            'fields': ('user', 'escort_name', 'gender', 'age', 'ethnicity', 'nationality'),
        }),
        ('📝 DESCRIPTION', {
            'fields': ('about_me',),
        }),
        ('🚨 BAN & SUSPENSION', {
            'fields': ('is_banned', 'ban_reason', 'banned_at', 'suspension_reason', 'suspended_at'),
            'classes': ('collapse',),
        }),
        ('📅 TIMESTAMPS', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    
    def get_queryset(self, request):
        """🚀 Optimisation queries - Évite N+1 problems"""
        qs = super().get_queryset(request)
        
        # Pour la vue de liste (changelist)
        if request.resolver_match.url_name == 'main_unicornescortprofile_changelist':
            return qs.select_related(
                'user',
                'location__country',
                'location__city',
                'subscription__plan',
                'last_approved_by'  # ✅ NOUVEAU pour modération
            ).prefetch_related(
                'media_files',
                'reviews'
            ).annotate(
                media_count=Count('media_files', distinct=True),
                review_count=Count('reviews', distinct=True)
            )
        
        # Pour la vue de détail (change), simplifier pour éviter cursor issues avec Supabase
        return qs.select_related(
            'user',
            'location__country',
            'location__city'
        )
    
    # Champs d'administration
    fieldsets = (
        ('👤 Profile Information', {
            'fields': (
                ('user', 'impersonate_user_button'),
                'escort_name',
                'gender',
                'age',
                'ethnicity',
                'nationality'
            )
        }),
        ('📊 Admin Status', {
            'fields': ('is_complete', 'is_active', 'verified_id', 'creator_certified'),
            'description': 'Administrative controls for profile status and certifications'
        }),
        ('📅 Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                '<int:profile_id>/impersonate/',
                self.admin_site.admin_view(self.impersonate_user_view),
                name='main_unicornescortprofile_impersonate',
            ),
        ]
        return custom_urls + urls

    def impersonate_user_view(self, request, profile_id, *args, **kwargs):
        changelist_url = reverse('admin:main_unicornescortprofile_changelist')

        if not request.user.is_active or not request.user.is_superuser:
            self.message_user(request, "Tu n'as pas l'autorisation pour switcher de compte.", level=messages.ERROR)
            return redirect(changelist_url)

        profile = get_object_or_404(UnicornEscortProfile, pk=profile_id)
        target_user = getattr(profile, 'user', None)

        if not target_user:
            self.message_user(request, "Aucun utilisateur lié à ce profil.", level=messages.ERROR)
            return redirect(request.META.get('HTTP_REFERER', changelist_url))

        # Sauvegarder l'admin original pour audit ou retour manuel
        request.session['impersonator_id'] = request.user.pk
        request.session['impersonator_username'] = request.user.get_username()
        request.session['impersonated_user_id'] = target_user.pk

        target_user.backend = 'django.contrib.auth.backends.ModelBackend'
        auth_login(request, target_user, backend=target_user.backend)

        self.message_user(request, f"Tu es maintenant connecté(e) en tant que {target_user.username}.", level=messages.SUCCESS)
        return redirect(reverse('main:private_area'))

    def impersonate_user_button(self, obj):
        if not obj or not obj.pk or not obj.user_id:
            return format_html('<span style="color: #9ca3af;">Aucun utilisateur lié</span>')

        url = reverse('admin:main_unicornescortprofile_impersonate', args=[obj.pk])
        return format_html(
            '<a class="button" href="{}" style="margin-left: 8px; background: #9333ea; color: white; padding: 6px 12px; border-radius: 6px; font-weight: bold;">🚀 Switch</a>',
            url
        )
    impersonate_user_button.short_description = 'Switcher'

    def media_stats(self, obj):
        """Affiche les stats médias (utilise annotate, pas de query)"""
        media = getattr(obj, 'media_count', 0)
        if media > 0:
            return format_html('<span style="color: #8b5cf6; font-weight: bold;">📸 {}</span>', media)
        return format_html('<span style="color: #9ca3af;">📸 0</span>')
    media_stats.short_description = 'Media'
    media_stats.admin_order_field = 'media_count'
    
    def review_stats(self, obj):
        """Affiche les stats reviews (utilise annotate, pas de query)"""
        reviews = getattr(obj, 'review_count', 0)
        if reviews > 0:
            return format_html('<span style="color: #fbbf24; font-weight: bold;">⭐ {}</span>', reviews)
        return format_html('<span style="color: #9ca3af;">⭐ 0</span>')
    review_stats.short_description = 'Reviews'
    review_stats.admin_order_field = 'review_count'
    
    # ========================================
    # 🛡️ MÉTHODES DE MODÉRATION
    # ========================================
    
    def moderation_status_badge(self, obj):
        """Badge du statut de modération avec couleurs"""
        status_config = {
            'ACTIVE': ('✅', '#10b981', 'ACTIVE'),
            'PENDING_MODERATION': ('⏳', '#f59e0b', 'PENDING'),
            'REJECTED': ('❌', '#ef4444', 'REJECTED'),
            'SUSPENDED': ('🚫', '#6b7280', 'SUSPENDED'),
        }
        icon, color, label = status_config.get(obj.moderation_status, ('❓', '#6b7280', obj.moderation_status))
        
        return format_html(
            '<span style="background: {}; color: white; padding: 6px 12px; border-radius: 6px; font-size: 12px; font-weight: bold; display: inline-block;">{} {}</span>',
            color, icon, label
        )
    moderation_status_badge.short_description = '🛡️ Moderation'
    moderation_status_badge.admin_order_field = 'moderation_status'
    
    def time_since_modification(self, obj):
        """Temps depuis la dernière modification par l'escort"""
        if not obj.last_modified_by_escort_at:
            return format_html('<span style="color: #9ca3af;">—</span>')
        
        from django.utils import timezone
        delta = timezone.now() - obj.last_modified_by_escort_at
        hours = float(delta.total_seconds() / 3600)  # Force float
        
        if hours < 1:
            minutes = int(delta.total_seconds() / 60)
            return format_html('<span style="color: #10b981; font-weight: bold;">🕐 {}m</span>', minutes)
        elif hours < 24:
            hours_str = f'{hours:.1f}'  # Format en string d'abord
            return format_html('<span style="color: #f59e0b; font-weight: bold;">🕐 {}h</span>', hours_str)
        else:
            days = int(hours / 24)
            color = '#ef4444' if days > 3 else '#f59e0b'
            return format_html('<span style="color: {}; font-weight: bold;">🕐 {}d</span>', color, days)
    time_since_modification.short_description = '⏱️ Modified'
    time_since_modification.admin_order_field = 'last_modified_by_escort_at'
    
    def media_count_display(self, obj):
        """Affiche le nombre de médias"""
        media_count = getattr(obj, 'media_count', 0)
        if media_count >= 3:
            return format_html('<span style="color: #10b981; font-weight: bold;">📸 {}</span>', media_count)
        elif media_count > 0:
            return format_html('<span style="color: #f59e0b; font-weight: bold;">📸 {}</span>', media_count)
        return format_html('<span style="color: #ef4444; font-weight: bold;">📸 0</span>')
    media_count_display.short_description = 'Photos'
    media_count_display.admin_order_field = 'media_count'
    
    def moderation_history_display(self, obj):
        """Affiche l'historique de modération formaté"""
        if not obj.moderation_history or not isinstance(obj.moderation_history, list):
            return format_html('<p style="color: #9ca3af;">No history yet</p>')
        
        html = '<div style="background: #f8f9fa; padding: 15px; border-radius: 5px;">'
        html += '<h4 style="margin-top: 0;">📋 Moderation History</h4>'
        
        for entry in reversed(obj.moderation_history[-5:]):  # 5 dernières entrées
            action = entry.get('action', 'UNKNOWN')
            by = entry.get('by', 'System')
            at = entry.get('at', '')
            notes = entry.get('notes', '')
            reason = entry.get('reason', '')
            
            color = '#10b981' if action == 'APPROVED' else '#ef4444'
            
            html += f'<div style="padding: 10px; margin: 5px 0; background: white; border-left: 4px solid {color};">'
            html += f'<strong style="color: {color};">{action}</strong> by {by}<br>'
            html += f'<small style="color: #6b7280;">{at}</small><br>'
            if notes:
                html += f'<p style="margin: 5px 0; font-style: italic;">Notes: {notes}</p>'
            if reason:
                html += f'<p style="margin: 5px 0; color: #ef4444;">Reason: {reason}</p>'
            html += '</div>'
        
        html += '</div>'
        return format_html(html)
    moderation_history_display.short_description = 'History'
    
    def rejection_reason_display(self, obj):
        """Affiche la raison du rejet si présente"""
        if obj.rejection_reason:
            return format_html(
                '<div style="background: #fee2e2; padding: 10px; border-radius: 5px; border-left: 4px solid #ef4444;">'
                '<strong style="color: #ef4444;">❌ Rejection Reason:</strong><br>'
                '<p style="margin: 5px 0;">{}</p>'
                '</div>',
                obj.rejection_reason
            )
        return format_html('<p style="color: #9ca3af;">—</p>')
    rejection_reason_display.short_description = 'Rejection Reason'
    
    def quick_moderation_actions(self, obj):
        """Actions rapides d'approval/rejection si PENDING"""
        if obj.moderation_status != 'PENDING_MODERATION':
            return format_html('<span style="color: #9ca3af;">—</span>')
        
        return format_html(
            '<div style="display: flex; gap: 5px; flex-wrap: nowrap;">'
            '<button onclick="if(confirm(\'Approve this profile?\')) {{ window.location.href=\'/admin/main/unicornescortprofile/{}/change/?action=approve\'; }}" '
            'style="background: #10b981; color: white; padding: 4px 8px; border-radius: 4px; border: none; cursor: pointer; font-size: 10px; font-weight: bold; white-space: nowrap;">✅</button>'
            '<button onclick="if(confirm(\'Reject this profile?\')) {{ var reason = prompt(\'Reason:\'); if(reason) {{ window.location.href=\'/admin/main/unicornescortprofile/{}/change/?action=reject&reason=\' + encodeURIComponent(reason); }} }}" '
            'style="background: #ef4444; color: white; padding: 4px 8px; border-radius: 4px; border: none; cursor: pointer; font-size: 10px; font-weight: bold; white-space: nowrap;">❌</button>'
            '</div>',
            obj.id, obj.id
        )
    quick_moderation_actions.short_description = '⚡ Moderation'
    
    def status_badges(self, obj):
        """Affiche les badges de statut"""
        badges = []
        
        if obj.is_active:
            badges.append('<span style="background: #28a745; color: white; padding: 2px 6px; border-radius: 3px; font-size: 11px;">ACTIVE</span>')
        else:
            badges.append('<span style="background: #6c757d; color: white; padding: 2px 6px; border-radius: 3px; font-size: 11px;">INACTIVE</span>')
            
        if obj.verified_id:
            badges.append('<span style="background: #007bff; color: white; padding: 2px 6px; border-radius: 3px; font-size: 11px;">✅ VERIFIED ID</span>')
            
        if obj.creator_certified:
            badges.append('<span style="background: #ff69b4; color: white; padding: 2px 6px; border-radius: 3px; font-size: 11px;">🎬 CREATOR CERTIFIED</span>')
            
        if obj.is_complete:
            badges.append('<span style="background: #17a2b8; color: white; padding: 2px 6px; border-radius: 3px; font-size: 11px;">COMPLETE</span>')
        
        return format_html(' '.join(badges))
    status_badges.short_description = 'Status'
    status_badges.allow_tags = True
    
    def get_location_display(self, obj):
        """Affiche la localisation depuis UnicornLocation"""
        try:
            if hasattr(obj, 'location') and obj.location:
                location = obj.location
                if location.city and location.country:
                    # ✅ FIX: Utiliser format() au lieu de f-string pour éviter ValueError
                    return "{}, {}".format(location.city.get_name(), location.country.get_name())
                elif location.city:
                    return location.city.get_name()
                elif location.country:
                    return location.country.get_name()
            return "📍 Not set"
        except:
            return "📍 Error"
    
    get_location_display.short_description = '📍 Location'
    
    def creator_check(self, obj):
        """🎬 Vérifie si le profil a des plateformes creator mais n'est pas certifié"""
        has_creator_platforms = False
        if hasattr(obj, 'creator_platforms'):
            creator = obj.creator_platforms
            has_creator_platforms = bool(creator.onlyfans or creator.mym or creator.pornhub)
        
        if has_creator_platforms and not obj.creator_certified:
            return format_html(
                '<span style="background: #ff9800; color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">⚠️ NEEDS CERTIFICATION</span>'
            )
        elif has_creator_platforms and obj.creator_certified:
            return format_html(
                '<span style="background: #ff69b4; color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">✅ CREATOR CERTIFIED</span>'
            )
        return format_html('<span style="color: #9ca3af;">—</span>')
    creator_check.short_description = '🎬 Creator Status'
    
    def photo_verification_status(self, obj):
        """📸 Affiche le statut de vérification des photos"""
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
        """⚡ Actions rapides en 1 clic"""
        from django.utils.safestring import mark_safe
        actions = []
        
        # Action: Certifier creator si plateformes présentes
        if hasattr(obj, 'creator_platforms'):
            creator = obj.creator_platforms
            if (creator.onlyfans or creator.mym or creator.pornhub) and not obj.creator_certified:
                # ✅ FIX: Utiliser mark_safe au lieu de format_html pour éviter double parsing
                action_html = '<a href="javascript:void(0)" onclick="' \
                    "if(confirm('Certify as Creator?')) {{ " \
                    "fetch('/admin/main/unicornescortprofile/{}/certify_creator/', {{method: 'POST', headers: {{'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value}}}}).then(() => location.reload()); " \
                    '}}" ' \
                    'style="background: #ff69b4; color: white; padding: 4px 8px; border-radius: 4px; text-decoration: none; font-size: 11px; font-weight: bold; margin-right: 5px;">🎬 Certify</a>'.format(obj.id)
                actions.append(mark_safe(action_html))
        
        # Action: Vérifier ID si photos de vérification présentes
        if not obj.verified_id:
            verification_photos = obj.media_files.filter(
                media_type='photo', 
                photo_type='verification', 
                is_active=True
            ).count()
            if verification_photos > 0:
                # ✅ FIX: Utiliser mark_safe au lieu de format_html pour éviter double parsing
                action_html = '<a href="javascript:void(0)" onclick="' \
                    "if(confirm('Verify ID?')) {{ " \
                    "fetch('/admin/main/unicornescortprofile/{}/verify_id/', {{method: 'POST', headers: {{'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value}}}}).then(() => location.reload()); " \
                    '}}" ' \
                    'style="background: #007bff; color: white; padding: 4px 8px; border-radius: 4px; text-decoration: none; font-size: 11px; font-weight: bold; margin-right: 5px;">✅ Verify ID</a>'.format(obj.id)
                actions.append(mark_safe(action_html))
        
        if not actions:
            return format_html('<span style="color: #9ca3af;">—</span>')
        
        # ✅ FIX: Utiliser mark_safe pour joindre les actions déjà safe
        return mark_safe(''.join(actions))
    quick_actions.short_description = '⚡ Quick Actions'
    
    # ========================================
    # 🛡️ ACTIONS BULK DE MODÉRATION
    # ========================================
    
    def bulk_approve(self, request, queryset):
        """Approuve plusieurs profils en PENDING (max 50)"""
        # Limiter à 50 profils max pour éviter timeout
        if queryset.count() > 50:
            self.message_user(request, '⚠️ Maximum 50 profiles at once. Please select fewer profiles.', messages.ERROR)
            return
        
        pending_profiles = queryset.filter(moderation_status='PENDING_MODERATION')
        
        if not pending_profiles.exists():
            self.message_user(request, '⚠️ No PENDING profiles selected.', messages.WARNING)
            return
        
        # Approuver chaque profil (envoie email)
        approved_count = 0
        for profile in pending_profiles:
            try:
                profile.approve(approved_by=request.user)
                approved_count += 1
            except Exception as e:
                self.message_user(request, f'❌ Error approving {profile.escort_name}: {str(e)}', messages.ERROR)
        
        if approved_count > 0:
            self.message_user(
                request, 
                f'✅ {approved_count} profile(s) approved! Emails sent to escorts.', 
                messages.SUCCESS
            )
    bulk_approve.short_description = '✅ Approve Selected (PENDING only, max 50)'
    
    def bulk_reject(self, request, queryset):
        """Rejette plusieurs profils en PENDING (max 50) - Demande une raison"""
        # Limiter à 50 profils max
        if queryset.count() > 50:
            self.message_user(request, '⚠️ Maximum 50 profiles at once. Please select fewer profiles.', messages.ERROR)
            return
        
        pending_profiles = queryset.filter(moderation_status='PENDING_MODERATION')
        
        if not pending_profiles.exists():
            self.message_user(request, '⚠️ No PENDING profiles selected.', messages.WARNING)
            return
        
        # IMPORTANT: Pour bulk reject, on ne peut pas demander de raison par profil
        # On va utiliser une raison générique
        self.message_user(
            request,
            '⚠️ For bulk reject, use the detail page for each profile to provide specific rejection reasons.',
            messages.WARNING
        )
    bulk_reject.short_description = '❌ Reject Selected (see individual profiles for reason)'
    
    # ========================================
    # 📝 ACTIONS ADMIN CLASSIQUES
    # ========================================
    
    def mark_as_complete(self, request, queryset):
        """Marque les profils sélectionnés comme complets"""
        # ✅ FIX: Limiter à 50 profils max
        if queryset.count() > 50:
            self.message_user(request, '⚠️ Maximum 50 profiles at once. Please select fewer profiles.', messages.ERROR)
            return
        
        updated = queryset.update(is_complete=True)
        self.message_user(request, f'✅ {updated} profile(s) marked as complete.')
    mark_as_complete.short_description = '✅ Mark as Complete (Max 50)'
    
    def mark_as_incomplete(self, request, queryset):
        """Marque les profils sélectionnés comme incomplets"""
        # ✅ FIX: Limiter à 50 profils max
        if queryset.count() > 50:
            self.message_user(request, '⚠️ Maximum 50 profiles at once. Please select fewer profiles.', messages.ERROR)
            return
        
        updated = queryset.update(is_complete=False)
        self.message_user(request, f'✅ {updated} profile(s) marked as incomplete.')
    mark_as_incomplete.short_description = '❌ Mark as Incomplete (Max 50)'
    
    def activate_profiles(self, request, queryset):
        """Active les profils sélectionnés"""
        # ✅ FIX: Limiter à 50 profils max
        if queryset.count() > 50:
            self.message_user(request, '⚠️ Maximum 50 profiles at once. Please select fewer profiles.', messages.ERROR)
            return
        
        updated = queryset.update(is_active=True)
        self.message_user(request, f'✅ {updated} profile(s) activated.')
    activate_profiles.short_description = '🟢 Activate Profiles (Max 50)'
    
    def deactivate_profiles(self, request, queryset):
        """Désactive les profils sélectionnés"""
        # ✅ FIX: Limiter à 50 profils max + Confirmation
        count = queryset.count()
        
        if count > 50:
            self.message_user(request, '⚠️ Maximum 50 profiles at once. Please select fewer profiles.', messages.ERROR)
            return
        
        # ✅ FIX: Demander confirmation pour actions critiques
        if not request.POST.get('confirm_deactivate'):
            # Stocker les IDs dans la session pour confirmation
            request.session['pending_deactivate_ids'] = list(queryset.values_list('id', flat=True))
            self.message_user(
                request, 
                f'⚠️ You are about to DEACTIVATE {count} profile(s). Click the action again to confirm.',
                messages.WARNING
            )
            return
        
        # Confirmation reçue, procéder
        if 'pending_deactivate_ids' in request.session:
            del request.session['pending_deactivate_ids']
        
        updated = queryset.update(is_active=False)
        self.message_user(request, f'✅ {updated} profile(s) deactivated.')
    deactivate_profiles.short_description = '🔴 Deactivate Profiles (Max 50)'
    
    def verify_id(self, request, queryset):
        """Vérifie l'ID des profils sélectionnés"""
        updated = queryset.update(verified_id=True)
        self.message_user(request, f'{updated} profile(s) ID verified.')
    verify_id.short_description = '✅ Verify ID'
    
    def certify_creator(self, request, queryset):
        """Certifie les créateurs sélectionnés"""
        updated = queryset.update(creator_certified=True)
        self.message_user(request, f'{updated} profile(s) certified as creator.')
    certify_creator.short_description = '🎬 Certify as Creator'
    
    def auto_certify_creators(self, request, queryset):
        """🎬 Auto-certifie les creators qui ont des plateformes mais ne sont pas certifiés"""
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
        """✅ Auto-vérifie les profils qui ont des photos de vérification valides"""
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
        """🚫 Rejette les photos hors contexte (à améliorer avec IA plus tard)"""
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
    
    def export_to_csv(self, request, queryset):
        """Exporte les profils sélectionnés en CSV"""
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="unicorn_profiles_export.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['ID', 'Name', 'User', 'Gender', 'Age', 'Location', 'Active', 'Complete', 'Verified', 'Creator', 'Created At'])
        
        for obj in queryset:
            location = f"{obj.location.city.get_name()}, {obj.location.country.get_name()}" if hasattr(obj, 'location') and obj.location else "N/A"
            writer.writerow([
                obj.id,
                obj.escort_name,
                obj.user.username,
                obj.get_gender_display(),
                obj.age or 'N/A',
                location,
                'Yes' if obj.is_active else 'No',
                'Yes' if obj.is_complete else 'No',
                'Yes' if obj.verified_id else 'No',
                'Yes' if obj.creator_certified else 'No',
                obj.created_at.strftime('%Y-%m-%d %H:%M')
            ])
        
        return response
    export_to_csv.short_description = '📥 Export to CSV'
    
    # ========================================
    # 🛡️ GESTION DES ACTIONS RAPIDES (approve/reject)
    # ========================================
    
    def changeform_view(self, request, object_id=None, form_url='', extra_context=None):
        """
        Override pour intercepter les actions AVANT le traitement du formulaire
        """
        from django.shortcuts import redirect
        
        # Si c'est une modification (pas création) et qu'il y a une action
        if object_id and request.GET.get('action'):
            obj = self.get_object(request, object_id)
            action = request.GET.get('action')
            
            # Action APPROVE
            if action == 'approve':
                if obj.moderation_status == 'PENDING_MODERATION':
                    try:
                        obj.approve(approved_by=request.user)
                        self.message_user(
                            request, 
                            f'✅ Profile "{obj.escort_name}" approved! Confirmation email sent.',
                            messages.SUCCESS
                        )
                    except Exception as e:
                        self.message_user(
                            request, 
                            f'❌ Error approving profile: {str(e)}',
                            messages.ERROR
                        )
                else:
                    self.message_user(
                        request,
                        f'⚠️ Profile is {obj.moderation_status}, not PENDING.',
                        messages.WARNING
                    )
                return redirect(f'/admin/main/unicornescortprofile/')
            
            # Action REJECT
            elif action == 'reject':
                print(f"🔧 DEBUG: Reject action triggered for profile {obj.escort_name} (ID: {obj.id})")
                print(f"   Current status: {obj.moderation_status}")
                
                if obj.moderation_status == 'PENDING_MODERATION':
                    try:
                        # Raison générique par défaut
                        generic_reason = "Votre annonce ne respecte pas nos standards de qualité. Veuillez vérifier vos photos, description et informations, puis re-soumettre votre profil."
                        
                        print(f"   Calling obj.reject()...")
                        obj.reject(reason=generic_reason, rejected_by=request.user)
                        
                        # Vérifier le changement
                        obj.refresh_from_db()
                        print(f"   ✅ New status after reject: {obj.moderation_status}")
                        print(f"   Is active: {obj.is_active}")
                        
                        self.message_user(
                            request,
                            f'❌ Profile "{obj.escort_name}" rejected. Generic email sent to escort.',
                            messages.SUCCESS
                        )
                    except Exception as e:
                        import traceback
                        print(f"   ❌ ERROR in reject:")
                        traceback.print_exc()
                        self.message_user(
                            request,
                            f'❌ Error rejecting profile: {str(e)}',
                            messages.ERROR
                        )
                else:
                    self.message_user(
                        request,
                        f'⚠️ Profile is {obj.moderation_status}, not PENDING.',
                        messages.WARNING
                    )
                return redirect(f'/admin/main/unicornescortprofile/')
        
        # Comportement par défaut
        return super().changeform_view(request, object_id, form_url, extra_context)

@admin.register(MemberProfile)
class MemberProfileAdmin(admin.ModelAdmin):
    list_display = ["get_username", "get_favorite_count"]
    search_fields = ["user_profile__user__username"]
    readonly_fields = ["user_profile"]
    
    def get_username(self, obj):
        return obj.user_profile.user.username
    get_username.short_description = "Utilisateur"
    
    def get_favorite_count(self, obj):
        from main.models import UnicornFavorite
        return UnicornFavorite.objects.filter(user=obj.user_profile.user).count()
    get_favorite_count.short_description = "Escorts favorites"

@admin.register(AgencyProfile)
class AgencyProfileAdmin(admin.ModelAdmin):
    list_display = ["agency_name", "status", "is_verified", "phone_number", "website"]
    list_filter = ["status", "is_verified"]
    search_fields = ["agency_name", "website", "phone_number"]

@admin.register(BlacklistedClient)
class BlacklistedClientAdmin(admin.ModelAdmin):
    list_display = ["phone_number", "added_by", "created_at", "message_preview"]
    list_filter = ["created_at"]
    search_fields = ["phone_number", "message", "added_by__user_profile__user__username"]
    readonly_fields = ["created_at"]
    
    def message_preview(self, obj):
        return obj.message[:50] + "..." if len(obj.message) > 50 else obj.message
    message_preview.short_description = "Message"

@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ["get_name", "code", "active", "priority", "city_count"]
    list_filter = ["active", "priority"]
    search_fields = ["code"]
    ordering = ["-priority", "code"]
    
    def get_queryset(self, request):
        """🚀 Optimisation - Annotate city_count pour éviter N+1"""
        return super().get_queryset(request).annotate(
            active_city_count=Count('cities', filter=Q(cities__active=True))
        )
    
    def get_name(self, obj):
        return obj.get_name()
    get_name.short_description = "Nom"
    
    def city_count(self, obj):
        """Utilise l'annotation au lieu d'une query"""
        return getattr(obj, 'active_city_count', 0)
    city_count.short_description = "Nombre de villes"
    city_count.admin_order_field = 'active_city_count'

@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ["get_name", "country", "active", "has_districts"]
    list_filter = ["country", "active", "has_districts"]
    search_fields = ["code", "country__code"]
    ordering = ["country__code", "code"]
    
    def get_name(self, obj):
        return obj.get_name()
    get_name.short_description = "Nom"

@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ["get_name", "city", "active", "postal_code"]
    list_filter = ["city__country", "city", "active"]
    search_fields = ["code", "city__code", "city__country__code"]
    ordering = ["city__country__code", "city__code", "code"]
    
    def get_name(self, obj):
        return obj.get_name()
    get_name.short_description = "Nom"

@admin.register(AffiliateTracking)
class AffiliateTrackingAdmin(admin.ModelAdmin):
    list_display = ["referral_code", "ambassador_id", "conversion_count", "is_active", "created_at"]
    list_filter = ["is_active", "created_at"]
    search_fields = ["referral_code", "ambassador_id"]
    readonly_fields = ["created_at", "conversion_count"]
    
    def get_queryset(self, request):
        """🚀 Optimisation - Annotate conversion_count pour éviter N+1"""
        return super().get_queryset(request).annotate(
            total_conversions=Count('affiliateconversion')
        )
    
    def conversion_count(self, obj):
        """Utilise l'annotation au lieu d'une query"""
        return getattr(obj, 'total_conversions', 0)
    conversion_count.short_description = "Conversions"
    conversion_count.admin_order_field = 'total_conversions'

@admin.register(AffiliateConversion)
class AffiliateConversionAdmin(admin.ModelAdmin):
    list_display = ["user", "referral_code_display", "conversion_type", "amount", "api_notification_sent", "created_at"]
    list_filter = ["conversion_type", "api_notification_sent", "currency", "created_at"]
    search_fields = ["user__username", "user__email", "affiliate_tracking__referral_code"]
    readonly_fields = ["created_at"]
    raw_id_fields = ["user", "affiliate_tracking"]
    
    def referral_code_display(self, obj):
        return obj.affiliate_tracking.referral_code if obj.affiliate_tracking else "N/A"
    referral_code_display.short_description = "Code Ref"

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    """Admin pour gérer les plans d'abonnement"""
    list_display = ['plan_emoji', 'name', 'plan_type', 'monthly_price', 'yearly_price', 'savings_display']
    list_filter = ['plan_type']
    search_fields = ['name', 'plan_type']
    list_editable = ['monthly_price', 'yearly_price']  # ✅ ÉDITION DIRECTE DEPUIS LA LISTE
    
    fieldsets = [
        ('📋 Plan Information', {
            'fields': ['name', 'plan_type']
        }),
        ('💰 Pricing - EDITABLE', {
            'fields': ['monthly_price', 'yearly_price'],
            'description': '✏️ <strong>You can edit these prices directly!</strong> Set the monthly and yearly prices for this plan.'
        }),
    ]
    
    def plan_emoji(self, obj):
        emojis = {
            'BASIC': '💎',
            'PREMIUM': '👑',
            'VIP': '⭐'
        }
        return emojis.get(obj.plan_type, '📦')
    plan_emoji.short_description = ''
    
    def monthly_price_display(self, obj):
        return format_html(
            '<span style="color: #FE94D3; font-weight: bold; font-size: 1.1em;">${}</span>',
            obj.monthly_price
        )
    monthly_price_display.short_description = '💳 Monthly Price'
    
    def yearly_price_display(self, obj):
        return format_html(
            '<span style="color: #8C1ED6; font-weight: bold; font-size: 1.1em;">${}</span>',
            obj.yearly_price
        )
    yearly_price_display.short_description = '📅 Yearly Price'
    
    def savings_display(self, obj):
        monthly_total = obj.monthly_price * 12
        savings = monthly_total - obj.yearly_price
        if savings > 0:
            percent = (savings / monthly_total) * 100
            return format_html(
                '<span style="color: #FFD700; font-weight: bold;">-${} ({}%)</span>',
                savings,
                int(percent)
            )
        return '-'
    savings_display.short_description = '💰 Yearly Savings'


@admin.register(UnicornSubscription)
class UnicornSubscriptionAdmin(admin.ModelAdmin):
    """Admin pour gérer les abonnements Unicorn"""
    list_display = ['profile_name', 'plan_badge', 'billing_cycle', 'price_paid', 'status_badge', 'expires_at', 'days_left']
    list_filter = ['plan__plan_type', 'billing_cycle', 'is_active', 'auto_renew']
    search_fields = ['profile__escort_name', 'profile__user__username']
    readonly_fields = ['created_at', 'updated_at', 'activated_at']
    
    fieldsets = [
        ('👤 Profile', {
            'fields': ['profile']
        }),
        ('💎 Subscription Details', {
            'fields': ['plan', 'billing_cycle', 'price_paid']
        }),
        ('📅 Dates', {
            'fields': ['activated_at', 'expires_at']
        }),
        ('⚙️ Settings', {
            'fields': ['is_active', 'auto_renew']
        }),
        ('🕐 Timestamps', {
            'fields': ['created_at', 'updated_at'],
            'classes': ['collapse']
        }),
    ]
    
    def profile_name(self, obj):
        return obj.profile.escort_name
    profile_name.short_description = '👤 Profile'
    
    def plan_badge(self, obj):
        if not obj.plan:
            return format_html('<span style="background: #666; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">🆓 FREE</span>')
        
        colors = {
            'BASIC': '#FE94D3',
            'PREMIUM': '#FF69B4',
            'VIP': '#4eaaff'
        }
        emojis = {
            'BASIC': '💎',
            'PREMIUM': '👑',
            'VIP': '⭐'
        }
        color = colors.get(obj.plan.plan_type, '#666')
        emoji = emojis.get(obj.plan.plan_type, '📦')
        
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">{} {}</span>',
            color,
            emoji,
            obj.plan.plan_type
        )
    plan_badge.short_description = '💎 Plan'
    
    def status_badge(self, obj):
        if obj.is_active and not obj.is_expired:
            return format_html('<span style="background: #28a745; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">✅ Active</span>')
        elif obj.is_expired:
            return format_html('<span style="background: #dc3545; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">⏰ Expired</span>')
        else:
            return format_html('<span style="background: #ffc107; color: black; padding: 4px 12px; border-radius: 12px; font-weight: bold;">⏸️ Inactive</span>')
    status_badge.short_description = '📊 Status'
    
    def days_left(self, obj):
        days = obj.days_remaining
        if days > 30:
            color = '#28a745'
        elif days > 7:
            color = '#ffc107'
        else:
            color = '#dc3545'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} days</span>',
            color,
            days
        )
    days_left.short_description = '⏰ Days Left'


@admin.register(UnicornReview)
class UnicornReviewAdmin(admin.ModelAdmin):
    list_display = ['get_profile_name', 'reviewer', 'rating', 'is_verified', 'is_hidden', 'created_at']
    list_filter = ['is_verified', 'is_hidden', 'rating', 'created_at']
    search_fields = ['profile__escort_name', 'reviewer__username', 'comment']
    readonly_fields = ['created_at', 'updated_at']
    list_editable = ['is_verified', 'is_hidden']
    actions = ['verify_reviews', 'hide_reviews', 'show_reviews']
    
    fieldsets = (
        ('Review Information', {
            'fields': ('profile', 'reviewer', 'rating', 'comment')
        }),
        ('Moderation', {
            'fields': ('is_verified', 'is_hidden', 'moderation_notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_profile_name(self, obj):
        """Affiche le nom du profil"""
        return obj.profile.escort_name
    get_profile_name.short_description = 'Profile'
    get_profile_name.admin_order_field = 'profile__escort_name'
    
    def verify_reviews(self, request, queryset):
        """Vérifie les avis sélectionnés"""
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} review(s) verified.')
    verify_reviews.short_description = '✅ Verify Reviews'
    
    def hide_reviews(self, request, queryset):
        """Cache les avis sélectionnés"""
        updated = queryset.update(is_hidden=True)
        self.message_user(request, f'{updated} review(s) hidden.')
    hide_reviews.short_description = '🚫 Hide Reviews'
    
    def show_reviews(self, request, queryset):
        """Affiche les avis sélectionnés"""
        updated = queryset.update(is_hidden=False)
        self.message_user(request, f'{updated} review(s) shown.')
    show_reviews.short_description = '👁️ Show Reviews'


@admin.register(UnicornFavorite)
class UnicornFavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_profile_name', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'profile__escort_name']
    readonly_fields = ['created_at']
    
    def get_queryset(self, request):
        """🚀 Optimisation queries"""
        return super().get_queryset(request).select_related('user', 'profile')
    
    fieldsets = (
        ('Favorite Information', {
            'fields': ('user', 'profile')
        }),
        ('Timestamp', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def get_profile_name(self, obj):
        """Affiche le nom du profil"""
        return obj.profile.escort_name
    get_profile_name.short_description = 'Profile'
    get_profile_name.admin_order_field = 'profile__escort_name'


# ================================================================================
# 🚀 NOUVEAUX ADMINS STANDALONE - Gestion complète des modèles Unicorn
# ================================================================================

@admin.register(UnicornMedia)
class UnicornMediaAdmin(admin.ModelAdmin):
    """
    📸 Admin UnicornMedia Standalone - Gestion complète des médias
    Permet de gérer tous les médias d'un coup avec filtres et actions bulk
    """
    list_display = ['thumbnail_preview', 'profile_link', 'media_type', 'sub_type', 'content_check', 'file_size_display', 'dimensions', 'status_display', 'quick_media_actions', 'created_at']
    list_filter = ['media_type', 'photo_type', 'video_type', 'is_verified', 'is_active', 'is_primary', 'created_at']
    search_fields = ['profile__escort_name', 'profile__user__username', 'file_name']
    readonly_fields = ['created_at', 'file_size', 'width', 'height', 'duration']
    actions = ['verify_media', 'activate_media', 'deactivate_media', 'set_as_primary', 'reject_inappropriate_media', 'delete_selected_media']
    list_per_page = 50
    date_hierarchy = 'created_at'
    
    def get_queryset(self, request):
        """🚀 Optimisation - Select related profile"""
        return super().get_queryset(request).select_related('profile__user')
    
    fieldsets = (
        ('📸 Media Information', {
            'fields': ('profile', 'media_type', 'photo_type', 'video_type', 'file_name')
        }),
        ('📐 File Details', {
            'fields': ('file_size', 'width', 'height', 'duration', 'supabase_url')
        }),
        ('⚙️ Settings', {
            'fields': ('is_primary', 'is_verified', 'is_active', 'display_order')
        }),
        ('📅 Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def thumbnail_preview(self, obj):
        """Prévisualisation du média"""
        if obj and obj.supabase_url:
            if obj.media_type == 'photo':
                return format_html(
                    '<img src="{}" style="width: 80px; height: 80px; border-radius: 8px; object-fit: cover; border: 2px solid #8b5cf6;" />',
                    obj.supabase_url
                )
            elif obj.media_type == 'video':
                return format_html(
                    '<div style="width: 80px; height: 80px; background: linear-gradient(135deg, #667eea, #764ba2); border-radius: 8px; display: flex; align-items: center; justify-content: center; color: white; font-size: 24px;">🎥</div>'
                )
        return format_html('<div style="width: 80px; height: 80px; background: #f3f4f6; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: #9ca3af;">❌</div>')
    thumbnail_preview.short_description = 'Preview'
    
    def profile_link(self, obj):
        """Lien vers le profil"""
        if obj.profile:
            url = reverse('admin:main_unicornescortprofile_change', args=[obj.profile.id])
            return format_html('<a href="{}" style="color: #FE94D3; font-weight: bold;">{}</a>', url, obj.profile.escort_name)
        return 'N/A'
    profile_link.short_description = 'Profile'
    profile_link.admin_order_field = 'profile__escort_name'
    
    def sub_type(self, obj):
        """Type spécifique (photo_type ou video_type)"""
        if obj.photo_type:
            colors = {'profile': '#3b82f6', 'gallery': '#8b5cf6', 'verification': '#10b981'}
            color = colors.get(obj.photo_type, '#6b7280')
            return format_html('<span style="background: {}; color: white; padding: 2px 8px; border-radius: 4px; font-size: 10px;">{}</span>', color, obj.get_photo_type_display())
        elif obj.video_type:
            return format_html('<span style="background: #f59e0b; color: white; padding: 2px 8px; border-radius: 4px; font-size: 10px;">{}</span>', obj.get_video_type_display())
        return '-'
    sub_type.short_description = 'Type'
    
    def file_size_display(self, obj):
        """Taille du fichier formatée"""
        if obj.file_size:
            return obj.get_formatted_size()
        return '-'
    file_size_display.short_description = 'Size'
    file_size_display.admin_order_field = 'file_size'
    
    def dimensions(self, obj):
        """Dimensions ou durée"""
        if obj.width and obj.height:
            # ✅ FIX: Utiliser format() au lieu de f-string pour éviter ValueError
            return "{}×{}px".format(obj.width, obj.height)
        elif obj.duration:
            return obj.get_formatted_duration()
        return '-'
    dimensions.short_description = 'Dimensions'
    
    def content_check(self, obj):
        """🔍 Vérifie si la photo est appropriée (à améliorer avec IA)"""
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
        """⚡ Actions rapides pour les médias"""
        if obj.media_type != 'photo':
            return format_html('<span style="color: #9ca3af;">—</span>')
        
        actions = []
        
        if not obj.is_verified:
            actions.append(
                format_html(
                    '<a href="javascript:void(0)" onclick="'
                    "if(confirm('Verify this photo?')) {{{{ "
                    "fetch('/admin/main/unicornmedia/{}/verify/', {{{{method: 'POST', headers: {{{{'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value}}}}}}}}).then(() => location.reload()); "
                    '}}}}" '
                    'style="background: #10b981; color: white; padding: 4px 8px; border-radius: 4px; text-decoration: none; font-size: 11px; font-weight: bold; margin-right: 5px;">✅ Verify</a>',
                    obj.id
                )
            )
        
        if obj.is_active:
            actions.append(
                format_html(
                    '<a href="javascript:void(0)" onclick="'
                    "if(confirm('Reject this photo (inappropriate content)?')) {{{{ "
                    "fetch('/admin/main/unicornmedia/{}/reject/', {{{{method: 'POST', headers: {{{{'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value}}}}}}}}).then(() => location.reload()); "
                    '}}}}" '
                    'style="background: #ef4444; color: white; padding: 4px 8px; border-radius: 4px; text-decoration: none; font-size: 11px; font-weight: bold;">🚫 Reject</a>',
                    obj.id
                )
            )
        
        if not actions:
            return format_html('<span style="color: #9ca3af;">—</span>')
        
        return format_html(''.join(actions))
    quick_media_actions.short_description = '⚡ Actions'
    
    def status_display(self, obj):
        """Statut du média"""
        badges = []
        if obj.is_primary:
            badges.append('<span style="background: #fbbf24; color: black; padding: 2px 6px; border-radius: 3px; font-size: 9px;">⭐ PRIMARY</span>')
        if obj.is_verified:
            badges.append('<span style="background: #10b981; color: white; padding: 2px 6px; border-radius: 3px; font-size: 9px;">✅ VERIFIED</span>')
        if obj.is_active:
            badges.append('<span style="background: #3b82f6; color: white; padding: 2px 6px; border-radius: 3px; font-size: 9px;">🟢 ACTIVE</span>')
        else:
            badges.append('<span style="background: #ef4444; color: white; padding: 2px 6px; border-radius: 3px; font-size: 9px;">🔴 INACTIVE</span>')
        return format_html(' '.join(badges))
    status_display.short_description = 'Status'
    
    # Actions Bulk
    def verify_media(self, request, queryset):
        """Vérifie les médias sélectionnés"""
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} media(s) verified.')
    verify_media.short_description = '✅ Verify Media'
    
    def activate_media(self, request, queryset):
        """Active les médias sélectionnés"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} media(s) activated.')
    activate_media.short_description = '🟢 Activate Media'
    
    def deactivate_media(self, request, queryset):
        """Désactive les médias sélectionnés"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} media(s) deactivated.')
    deactivate_media.short_description = '🔴 Deactivate Media'
    
    def set_as_primary(self, request, queryset):
        """Définit comme média principal (1 seul par profil)"""
        count = 0
        for media in queryset:
            # Retire le flag primary des autres médias du même profil
            UnicornMedia.objects.filter(profile=media.profile, is_primary=True).update(is_primary=False)
            # Set ce média comme primary
            media.is_primary = True
            media.save()
            count += 1
        self.message_user(request, f'{count} media(s) set as primary.')
    set_as_primary.short_description = '⭐ Set as Primary'
    
    def reject_inappropriate_media(self, request, queryset):
        """🚫 Rejette les médias hors contexte (inappropriés)"""
        count = 0
        for media in queryset.filter(media_type='photo', is_active=True):
            media.is_active = False
            media.is_verified = False
            media.save()
            count += 1
        self.message_user(request, f'🚫 {count} media(s) rejected as inappropriate.')
    reject_inappropriate_media.short_description = '🚫 Reject Inappropriate Media'
    
    def delete_selected_media(self, request, queryset):
        """Supprime les médias sélectionnés"""
        count = queryset.count()
        queryset.delete()
        self.message_user(request, f'{count} media(s) deleted.')
    delete_selected_media.short_description = '🗑️ Delete Media'


@admin.register(UnicornLocation)
class UnicornLocationAdmin(admin.ModelAdmin):
    """
    📍 Admin UnicornLocation Standalone - Gestion des locations
    """
    list_display = ['profile_link', 'country_display', 'city_display', 'district_1_display', 'district_2_display']
    list_filter = ['country', 'city']
    search_fields = ['profile__escort_name', 'country__name_en', 'city__name_en']
    
    def get_queryset(self, request):
        """🚀 Optimisation queries"""
        return super().get_queryset(request).select_related('profile', 'country', 'city', 'district_1', 'district_2')
    
    def profile_link(self, obj):
        """Lien vers le profil"""
        url = reverse('admin:main_unicornescortprofile_change', args=[obj.profile.id])
        return format_html('<a href="{}" style="color: #FE94D3; font-weight: bold;">{}</a>', url, obj.profile.escort_name)
    profile_link.short_description = 'Profile'
    
    def country_display(self, obj):
        return obj.country.get_name() if obj.country else '-'
    country_display.short_description = 'Country'
    
    def city_display(self, obj):
        return obj.city.get_name() if obj.city else '-'
    city_display.short_description = 'City'
    
    def district_1_display(self, obj):
        return obj.district_1.get_name() if obj.district_1 else '-'
    district_1_display.short_description = 'District 1'
    
    def district_2_display(self, obj):
        return obj.district_2.get_name() if obj.district_2 else '-'
    district_2_display.short_description = 'District 2'


@admin.register(UnicornLanguages)
class UnicornLanguagesAdmin(admin.ModelAdmin):
    """
    🗣️ Admin UnicornLanguages Standalone - Gestion des langues
    """
    list_display = ['profile_link', 'language_1_display', 'language_1_level', 'language_2_display', 'language_2_level']
    list_filter = ['language_1', 'language_2', 'language_1_level', 'language_2_level']
    search_fields = ['profile__escort_name', 'profile__user__username']
    
    def get_queryset(self, request):
        """🚀 Optimisation queries"""
        return super().get_queryset(request).select_related('profile__user')
    
    def profile_link(self, obj):
        """Lien vers le profil"""
        url = reverse('admin:main_unicornescortprofile_change', args=[obj.profile.id])
        return format_html('<a href="{}" style="color: #FE94D3; font-weight: bold;">{}</a>', url, obj.profile.escort_name)
    profile_link.short_description = 'Profile'
    
    def language_1_display(self, obj):
        return obj.get_language_1_display() if obj.language_1 else '-'
    language_1_display.short_description = 'Primary Language'
    
    def language_2_display(self, obj):
        return obj.get_language_2_display() if obj.language_2 else '-'
    language_2_display.short_description = 'Secondary Language'


@admin.register(UnicornCreator)
class UnicornCreatorAdmin(admin.ModelAdmin):
    """
    🎬 Admin UnicornCreator Standalone - Gestion des plateformes créateurs
    """
    list_display = ['profile_link', 'has_onlyfans', 'has_mym', 'has_pornhub', 'platforms_count']
    list_filter = ['created_at']
    search_fields = ['profile__escort_name', 'profile__user__username', 'onlyfans', 'mym', 'pornhub']
    readonly_fields = ['created_at', 'updated_at']
    
    def get_queryset(self, request):
        """🚀 Optimisation queries"""
        return super().get_queryset(request).select_related('profile__user')
    
    fieldsets = (
        ('🎬 Creator Platforms', {
            'fields': ('profile', 'onlyfans', 'mym', 'pornhub')
        }),
        ('📅 Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def profile_link(self, obj):
        """Lien vers le profil"""
        url = reverse('admin:main_unicornescortprofile_change', args=[obj.profile.id])
        return format_html('<a href="{}" style="color: #FE94D3; font-weight: bold;">{}</a>', url, obj.profile.escort_name)
    profile_link.short_description = 'Profile'
    
    def has_onlyfans(self, obj):
        if obj.onlyfans:
            return format_html('<a href="{}" target="_blank" style="color: #00AFF0; font-weight: bold;">✅ OnlyFans</a>', obj.onlyfans)
        return format_html('<span style="color: #9ca3af;">❌</span>')
    has_onlyfans.short_description = 'OnlyFans'
    
    def has_mym(self, obj):
        if obj.mym:
            return format_html('<a href="{}" target="_blank" style="color: #FF006B; font-weight: bold;">✅ MYM</a>', obj.mym)
        return format_html('<span style="color: #9ca3af;">❌</span>')
    has_mym.short_description = 'MYM'
    
    def has_pornhub(self, obj):
        if obj.pornhub:
            return format_html('<a href="{}" target="_blank" style="color: #FFA500; font-weight: bold;">✅ Pornhub</a>', obj.pornhub)
        return format_html('<span style="color: #9ca3af;">❌</span>')
    has_pornhub.short_description = 'Pornhub'
    
    def platforms_count(self, obj):
        """Nombre de plateformes configurées"""
        count = sum([bool(obj.onlyfans), bool(obj.mym), bool(obj.pornhub)])
        if count > 0:
            return format_html('<span style="color: #10b981; font-weight: bold;">🎬 {}/3</span>', count)
        return format_html('<span style="color: #9ca3af;">0/3</span>')
    platforms_count.short_description = 'Platforms'


# ================================================================================
# 🗂️ ANCIEN SYSTÈME DE MODÉRATION - SUPPRIMÉ
# ================================================================================
# ProfileChangeRequest et ModerationLog ont été supprimés le 9 Nov 2025
# ✅ Nouveau système: moderation_status directement sur UnicornEscortProfile
# Plus simple, plus rapide, zéro email spam ! 🎉


# Configuration de l'admin principal
admin.site.site_header = "FuckNRoses - Administration"
admin.site.site_title = "FuckNRoses Admin"
admin.site.index_title = "Gestion du site FuckNRoses"