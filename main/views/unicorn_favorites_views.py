"""
Vues pour la gestion des favoris Unicorn
"""
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from ..models import UnicornEscortProfile, UnicornFavorite


@login_required
@require_POST
def toggle_favorite(request, slug):
    """
    Ajouter ou retirer un profil des favoris
    Uniquement pour les membres (pas escorts/agencies)
    """
    profile = get_object_or_404(UnicornEscortProfile, slug=slug)
    
    # Vérifier que c'est un membre
    try:
        user_profile = request.user.user_profile
        if user_profile.account_type != 'member':
            messages.error(request, "Only members can add favorites.")
            return redirect('main:unicorn_escort_detail', slug=slug)
    except:
        messages.error(request, "Profile not found.")
        return redirect('main:unicorn_escort_detail', slug=slug)
    
    # Vérifier si déjà en favoris
    favorite = UnicornFavorite.objects.filter(user=request.user, profile=profile).first()
    
    if favorite:
        # Retirer des favoris
        favorite.delete()
        is_favorite = False
        message = f"{profile.escort_name} removed from favorites"
    else:
        # Ajouter aux favoris
        UnicornFavorite.objects.create(user=request.user, profile=profile)
        is_favorite = True
        message = f"{profile.escort_name} added to favorites"
    
    # Si requête AJAX, retourner JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'is_favorite': is_favorite,
            'message': message
        })
    
    # Sinon, message et redirect
    messages.success(request, message)
    return redirect('main:unicorn_escort_detail', slug=slug)


@login_required
def list_favorites(request):
    """
    Liste des profils favoris de l'utilisateur
    """
    from django.core.paginator import Paginator
    
    favorites = UnicornFavorite.objects.filter(
        user=request.user
    ).select_related(
        'profile',
        'profile__location',
        'profile__location__city',
        'profile__location__country',
        'profile__subscription'
    ).prefetch_related(
        'profile__media_files'
    ).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(favorites, 24)
    page_number = request.GET.get('page')
    favorites_page = paginator.get_page(page_number)
    
    from django.shortcuts import render
    return render(request, 'private_area/member_favorites.html', {
        'favorites': favorites_page,
        'page_obj': favorites_page,
        'total_favorites': favorites.count(),
    })


@login_required
@require_POST
def clear_all_favorites(request):
    """
    Supprimer tous les favoris de l'utilisateur
    """
    count = UnicornFavorite.objects.filter(user=request.user).count()
    UnicornFavorite.objects.filter(user=request.user).delete()
    
    messages.success(request, f"{count} favorite(s) removed")
    return redirect('main:unicorn_favorites_list')

