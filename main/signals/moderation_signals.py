"""
🛡️ Moderation Signals - SYSTÈME SIMPLIFIÉ pour grosses agences
Met le profil en PENDING quand modifié, SANS EMAIL (email seulement à l'approval)
"""
from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from main.models import UnicornEscortProfile, UnicornMedia
import logging

logger = logging.getLogger(__name__)


@receiver(pre_save, sender=UnicornEscortProfile)
def detect_profile_changes(sender, instance, **kwargs):
    """
    🔍 Détecte TOUTE modification du profil et le met en PENDING
    PAS D'EMAIL ENVOYÉ (pour éviter spam avec grosses agences)
    """
    # ✅ SKIP CONDITIONS (important pour éviter boucles infinies)
    
    # Skip si flag _admin_action présent (admin en train d'approuver/rejeter)
    if hasattr(instance, '_admin_action'):
        return
    
    # Skip si c'est une nouvelle création (pas encore de pk)
    if not instance.pk:
        return
    
    # ✅ DÉTECTION MODIFICATION
    try:
        # Récupérer l'ancien profil depuis la DB
        old_profile = UnicornEscortProfile.objects.get(pk=instance.pk)
        
        print(f"🔍 [SIGNAL] Profile {instance.pk}: old_status={old_profile.moderation_status}, new_status={instance.moderation_status}")
        
        # ✅ Si le profil est PENDING ou SUSPENDED, on ne fait rien (déjà en attente ou suspendu par admin)
        if old_profile.moderation_status in ['PENDING_MODERATION', 'SUSPENDED']:
            print(f"   ⏭️ Skipping (already PENDING or SUSPENDED)")
            return
        
        # ✅ CHAMPS À SURVEILLER (champs importants qui nécessitent modération)
        watched_fields = [
            'escort_name', 'age', 'gender', 'ethnicity', 'nationality',
            'about_me', 'height', 'weight', 'bust_size', 'hair_color', 'eye_color'
        ]
        
        # Vérifier si un champ a changé
        has_changed = False
        for field in watched_fields:
            old_value = getattr(old_profile, field, None)
            new_value = getattr(instance, field, None)
            
            if old_value != new_value:
                has_changed = True
                print(f"   ✏️ Field '{field}' changed: '{old_value}' → '{new_value}'")
                logger.info(f"🔍 Profile {instance.id}: {field} changed from '{old_value}' to '{new_value}'")
                break
        
        # Si modification détectée → PENDING (SANS EMAIL)
        # ✅ Fonctionne pour ACTIVE et REJECTED
        if has_changed:
            print(f"   ⏳ Moving to PENDING_MODERATION (was {old_profile.moderation_status})")
            logger.info(f"⏳ Profile {instance.id} (was {old_profile.moderation_status}) moved to PENDING_MODERATION")
            instance.moderation_status = 'PENDING_MODERATION'
            instance.last_modified_by_escort_at = timezone.now()
            instance.is_active = False  # Masquer le profil
            # ✅ Effacer la raison de rejet si le profil était REJECTED
            if old_profile.moderation_status == 'REJECTED':
                instance.rejection_reason = ''  # Chaîne vide, pas None
                print(f"   🧹 Rejection reason cleared")
        else:
            print(f"   ℹ️ No changes detected in watched fields")
        
    except UnicornEscortProfile.DoesNotExist:
        # Profile n'existe pas encore, c'est normal
        pass
    except Exception as e:
        # ✅ IMPORTANT: Ne JAMAIS crasher le save()
        logger.error(f"❌ Error in moderation signal: {str(e)}")
        import traceback
        traceback.print_exc()


@receiver(post_save, sender=UnicornMedia)
def detect_media_changes(sender, instance, created, **kwargs):
    """
    📸 Détecte les ajouts de médias → Met profil en PENDING
    PAS D'EMAIL
    """
    # Skip si pas de profil associé
    if not instance.profile:
        return
    
    # Skip si c'est pas une création (modification d'une photo existante)
    if not created:
        return
    
    # ✅ Si le profil était ACTIVE ou REJECTED → PENDING (SANS EMAIL)
    if instance.profile.moderation_status in ['ACTIVE', 'REJECTED']:
        logger.info(f"📸 Media added to profile {instance.profile.id} (was {instance.profile.moderation_status}), moving to PENDING")
        instance.profile.moderation_status = 'PENDING_MODERATION'
        instance.profile.last_modified_by_escort_at = timezone.now()
        instance.profile.is_active = False
        # Effacer la raison de rejet si applicable
        if instance.profile.rejection_reason:
            instance.profile.rejection_reason = ''  # Chaîne vide, pas None
        instance.profile.save(update_fields=[
            'moderation_status', 'last_modified_by_escort_at', 'is_active', 'rejection_reason'
        ])


@receiver(post_delete, sender=UnicornMedia)
def detect_media_deletion(sender, instance, **kwargs):
    """
    🗑️ Détecte les suppressions de médias → Met profil en PENDING
    PAS D'EMAIL
    """
    if not instance.profile:
        return
    
    # ✅ Si le profil était ACTIVE ou REJECTED → PENDING
    if instance.profile.moderation_status in ['ACTIVE', 'REJECTED']:
        logger.info(f"🗑️ Media deleted from profile {instance.profile.id} (was {instance.profile.moderation_status}), moving to PENDING")
        instance.profile.moderation_status = 'PENDING_MODERATION'
        instance.profile.last_modified_by_escort_at = timezone.now()
        instance.profile.is_active = False
        # Effacer la raison de rejet si applicable
        if instance.profile.rejection_reason:
            instance.profile.rejection_reason = ''  # Chaîne vide, pas None
        instance.profile.save(update_fields=[
            'moderation_status', 'last_modified_by_escort_at', 'is_active', 'rejection_reason'
        ])


