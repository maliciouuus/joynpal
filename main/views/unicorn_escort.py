"""
Vues Unicorn Escort - Ultra Simple
Intégration avec manage-profiles
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View

from ..models import UnicornEscortProfile

@login_required
def unicorn_manage_profiles(request):
    """
    🦄 Profile Builder - Vue.js Modular System
    Each section saves independently via API
    """
    # Récupérer le profil existant si disponible
    try:
        unicorn_profile = request.user.unicorn_profile
        profile_id = unicorn_profile.id
    except UnicornEscortProfile.DoesNotExist:
        unicorn_profile = None
        profile_id = None
    
    context = {
        'unicorn_profile': unicorn_profile,
        'profile_id': profile_id,
    }
    
    return render(request, 'unicorn/base/unicorn_base.html', context)

@login_required
@require_http_methods(["POST"])
def unicorn_save_profile(request):
    """
    🦄 Sauvegarde le profil unicorn PARFAIT
    HUMANITY SURVIVAL LEVEL
    """
    # Vérifier si on édite un profil spécifique
    profile_id = request.POST.get('profile_id') or request.GET.get('edit')
    
    if profile_id:
        try:
            unicorn_profile = get_object_or_404(UnicornEscortProfile, id=profile_id, user=request.user)
            form = PerfectUnicornForm(request.POST, request.FILES, instance=unicorn_profile)
            is_editing = True
        except UnicornEscortProfile.DoesNotExist:
            messages.error(request, '❌ Profile not found or you do not have permission to edit it.')
            return redirect('main:manage_profiles')
    else:
        try:
            unicorn_profile = request.user.unicorn_profile
            form = PerfectUnicornForm(request.POST, request.FILES, instance=unicorn_profile)
            is_editing = True
        except UnicornEscortProfile.DoesNotExist:
            unicorn_profile = None
            form = PerfectUnicornForm(request.POST, request.FILES)
            is_editing = False
    
    if form.is_valid():
        if not is_editing:
            # Créer un nouveau profil
            unicorn_profile = form.save(commit=False)
            unicorn_profile.user = request.user
            unicorn_profile.save()
            messages.success(request, '🦄 Perfect profile created! Humanity is saved! ✨')
        else:
            # Mettre à jour le profil existant
            form.save()
            messages.success(request, '🦄 Perfect profile updated! You are amazing! 🌟')
        
        # Rediriger vers la page de gestion
        return redirect('main:manage_profiles')
    else:
        messages.error(request, '❌ Please fix the errors below. Humanity depends on it!')
    
    context = {
        'unicorn_profile': unicorn_profile,
        'form': form,
        'is_editing': is_editing,
        'page_title': '🦄 Perfect Escort Profile',
        'page_subtitle': 'Humanity depends on your perfection! ✨'
    }
    
    return render(request, 'unicorn/base/unicorn_base.html', context)

@login_required
def unicorn_activate_profile(request):
    """
    🦄 Active le profil (le rend visible)
    """
    try:
        unicorn_profile = request.user.unicorn_profile
        if unicorn_profile.is_complete:
            unicorn_profile.activate_profile()
            messages.success(request, '🚀 Your profile is now active and visible!')
        else:
            messages.error(request, '❌ Please complete your profile first.')
    except UnicornEscortProfile.DoesNotExist:
        messages.error(request, '❌ Profile not found.')
    
    return redirect('main:unicorn_manage_profiles')

@login_required
def unicorn_profile_status(request):
    """
    🦄 API pour le statut du profil (AJAX)
    """
    try:
        unicorn_profile = request.user.unicorn_profile
        data = unicorn_profile.get_dashboard_data()
        return JsonResponse({'success': True, 'data': data})
    except UnicornEscortProfile.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Profile not found'})

@login_required
def unicorn_delete_profile(request, profile_id):
    """
    🦄 Supprime un profil unicorn
    HUMANITY SURVIVAL LEVEL
    """
    try:
        user_profile = request.user.user_profile
        
        # Vérifier les permissions selon le type de compte
        if user_profile.account_type == "agency":
            # Pour les agences, vérifier que le profil appartient à l'agence
            from ..models import AgencyProfile
            try:
                agency_profile = AgencyProfile.objects.get(user_profile=user_profile)
                unicorn_profile = get_object_or_404(UnicornEscortProfile, id=profile_id, agency=agency_profile)
            except AgencyProfile.DoesNotExist:
                messages.error(request, '❌ Agency profile not found.')
                return redirect('main:manage_profiles')
        else:
            # Pour les escorts individuels, vérifier que le profil appartient à l'utilisateur
            unicorn_profile = get_object_or_404(UnicornEscortProfile, id=profile_id, user=request.user)
        
        profile_name = unicorn_profile.escort_name or 'Unnamed Profile'
        
        # ✅ FIX: Demander confirmation avant suppression
        confirm_delete = request.method == 'POST' and request.POST.get('confirm_delete') == 'yes'
        
        if not confirm_delete:
            # Afficher page de confirmation
            return render(request, 'unicorn/confirm_delete_profile.html', {
                'profile': unicorn_profile,
                'profile_name': profile_name,
                'media_count': unicorn_profile.media_files.count() if hasattr(unicorn_profile, 'media_files') else 0,
                'review_count': unicorn_profile.reviews.count() if hasattr(unicorn_profile, 'reviews') else 0,
            })
        
        # ✅ Soft delete - Les données restent 30 jours
        try:
            unicorn_profile.soft_delete(user=request.user)
            
            messages.success(
                request, 
                f'✅ Profile "{profile_name}" has been deleted. '
                f'You can restore it within 30 days by contacting support.'
            )
        except Exception as e:
            messages.error(request, f'❌ Error deleting profile: {str(e)}')
        
        return redirect('main:manage_profiles')
        
    except UnicornEscortProfile.DoesNotExist:
        messages.error(request, '❌ Profile not found or you do not have permission to delete it.')
        return redirect('main:manage_profiles')
    except Exception as e:
        messages.error(request, f'❌ Error deleting profile: {str(e)}')
        return redirect('main:manage_profiles')

@method_decorator([login_required, csrf_exempt], name='dispatch')
class UnicornAPIView(View):
    """
    🦄 API pour les opérations AJAX
    """
    
    def get(self, request):
        """GET: Récupérer les données du profil"""
        try:
            unicorn_profile = request.user.unicorn_profile
            data = unicorn_profile.get_dashboard_data()
            return JsonResponse({'success': True, 'data': data})
        except UnicornEscortProfile.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Profile not found'})
    
    def post(self, request):
        """POST: Sauvegarder les données du profil"""
        try:
            unicorn_profile = request.user.unicorn_profile
            form = UnicornEscortForm(request.POST, request.FILES, instance=unicorn_profile)
            
            if form.is_valid():
                form.save()
                data = unicorn_profile.get_dashboard_data()
                return JsonResponse({
                    'success': True, 
                    'message': 'Profile saved successfully!',
                    'data': data
                })
            else:
                return JsonResponse({
                    'success': False, 
                    'message': 'Validation errors',
                    'errors': form.errors
                })
        except UnicornEscortProfile.DoesNotExist:
            # Créer un nouveau profil
            form = UnicornEscortForm(request.POST, request.FILES)
            if form.is_valid():
                unicorn_profile = form.save(commit=False)
                unicorn_profile.user = request.user
                unicorn_profile.save()
                data = unicorn_profile.get_dashboard_data()
                return JsonResponse({
                    'success': True, 
                    'message': 'Profile created successfully!',
                    'data': data
                })
            else:
                return JsonResponse({
                    'success': False, 
                    'message': 'Validation errors',
                    'errors': form.errors
                })

def unicorn_quick_signup(request):
    """
    🦄 Inscription rapide (pour les nouveaux utilisateurs)
    """
    if request.method == 'POST':
        form = UnicornQuickSignupForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            messages.success(request, '🦄 Welcome! Your profile has been created.')
            return redirect('main:unicorn_manage_profiles')
    else:
        form = UnicornQuickSignupForm()
    
    context = {
        'form': form,
        'page_title': '🦄 Quick Signup',
        'page_subtitle': 'Create your account in 2 minutes!'
    }
    
    return render(request, 'account/unicorn_signup.html', context)
