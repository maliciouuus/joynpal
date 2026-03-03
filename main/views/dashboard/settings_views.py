from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from main.models import MemberProfile, AgencyProfile, AffiliateConversion
from main.models import UnicornEscortProfile
from main.models.unicorn.reviews import UnicornReview

User = get_user_model()

@login_required
def settings_view(request):
    """Page des paramètres utilisateur"""
    if request.method == "POST":
        action = request.POST.get("action")
        
        if action == "change_email":
            # Gérer le changement d'email
            new_email = request.POST.get("new_email")
            confirm_email = request.POST.get("confirm_email")
            current_password = request.POST.get("current_password")
            
            if new_email != confirm_email:
                return JsonResponse({"success": False, "message": "Email addresses do not match."})
            elif not request.user.check_password(current_password):
                return JsonResponse({"success": False, "message": "Current password is incorrect."})
            elif User.objects.filter(email=new_email).exclude(id=request.user.id).exists():
                return JsonResponse({"success": False, "message": "This email is already in use."})
            else:
                request.user.email = new_email
                request.user.save()
                return JsonResponse({"success": True, "message": "Email changed successfully!"})
                
        elif action == "update_profile":
            # Gérer la mise à jour du profil
            return JsonResponse({"success": False, "message": "Username modification is not allowed for security reasons."})
            
        elif action == "delete_account":
            # Gérer la suppression de compte
            current_password = request.POST.get("current_password")
            confirm_delete = request.POST.get("confirm_delete")
            
            if not current_password:
                return JsonResponse({"success": False, "message": "Current password is required."})
            elif not request.user.check_password(current_password):
                return JsonResponse({"success": False, "message": "Current password is incorrect."})
            elif confirm_delete != "DELETE":
                return JsonResponse({"success": False, "message": "Please type 'DELETE' to confirm account deletion."})
            else:
                # Supprimer le compte et toutes les données associées
                try:
                    # Récupérer le profil utilisateur
                    user_profile = getattr(request.user, 'user_profile', None)
                    
                    if user_profile:
                        # Supprimer les profils Unicorn associés
                        UnicornEscortProfile.objects.filter(user=request.user).delete()
                        
                        # Supprimer les profils membre/agence
                        MemberProfile.objects.filter(user_profile=user_profile).delete()
                        AgencyProfile.objects.filter(user_profile=user_profile).delete()
                    
                    # Supprimer les conversions d'affiliation
                    AffiliateConversion.objects.filter(user=request.user).delete()
                    
                    # Supprimer les avis Unicorn
                    UnicornReview.objects.filter(reviewer=request.user).delete()
                    
                    # Supprimer le profil utilisateur (cela supprimera aussi les objets liés via CASCADE)
                    if user_profile:
                        user_profile.delete()
                    
                    # Supprimer l'utilisateur
                    username = request.user.username
                    request.user.delete()
                    
                    return JsonResponse({
                        "success": True, 
                        "message": "Account deleted successfully.",
                        "redirect": "/"
                    })
                except Exception as e:
                    return JsonResponse({"success": False, "message": f"Error deleting account: {str(e)}"})
    
    user_profile = request.user.user_profile
    
    context = {
        'user_profile': user_profile,
        'account_type': user_profile.account_type,
    }
    
    return render(request, "private_area/settings.html", context)