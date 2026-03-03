from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.db.models import Q
from django.utils import timezone

from main.models import (
    UserProfile,
    # EscortProfile,  # ⚠️ N'existe plus - Utiliser UnicornEscortProfile
    AgencyProfile,
    MemberProfile,
    AffiliateConversion,
)
from main.forms import AgencyProfileForm, AgencyProfileFormSimplified
from main.services.supabase_s3_optimized import get_supabase_s3_optimized
from main.services.agency_storage import AgencyStorageService

import logging
import traceback

logger = logging.getLogger(__name__)

@login_required
def private_area(request):
    """Vue principale du dashboard qui redirige selon le type de compte"""
    # Vérification de sécurité pour éviter l'erreur AnonymousUser
    if not request.user.is_authenticated:
        messages.error(request, "Vous devez être connecté pour accéder à cette page.")
        return redirect("account_login")
        
    try:
        # Utiliser get_or_create pour éviter les doublons
        user_profile, created = UserProfile.objects.get_or_create(
            user=request.user,
            defaults={
                'account_type': 'member',
                'created_at': timezone.now(),
                'updated_at': timezone.now()
            }
        )
        
        # Logs de debug
        logger.info(f"User: {request.user.username}")
        logger.info(f"Account type: {user_profile.account_type}")
        logger.info(f"Created: {created}")
        
        if created:
            messages.success(request, f"Bienvenue {request.user.username} ! Votre profil a été créé.")
    except Exception as e:
        logger.error(f"Erreur lors de la création/récupération du UserProfile pour {request.user.username}: {e}")
        messages.error(request, "Une erreur est survenue lors de l'accès à votre profil.")
        return redirect("account_login")
    
    # Logs de debug pour la redirection
    logger.info(f"Redirecting to dashboard for account type: {user_profile.account_type}")
    
    if user_profile.account_type == "member":
        logger.info("Rendering member dashboard")
        return render(request, "private_area/member_dashboard.html")
    elif user_profile.account_type == "escort":
        logger.info("Rendering escort dashboard")
        return render(request, "private_area/escort_dashboard.html")
    elif user_profile.account_type == "agency":
        logger.info("Rendering agency dashboard")
        return render(request, "private_area/agency_dashboard.html")
    else:
        logger.warning(f"Unknown account type: {user_profile.account_type}")
        return render(request, "private_area/dashboard.html")

@login_required
def user_settings(request):
    """Vue des paramètres utilisateur"""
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
            # SÉCURITÉ: Empêcher la modification du username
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
                return JsonResponse({"success": False, "message": "Please type DELETE to confirm account deletion."})
            else:
                # Supprimer le compte et toutes les données associées
                try:
                    # ⚠️ EscortProfile n'existe plus - UnicornEscortProfile est géré séparément
                    # Supprimer les profils membre/agence
                    if hasattr(request.user, "userprofile"):
                        MemberProfile.objects.filter(user_profile=request.user.userprofile).delete()
                        AgencyProfile.objects.filter(user_profile=request.user.userprofile).delete()
                    
                    # Supprimer les conversions d'affiliation
                    AffiliateConversion.objects.filter(user=request.user).delete()
                    
                    # Supprimer les avis (UnicornReview)
                    from main.models.unicorn.reviews import UnicornReview
                    UnicornReview.objects.filter(reviewer=request.user.userprofile).delete()
                    
                    # Supprimer le profil utilisateur
                    if hasattr(request.user, "userprofile"):
                        request.user.userprofile.delete()
                    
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
            
    return render(request, "private_area/settings.html")