# ================================================================================
# 🛠️ HELPER FUNCTION
# ================================================================================

def put_profile_in_pending(profile, reason="Profile modified"):
    """
    Helper: Met un profil en PENDING si il était ACTIVE ou REJECTED
    PAS D'EMAIL ENVOYÉ
    """
    if profile and profile.moderation_status in ['ACTIVE', 'REJECTED']:
        logger.info(f"⏳ {reason} for profile {profile.id} (was {profile.moderation_status}), moving to PENDING")
        profile.moderation_status = 'PENDING_MODERATION'
        profile.last_modified_by_escort_at = timezone.now()
        profile.is_active = False
        # Effacer la raison de rejet si applicable
        if profile.rejection_reason:
            profile.rejection_reason = ''  # Chaîne vide, pas None
        profile.save(update_fields=[
            'moderation_status', 'last_modified_by_escort_at', 'is_active', 'rejection_reason'
        ])


# ================================================================================
# 📍 Détection automatique pour Location, Services, Pricing, Availability, Contact
# ================================================================================

@receiver(pre_save, sender='main.UnicornLocation')
def detect_location_changes(sender, instance, **kwargs):
    """📍 Détecte les changements de localisation → PENDING"""
    if not instance.pk:
        return
    
    try:
        from main.models import UnicornLocation
        old_location = UnicornLocation.objects.get(pk=instance.pk)
        
        # Détecte les changements de city, country, ou districts
        if (old_location.city != instance.city or 
            old_location.country != instance.country or
            old_location.district_1 != instance.district_1 or
            old_location.district_2 != instance.district_2):
            
            put_profile_in_pending(instance.profile, "📍 Location changed")
    except Exception as e:
        logger.error(f"❌ Error detecting location changes: {str(e)}")


@receiver(pre_save, sender='main.UnicornServices')
def detect_service_changes(sender, instance, **kwargs):
    """💼 Détecte les changements de services → PENDING"""
    if not instance.pk:
        return
    
    try:
        from main.models import UnicornServices
        old_services = UnicornServices.objects.get(pk=instance.pk)
        
        # Détecte si un champ a changé
        has_changes = False
        for field in instance._meta.fields:
            if field.name not in ['id', 'profile', 'created_at', 'updated_at']:
                if getattr(old_services, field.name) != getattr(instance, field.name):
                    has_changes = True
                    break
        
        if has_changes:
            put_profile_in_pending(instance.profile, "💼 Services changed")
    except Exception as e:
        logger.error(f"❌ Error detecting service changes: {str(e)}")


@receiver(pre_save, sender='main.UnicornPricing')
def detect_pricing_changes(sender, instance, **kwargs):
    """💰 Détecte les changements de tarifs → PENDING"""
    if not instance.pk:
        return
    
    try:
        from main.models import UnicornPricing
        old_pricing = UnicornPricing.objects.get(pk=instance.pk)
        
        # Détecte si un champ a changé
        has_changes = False
        for field in instance._meta.fields:
            if field.name not in ['id', 'profile', 'currency', 'created_at', 'updated_at']:
                if getattr(old_pricing, field.name) != getattr(instance, field.name):
                    has_changes = True
                    break
        
        if has_changes:
            put_profile_in_pending(instance.profile, "💰 Pricing changed")
    except Exception as e:
        logger.error(f"❌ Error detecting pricing changes: {str(e)}")


@receiver(pre_save, sender='main.UnicornAvailability')
def detect_availability_changes(sender, instance, **kwargs):
    """📅 Détecte les changements de disponibilité → PENDING"""
    if not instance.pk:
        return
    
    try:
        from main.models import UnicornAvailability
        old_availability = UnicornAvailability.objects.get(pk=instance.pk)
        
        # Détecte si un champ a changé
        has_changes = False
        for field in instance._meta.fields:
            if field.name not in ['id', 'profile', 'created_at', 'updated_at']:
                if getattr(old_availability, field.name) != getattr(instance, field.name):
                    has_changes = True
                    break
        
        if has_changes:
            put_profile_in_pending(instance.profile, "📅 Availability changed")
    except Exception as e:
        logger.error(f"❌ Error detecting availability changes: {str(e)}")


@receiver(pre_save, sender='main.UnicornContactInfo')
def detect_contact_changes(sender, instance, **kwargs):
    """📞 Détecte les changements de contact → PENDING"""
    if not instance.pk:
        return
    
    try:
        from main.models import UnicornContactInfo
        old_contact = UnicornContactInfo.objects.get(pk=instance.pk)
        
        # Détecte si un champ a changé
        has_changes = False
        for field in instance._meta.fields:
            if field.name not in ['id', 'profile', 'created_at', 'updated_at']:
                if getattr(old_contact, field.name) != getattr(instance, field.name):
                    has_changes = True
                    break
        
        if has_changes:
            put_profile_in_pending(instance.profile, "📞 Contact changed")
    except Exception as e:
        logger.error(f"❌ Error detecting contact changes: {str(e)}")

