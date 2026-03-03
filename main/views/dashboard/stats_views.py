from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta

from main.models import AgencyProfile, UserProfile, MemberProfile
from main.models import UnicornEscortProfile
from main.models.unicorn.favorites import UnicornFavorite

@login_required
def my_stats(request):
    """Page des statistiques de favoris pour escorts et agences"""
    try:
        user_profile = request.user.user_profile
    except UserProfile.DoesNotExist:
        user_profile = UserProfile.objects.create(
            user=request.user,
            account_type='member'
        )
    
    # Vérifier que l'utilisateur est escort ou agency
    if user_profile.account_type not in ["escort", "agency"]:
        messages.error(request, "Access denied. This page is for escorts and agencies only.")
        return redirect("main:private_area")
    
    # Période pour les statistiques
    now = timezone.now()
    last_week = now - timedelta(days=7)
    last_month = now - timedelta(days=30)

    if user_profile.account_type == "escort":
        try:
            unicorn_profile = UnicornEscortProfile.objects.get(user=request.user)
            
            # Compter les favoris Unicorn
            total_favorites = UnicornFavorite.objects.filter(profile=unicorn_profile).count()
            
            # Favoris cette semaine
            weekly_favorites = UnicornFavorite.objects.filter(
                profile=unicorn_profile,
                created_at__gte=last_week
            ).count()
            
            # Favoris ce mois
            monthly_favorites = UnicornFavorite.objects.filter(
                profile=unicorn_profile,
                created_at__gte=last_month
            ).count()
            
            context = {
                "user_profile": user_profile,
                "total_favorites": total_favorites,
                "weekly_favorites": weekly_favorites,
                "monthly_favorites": monthly_favorites,
                "escort_name": unicorn_profile.escort_name,
                "is_escort": True
            }
            
        except UnicornEscortProfile.DoesNotExist:
            messages.error(request, "Escort profile not found.")
            return redirect("main:private_area")
            
    else:  # agency
        try:
            agency_profile = AgencyProfile.objects.get(user_profile=user_profile)
            
            # Récupérer les profils Unicorn de l'agence
            agency_profiles = UnicornEscortProfile.objects.filter(agency=agency_profile)
            
            # Récupérer les escorts de l'agence avec leurs statistiques
            escorts_data = []
            for profile in agency_profiles:
                total_favs = UnicornFavorite.objects.filter(profile=profile).count()
                weekly_favs = UnicornFavorite.objects.filter(
                    profile=profile,
                    created_at__gte=last_week
                ).count()
                monthly_favs = UnicornFavorite.objects.filter(
                    profile=profile,
                    created_at__gte=last_month
                ).count()
                
                escorts_data.append({
                    "name": profile.escort_name,
                    "total_favorites": total_favs,
                    "weekly_favorites": weekly_favs,
                    "monthly_favorites": monthly_favs,
                    "id": profile.id
                })
            
            # Trier par nombre total de favoris
            escorts_data = sorted(escorts_data, key=lambda x: x["total_favorites"], reverse=True)
            
            # Calculer les totaux pour l'agence
            agency_total_favorites = sum(e["total_favorites"] for e in escorts_data)
            agency_weekly_favorites = sum(e["weekly_favorites"] for e in escorts_data)
            agency_monthly_favorites = sum(e["monthly_favorites"] for e in escorts_data)
            
            context = {
                "user_profile": user_profile,
                "escorts_data": escorts_data,
                "agency_total_favorites": agency_total_favorites,
                "agency_weekly_favorites": agency_weekly_favorites,
                "agency_monthly_favorites": agency_monthly_favorites,
                "is_escort": False
            }
            
        except AgencyProfile.DoesNotExist:
            messages.error(request, "Agency profile not found.")
            return redirect("main:private_area")
    
    return render(request, "private_area/my_stats.html", context) 