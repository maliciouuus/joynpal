"""
🚨 Report Views - Système de signalement
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.utils.translation import gettext as _

from main.models import UnicornEscortProfile, ProfileReport
from main.forms.report import ProfileReportForm
import logging

logger = logging.getLogger(__name__)


def get_client_ip(request):
    """Récupère l'adresse IP du client"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


@login_required
@require_http_methods(["GET", "POST"])
def report_profile(request, profile_slug):
    """
    🚨 Signaler un profil suspect
    Accessible uniquement aux MEMBRES (account_type='member')
    Les escorts et agencies ne peuvent pas reporter
    """
    profile = get_object_or_404(
        UnicornEscortProfile,
        slug=profile_slug
    )
    
    # Vérifier que l'utilisateur est un MEMBRE (pas escort ou agency)
    try:
        user_profile = request.user.userprofile
        if user_profile.account_type != 'member':
            messages.error(
                request,
                _("Only members can report profiles. Escorts and agencies cannot report other profiles.")
            )
            return redirect('main:unicorn_escort_detail', slug=profile.slug)
    except AttributeError:
        # Pas de UserProfile → pas autorisé
        messages.error(request, _("You must be a member to report profiles."))
        return redirect('main:unicorn_escort_detail', slug=profile.slug)
    
    if request.method == 'POST':
        form = ProfileReportForm(request.POST)
        
        if form.is_valid():
            report = form.save(commit=False)
            report.reported_profile = profile
            
            # Attacher l'utilisateur connecté (obligatoire)
            report.reported_by = request.user
            
            # Enregistrer l'IP
            report.reporter_ip = get_client_ip(request)
            
            report.save()
            
            # Calculer la priorité en fonction du nombre de signalements
            report.calculate_priority()
            
            logger.info(
                f"🚨 New report #{report.id} for profile {profile.escort_name} "
                f"by {report.get_reporter_name()}"
            )
            
            messages.success(
                request,
                _("Thank you for your report. Our moderation team will review it shortly.")
            )
            
            # Si AJAX, retourner JSON
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': _('Report submitted successfully')
                })
            
            return redirect('main:unicorn_escort_detail', slug=profile.slug)
        
        else:
            # Erreurs de validation
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'errors': form.errors
                }, status=400)
    
    else:
        form = ProfileReportForm()
    
    context = {
        'profile': profile,
        'form': form,
    }
    
    return render(request, 'main/reports/report_profile.html', context)


@login_required
@require_http_methods(["GET"])
def my_reports(request):
    """
    📋 Mes signalements
    Liste des signalements soumis par l'utilisateur connecté
    """
    reports = ProfileReport.objects.filter(
        reported_by=request.user
    ).select_related('reported_profile').order_by('-created_at')
    
    context = {
        'reports': reports,
    }
    
    return render(request, 'main/reports/my_reports.html', context)


@require_http_methods(["GET"])
def report_status(request, report_id):
    """
    🔍 Vérifier le statut d'un signalement
    Accessible via un code unique
    """
    report = get_object_or_404(ProfileReport, id=report_id)
    
    # Vérifier que l'utilisateur a le droit de voir ce report
    if request.user.is_authenticated:
        if report.reported_by != request.user and not request.user.is_staff:
            messages.error(request, _("You don't have permission to view this report."))
            return redirect('index')
    elif not report.reporter_email:
        messages.error(request, _("This report is not accessible."))
        return redirect('index')
    
    context = {
        'report': report,
    }
    
    return render(request, 'main/reports/report_status.html', context)

