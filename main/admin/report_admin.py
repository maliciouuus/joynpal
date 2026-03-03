"""
🚨 Admin for Profile Reports - Système de signalement
"""
from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.urls import reverse
from django.contrib import messages
from main.models import ProfileReport


@admin.register(ProfileReport)
class ProfileReportAdmin(admin.ModelAdmin):
    """
    Admin pour gérer les signalements de profils
    """
    
    list_display = [
        'id',
        'reported_profile_link',
        'reason_badge',
        'priority_badge',
        'status_badge',
        'reporter_info',
        'report_count',
        'created_at_display',
        'action_buttons',
    ]
    
    list_filter = [
        'status',
        'priority',
        'reason',
        'action_taken',
        'created_at',
    ]
    
    search_fields = [
        'reported_profile__escort_name',
        'reported_profile__user__username',
        'reported_by__username',
        'reporter_email',
        'description',
    ]
    
    readonly_fields = [
        'reported_profile',
        'reported_by',
        'reporter_email',
        'reporter_ip',
        'reason',
        'description',
        'created_at',
        'updated_at',
        'reviewed_at',
        'report_count_display',
    ]
    
    fieldsets = (
        ('📋 Report Information', {
            'fields': ('reported_profile', 'reason', 'description', 'priority')
        }),
        ('👤 Reporter', {
            'fields': ('reported_by', 'reporter_email', 'reporter_ip')
        }),
        ('🔍 Moderation', {
            'fields': ('status', 'action_taken', 'reviewed_by', 'moderator_notes')
        }),
        ('📊 Statistics', {
            'fields': ('report_count_display',)
        }),
        ('🕐 Timestamps', {
            'fields': ('created_at', 'updated_at', 'reviewed_at')
        }),
    )
    
    actions = [
        'mark_as_in_review',
        'dismiss_reports',
        'send_warning_to_escort',
        'suspend_profile',
        'ban_account',
        'unban_account',
        'bulk_resolve',
    ]
    
    def reported_profile_link(self, obj):
        """Lien vers le profil signalé"""
        profile = obj.reported_profile
        url = reverse('admin:main_unicornescortprofile_change', args=[profile.pk])
        return format_html(
            '<a href="{}" target="_blank">{}</a>',
            url,
            profile.escort_name
        )
    reported_profile_link.short_description = 'Profile'
    
    def reason_badge(self, obj):
        """Badge coloré pour la raison"""
        colors = {
            'FAKE_PHOTOS': 'danger',
            'SCAM': 'danger',
            'UNDERAGE': 'danger',
            'STOLEN_CONTENT': 'warning',
            'FAKE_LOCATION': 'warning',
            'INAPPROPRIATE_CONTENT': 'warning',
            'SPAM': 'info',
            'HARASSMENT': 'danger',
            'OTHER': 'secondary',
        }
        color = colors.get(obj.reason, 'secondary')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            f'var(--bs-{color})',
            obj.get_reason_display()
        )
    reason_badge.short_description = 'Reason'
    
    def priority_badge(self, obj):
        """Badge de priorité"""
        colors = {
            'LOW': '#28a745',
            'MEDIUM': '#ffc107',
            'HIGH': '#fd7e14',
            'CRITICAL': '#dc3545',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px; font-weight: bold;">{}</span>',
            colors.get(obj.priority, '#6c757d'),
            obj.priority
        )
    priority_badge.short_description = 'Priority'
    
    def status_badge(self, obj):
        """Badge de statut"""
        colors = {
            'PENDING': '#ffc107',
            'IN_REVIEW': '#17a2b8',
            'RESOLVED': '#28a745',
            'DISMISSED': '#6c757d',
        }
        icons = {
            'PENDING': '⏳',
            'IN_REVIEW': '🔍',
            'RESOLVED': '✅',
            'DISMISSED': '❌',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{} {}</span>',
            colors.get(obj.status, '#6c757d'),
            icons.get(obj.status, ''),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def reporter_info(self, obj):
        """Information sur le reporter"""
        if obj.reported_by:
            url = reverse('admin:auth_user_change', args=[obj.reported_by.pk])
            return format_html(
                '<a href="{}" target="_blank">👤 {}</a>',
                url,
                obj.reported_by.username
            )
        elif obj.reporter_email:
            return format_html('📧 {}', obj.reporter_email)
        return format_html('<span style="color: #999;">Anonymous</span>')
    reporter_info.short_description = 'Reporter'
    
    def report_count(self, obj):
        """Nombre total de signalements pour ce profil"""
        count = ProfileReport.objects.filter(
            reported_profile=obj.reported_profile,
            status__in=['PENDING', 'IN_REVIEW']
        ).count()
        
        if count >= 10:
            color = '#dc3545'
            icon = '🚨'
        elif count >= 5:
            color = '#fd7e14'
            icon = '⚠️'
        elif count >= 2:
            color = '#ffc107'
            icon = '⚡'
        else:
            color = '#28a745'
            icon = '✓'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} {}</span>',
            color,
            icon,
            count
        )
    report_count.short_description = 'Total Reports'
    
    def report_count_display(self, obj):
        """Affichage détaillé du nombre de signalements"""
        pending = ProfileReport.objects.filter(
            reported_profile=obj.reported_profile,
            status='PENDING'
        ).count()
        
        in_review = ProfileReport.objects.filter(
            reported_profile=obj.reported_profile,
            status='IN_REVIEW'
        ).count()
        
        resolved = ProfileReport.objects.filter(
            reported_profile=obj.reported_profile,
            status='RESOLVED'
        ).count()
        
        return format_html(
            '<div style="line-height: 1.8;">'
            '<div>⏳ Pending: <strong>{}</strong></div>'
            '<div>🔍 In Review: <strong>{}</strong></div>'
            '<div>✅ Resolved: <strong>{}</strong></div>'
            '<div style="margin-top: 10px; padding-top: 10px; border-top: 1px solid #ddd;">'
            '📊 <strong>Total: {}</strong></div>'
            '</div>',
            pending,
            in_review,
            resolved,
            pending + in_review + resolved
        )
    report_count_display.short_description = 'Report Statistics'
    
    def created_at_display(self, obj):
        """Affichage de la date de création"""
        delta = timezone.now() - obj.created_at
        
        if delta.days == 0:
            if delta.seconds < 3600:
                minutes = delta.seconds // 60
                return format_html(
                    '<span style="color: #dc3545; font-weight: bold;">{}m ago</span>',
                    minutes
                )
            hours = delta.seconds // 3600
            return format_html(
                '<span style="color: #fd7e14; font-weight: bold;">{}h ago</span>',
                hours
            )
        elif delta.days == 1:
            return format_html('<span style="color: #ffc107;">Yesterday</span>')
        elif delta.days < 7:
            return format_html('<span>{} days ago</span>', delta.days)
        else:
            return obj.created_at.strftime('%Y-%m-%d')
    created_at_display.short_description = 'Created'
    
    def action_buttons(self, obj):
        """Boutons d'action rapide"""
        if obj.status == 'PENDING':
            return format_html(
                '<div style="white-space: nowrap;">'
                '<a href="javascript:void(0);" '
                'onclick="if(confirm(\'Mark as In Review?\')) {{ '
                'window.location.href=\'/admin/main/profilereport/{}/change/?action=review\'; }}" '
                'style="background: #17a2b8; color: white; padding: 2px 8px; border-radius: 3px; '
                'text-decoration: none; font-size: 11px; margin-right: 5px;">🔍 Review</a>'
                
                '<a href="javascript:void(0);" '
                'onclick="if(confirm(\'Dismiss this report?\')) {{ '
                'window.location.href=\'/admin/main/profilereport/{}/change/?action=dismiss\'; }}" '
                'style="background: #6c757d; color: white; padding: 2px 8px; border-radius: 3px; '
                'text-decoration: none; font-size: 11px;">❌ Dismiss</a>'
                '</div>',
                obj.pk,
                obj.pk
            )
        return '-'
    action_buttons.short_description = 'Quick Actions'
    
    # ========== ACTIONS ADMIN ==========
    
    def mark_as_in_review(self, request, queryset):
        """Marquer comme en cours de review"""
        updated = queryset.filter(status='PENDING').update(
            status='IN_REVIEW',
            reviewed_by=request.user
        )
        self.message_user(
            request,
            f'🔍 {updated} report(s) marked as In Review',
            messages.SUCCESS
        )
    mark_as_in_review.short_description = "🔍 Mark as In Review"
    
    def dismiss_reports(self, request, queryset):
        """Ignorer les signalements"""
        for report in queryset:
            report.mark_as_reviewed(
                moderator=request.user,
                action_taken='NONE',
                notes='Dismissed by moderator'
            )
            report.status = 'DISMISSED'
            report.save()
        
        self.message_user(
            request,
            f'❌ {queryset.count()} report(s) dismissed',
            messages.SUCCESS
        )
    dismiss_reports.short_description = "❌ Dismiss Reports"
    
    def send_warning_to_escort(self, request, queryset):
        """Envoyer un avertissement à l'escort"""
        for report in queryset:
            report.mark_as_reviewed(
                moderator=request.user,
                action_taken='WARNING',
                notes='Warning sent to escort'
            )
        
        self.message_user(
            request,
            f'⚠️ Warning sent for {queryset.count()} report(s)',
            messages.WARNING
        )
    send_warning_to_escort.short_description = "⚠️ Send Warning"
    
    def suspend_profile(self, request, queryset):
        """Suspendre le profil"""
        for report in queryset:
            report.suspend_profile(
                moderator=request.user,
                reason=f"Multiple reports: {report.get_reason_display()}"
            )
        
        self.message_user(
            request,
            f'🔒 {queryset.count()} profile(s) suspended',
            messages.WARNING
        )
    suspend_profile.short_description = "🔒 Suspend Profile"
    
    def ban_account(self, request, queryset):
        """Bannir le compte (par défaut 30 jours, permanent si critique)"""
        # ✅ FIX: Limiter à 10 bans max à la fois
        count = queryset.count()
        if count > 10:
            self.message_user(
                request,
                '⚠️ Maximum 10 accounts can be banned at once. Please select fewer reports.',
                messages.ERROR
            )
            return
        
        for report in queryset:
            # Déterminer la durée du ban selon la raison
            duration_days = None  # Permanent par défaut
            
            # Bans temporaires (30 jours) pour raisons moins graves
            if report.reason in ['FAKE_LOCATION', 'INAPPROPRIATE_CONTENT', 'SPAM']:
                duration_days = 30
            # Bans moyens (90 jours) pour raisons graves
            elif report.reason in ['FAKE_PHOTOS', 'STOLEN_CONTENT', 'HARASSMENT']:
                duration_days = 90
            # Ban permanent pour raisons critiques
            elif report.reason in ['UNDERAGE', 'SCAM']:
                duration_days = None  # Permanent
            
            report.ban_account(
                moderator=request.user,
                reason=f"Serious violation: {report.get_reason_display()}",
                duration_days=duration_days
            )
        
        self.message_user(
            request,
            f'🚫 {count} account(s) banned (check duration in notes)',
            messages.ERROR
        )
    ban_account.short_description = "🚫 BAN Account (Smart Duration)"
    
    def unban_account(self, request, queryset):
        """Débannir le compte"""
        for report in queryset:
            if report.reported_profile.is_banned:
                report.unban_account(
                    moderator=request.user,
                    notes="Unbanned by admin action"
                )
        
        self.message_user(
            request,
            f'✅ {queryset.count()} account(s) unbanned',
            messages.SUCCESS
        )
    unban_account.short_description = "✅ Unban Account"
    
    def bulk_resolve(self, request, queryset):
        """Résoudre en masse sans action"""
        for report in queryset:
            report.mark_as_reviewed(
                moderator=request.user,
                action_taken='NONE',
                notes='Resolved in bulk'
            )
        
        self.message_user(
            request,
            f'✅ {queryset.count()} report(s) resolved',
            messages.SUCCESS
        )
    bulk_resolve.short_description = "✅ Resolve (No Action)"

