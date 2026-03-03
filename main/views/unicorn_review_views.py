"""
Vues pour la gestion des reviews Unicorn
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from ..models import UnicornEscortProfile, UnicornReview


@login_required
@require_POST
def submit_review(request, slug):
    """
    Soumission d'un avis pour un profil Unicorn
    Uniquement pour les membres (pas escorts/agencies)
    """
    profile = get_object_or_404(UnicornEscortProfile, slug=slug)
    
    # Vérifier que c'est un membre
    try:
        user_profile = request.user.user_profile
        if user_profile.account_type != 'member':
            messages.error(request, "Only members can leave reviews.")
            return redirect('main:unicorn_escort_detail', slug=slug)
    except:
        messages.error(request, "Profile not found.")
        return redirect('main:unicorn_escort_detail', slug=slug)
    
    # Vérifier que l'utilisateur n'a pas déjà laissé un avis
    if UnicornReview.objects.filter(profile=profile, reviewer=request.user).exists():
        messages.error(request, "You have already reviewed this profile.")
        return redirect('main:unicorn_escort_detail', slug=slug)
    
    # Récupérer les données du formulaire
    rating = request.POST.get('rating')
    comment = request.POST.get('comment')
    
    # Validation
    if not rating or not comment:
        messages.error(request, "Please provide both a rating and a comment.")
        return redirect('main:unicorn_escort_detail', slug=slug)
    
    try:
        rating = int(rating)
        if rating < 1 or rating > 5:
            raise ValueError("Rating must be between 1 and 5")
    except (ValueError, TypeError):
        messages.error(request, "Invalid rating value.")
        return redirect('main:unicorn_escort_detail', slug=slug)
    
    # Créer l'avis
    review = UnicornReview.objects.create(
        profile=profile,
        reviewer=request.user,
        rating=rating,
        comment=comment,
        is_verified=False,  # Nécessite modération
        is_hidden=False
    )
    
    messages.success(request, "Your review has been submitted and is pending moderation. Thank you!")
    return redirect('main:unicorn_escort_detail', slug=slug)


@login_required
@require_POST
def edit_review(request, review_id):
    """
    Modification d'un avis (dans les 24h)
    """
    review = get_object_or_404(UnicornReview, id=review_id, reviewer=request.user)
    
    # Vérifier que l'avis peut encore être modifié
    if not review.can_be_edited():
        messages.error(request, "This review can no longer be edited (24h limit exceeded).")
        return redirect('main:unicorn_escort_detail', slug=review.profile.slug)
    
    # Récupérer les données
    rating = request.POST.get('rating')
    comment = request.POST.get('comment')
    
    # Validation
    if rating:
        try:
            rating = int(rating)
            if rating < 1 or rating > 5:
                raise ValueError("Rating must be between 1 and 5")
            review.rating = rating
        except (ValueError, TypeError):
            messages.error(request, "Invalid rating value.")
            return redirect('main:unicorn_escort_detail', slug=review.profile.slug)
    
    if comment:
        review.comment = comment
    
    review.save()
    messages.success(request, "Your review has been updated.")
    return redirect('main:unicorn_escort_detail', slug=review.profile.slug)


@login_required
@require_POST
def delete_review(request, review_id):
    """
    Suppression d'un avis (dans les 24h)
    """
    review = get_object_or_404(UnicornReview, id=review_id, reviewer=request.user)
    
    # Vérifier que l'avis peut encore être modifié
    if not review.can_be_edited():
        messages.error(request, "This review can no longer be deleted (24h limit exceeded).")
        return redirect('main:unicorn_escort_detail', slug=review.profile.slug)
    
    profile_slug = review.profile.slug
    review.delete()
    
    messages.success(request, "Your review has been deleted.")
    return redirect('main:unicorn_escort_detail', slug=profile_slug)