@login_required
def agency_profile(request):
    """Vue de gestion du profil d'agence"""
    print("DEBUG: Fonction agency_profile appelée")
    print("DEBUG: Utilisateur:", request.user.username)
    
    user_profile = get_object_or_404(UserProfile, user=request.user)
    print("DEBUG: Type de compte:", user_profile.account_type)
    
    if user_profile.account_type != "agency":
        print("DEBUG: Redirection - pas une agence")
        return redirect("main:private_area")
    
    try:
        agency_profile = AgencyProfile.objects.get(user_profile=user_profile)
        print("DEBUG: Profil agence existant trouvé")
    except AgencyProfile.DoesNotExist:
        agency_profile = AgencyProfile(user_profile=user_profile)
        print("DEBUG: Nouveau profil agence créé")
    
    if request.method == "POST":
        print("DEBUG: Formulaire soumis")
        print("DEBUG: POST data:", request.POST)
        print("DEBUG: FILES data:", request.FILES)
        
        # Créer une copie des données POST pour modification
        post_data = request.POST.copy()
        
        # Le numéro de téléphone est maintenant géré directement par PhoneNumberField
        # Plus besoin de combiner indicatif + numéro
        phone_number = request.POST.get("phone_number", "")
        if phone_number:
            print("DEBUG: Numéro de téléphone reçu:", phone_number)

        # Utiliser le formulaire simplifié (sans champ photo et sans indicatif redondant)
        form = AgencyProfileFormSimplified(post_data, instance=agency_profile)
        print("DEBUG: Utilisation du formulaire AgencyProfileFormSimplified")
        print("DEBUG: Champs du formulaire:", list(form.fields.keys()))
        
        if form.is_valid():
            print("DEBUG: Formulaire valide")
            
            # Sauvegarder les données du formulaire sans commit
            agency_profile = form.save(commit=False)

            # 🚀 Upload vers Supabase Storage pour les photos d'agence (après validation du formulaire)
            new_photo_url = None
            if request.FILES.get("photo"):
                print("DEBUG: Photo reçue, upload vers Supabase...")
                agency_storage = AgencyStorageService()
                
                # Vérifier que le bucket existe
                if not agency_storage.check_bucket_exists():
                    print("DEBUG: Bucket agency-photos n'existe pas!")
                    messages.error(request, "Bucket agency-photos not found. Please create it in Supabase Storage.")
                else:
                    # Upload vers Supabase
                    upload_result = agency_storage.upload_agency_photo(
                        request.FILES["photo"],
                        agency_profile.id or 0,  # ID temporaire si nouveau profil
                        request.FILES["photo"].name
                    )

                    if upload_result["success"]:
                        new_photo_url = upload_result["url"]
                        agency_profile.photo = new_photo_url
                        print("DEBUG: Nouvelle photo uploadée vers Supabase:", new_photo_url)
                    else:
                        print("DEBUG: Erreur upload Supabase:", upload_result["error"])
                        messages.error(request, f"Error during photo upload: {upload_result['error']}")
                    
            # Si pas de nouvelle photo, conserver l'ancienne URL Supabase
            elif hasattr(form.instance, "photo") and form.instance.photo:
                agency_profile.photo = form.instance.photo
                print("DEBUG: Conservation de l'ancienne photo:", form.instance.photo)
                
            # Gérer les données croppées si elles existent
            cropped_photo_data = request.POST.get("cropped_photo_data")
            if cropped_photo_data and cropped_photo_data.startswith("data:image"):
                print("DEBUG: Données croppées détectées")
                # Les données croppées sont déjà dans request.FILES["photo"]
                # grâce au JavaScript qui convertit le blob en fichier
            
            # Les champs messageries sont maintenant gérés automatiquement par le formulaire
            # Plus besoin de les traiter manuellement
            
            # ✅ Auto-approbation et vérification si le profil est complet
            # Vérifier si le profil est complet (nom, description, téléphone au minimum)
            if agency_profile.agency_name and agency_profile.description and agency_profile.phone_number:
                # Si c'est un nouveau profil ou si le statut est encore en attente
                if not agency_profile.pk or agency_profile.status == 'pending_approval':
                    agency_profile.status = 'approved'
                    agency_profile.is_verified = True
                    from django.utils import timezone
                    agency_profile.approved_at = timezone.now()
                    print("DEBUG: Profil approuvé et vérifié automatiquement")
            
            agency_profile.save()
            print("DEBUG: Profil sauvegardé avec succès")
            print("DEBUG: ID du profil:", agency_profile.id)
            print("DEBUG: URL photo finale:", agency_profile.photo)
            print("DEBUG: Status:", agency_profile.status)
            print("DEBUG: is_verified:", agency_profile.is_verified)
            
            # Message de succès plus spécifique
            if request.FILES.get("photo"):
                messages.success(request, "Agency profile updated successfully! Your photo has been saved.")
            else:
                messages.success(request, "Agency profile updated successfully!")
            
            # Rediriger vers la même page pour voir les changements
            return redirect("main:agency_profile")
        else:
            print("DEBUG: Erreurs de formulaire:", form.errors)
            messages.error(request, "Form error. Please correct the errors.")
    else:
        form = AgencyProfileFormSimplified(instance=agency_profile)
    
    return render(request, "private_area/agency_profile_new.html", {
        "form": form,
        "agency_profile": agency_profile,
        "current_language": getattr(request, 'LANGUAGE_CODE', 'en')
    }) 