from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from main.models import UserProfile, UnicornEscortProfile, AgencyProfile
from main.models.unicorn.reviews import UnicornReview

@login_required
def comments(request):
    """Page de gestion des commentaires pour escorts et agencies"""
    
    # Récupérer les paramètres de filtre
    filter_type = request.GET.get("filter", "all")  # all, positive, negative
    selected_profile_id = request.GET.get("profile")
    
    # Initialiser les variables
    reviews = UnicornReview.objects.none()
    account_type = None
    agency_profiles = []
    
    # Vérifier si l'utilisateur a un UnicornEscortProfile (escort)
    try:
        unicorn_profile = UnicornEscortProfile.objects.get(user=request.user)
        account_type = "escort"
        # Pour les escorts : récupérer leurs propres commentaires
        reviews = UnicornReview.objects.select_related("reviewer", "profile").filter(
            profile=unicorn_profile,
            is_hidden=False
        )
        
    except UnicornEscortProfile.DoesNotExist:
        # Vérifier si c'est une agence
        try:
            user_profile = request.user.user_profile
            if user_profile.account_type == "agency":
                account_type = "agency"
                agency_profile = AgencyProfile.objects.get(user_profile=user_profile)
                
                # Récupérer tous les profils de l'agence
                agency_profiles = UnicornEscortProfile.objects.filter(agency=agency_profile)
                
                # Filtrer par profil si spécifié
                if selected_profile_id:
                    try:
                        selected_profile = agency_profiles.get(id=selected_profile_id)
                        reviews = UnicornReview.objects.select_related("reviewer", "profile").filter(
                            profile=selected_profile,
                            is_hidden=False
                        )
                    except UnicornEscortProfile.DoesNotExist:
                        reviews = UnicornReview.objects.none()
                else:
                    # Tous les commentaires de tous les profils de l'agence
                    reviews = UnicornReview.objects.select_related("reviewer", "profile").filter(
                        profile__in=agency_profiles,
                        is_hidden=False
                    )
            else:
                messages.error(request, "Access denied. This page is for escorts and agencies only.")
                return redirect("main:private_area")
        except Exception as e:
            messages.error(request, "Access denied. This page is for escorts and agencies only.")
            return redirect("main:private_area")
    
    # Appliquer le filtre de type de commentaire
    if filter_type == "positive":
        reviews = reviews.filter(rating__gte=4)
    elif filter_type == "negative":
        reviews = reviews.filter(rating__lte=2)
    
    # Trier par date
    reviews = reviews.order_by("-created_at")
    
    # Calculer les statistiques
    total_comments = reviews.count()
    positive_comments = reviews.filter(rating__gte=4).count()
    negative_comments = reviews.filter(rating__lte=2).count()
    
    # Formater les commentaires pour le template
    comments_list = []
    for review in reviews:
        comment_data = {
            "user_name": review.reviewer.username if review.reviewer else "Anonymous",
            "content": review.comment,
            "rating": review.rating,
            "date": review.created_at.strftime("%d/%m/%Y"),
            "response": None  # Pas de réponse pour l'instant
        }
        
        # Ajouter le nom du profil pour les agences
        if account_type == "agency":
            comment_data["profile_name"] = review.profile.escort_name
        
        comments_list.append(comment_data)
    
    # Pagination - 10 commentaires par page
    paginator = Paginator(comments_list, 10)
    page = request.GET.get("page", 1)
    try:
        comments_page = paginator.page(page)
    except:
        comments_page = paginator.page(1)
    
    context = {
        "comments": comments_page,
        "page_obj": comments_page,  # Pour la pagination
        "total_comments": total_comments,
        "positive_comments": positive_comments,
        "negative_comments": negative_comments,
        "current_filter": filter_type,  # Pour marquer le filtre actif
        "account_type": account_type,
    }

    # Ajouter les données spécifiques aux agences
    if account_type == "agency":
        context.update({
            "agency_profiles": agency_profiles,
            "selected_profile_id": int(selected_profile_id) if selected_profile_id and selected_profile_id.isdigit() else None
        })
    
    return render(request, "private_area/comments.html", context)
