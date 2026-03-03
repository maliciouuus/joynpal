"""
🛡️ Moderation Service - World Class Escort Directory
Service de modération intelligent avec auto-approval
"""
from django.db import transaction
from django.utils import timezone
from main.models import ProfileChangeRequest, ModerationLog, UnicornMedia
import logging

logger = logging.getLogger(__name__)


class ModerationService:
    """
    🛡️ Service de modération intelligent
    Gère l'auto-approval et l'application des changements
    """
    
    # Règles d'auto-approval
    AUTO_APPROVABLE_CHANGES = [
        'ABOUT_ME_UPDATE',
        'AVAILABILITY_UPDATE',
        'PRICING_UPDATE',  # Sauf si baisse > 30%
    ]
    
    MANUAL_REVIEW_REQUIRED = [
        'VERIFICATION_PHOTO',
        'LOCATION_CHANGE',
        'PHOTO_ADD',  # Si c'est la première photo
        'PHOTO_REPLACE',  # Si c'est la photo principale
    ]
    
    @classmethod
    def create_change_request(cls, profile, change_type, old_data, new_data, reason=''):
        """
        📝 Crée une demande de changement
        
        Args:
            profile: UnicornEscortProfile
            change_type: Type de changement (voir ProfileChangeRequest.CHANGE_TYPE_CHOICES)
            old_data: dict avec les anciennes valeurs
            new_data: dict avec les nouvelles valeurs
            reason: Raison du changement (optionnel)
        
        Returns:
            ProfileChangeRequest
        """
        change_request = ProfileChangeRequest.objects.create(
            profile=profile,
            change_type=change_type,
            old_data=old_data,
            new_data=new_data,
            reason=reason,
            requires_manual_review=cls._requires_manual_review(change_type, old_data, new_data, profile)
        )
        
        logger.info(f"📝 Change request created: {change_request}")
        
        # Auto-approve si possible
        if cls._can_auto_approve(change_request):
            logger.info(f"✅ Auto-approving change request: {change_request}")
            change_request.auto_approve()
        else:
            logger.info(f"⏳ Manual review required for: {change_request}")
            # Envoie notification "pending review"
            from main.services.notification_service import NotificationService
            NotificationService.send_change_pending_review(change_request)
        
        return change_request
    
    @classmethod
    def _requires_manual_review(cls, change_type, old_data, new_data, profile):
        """
        🔍 Détermine si un changement requiert une review manuelle
        
        Règles:
        - VERIFICATION_PHOTO → Toujours manual
        - LOCATION_CHANGE → Toujours manual
        - PHOTO_ADD → Manual si c'est la première photo ou photo principale
        - PHOTO_REPLACE → Manual si c'est la photo principale
        - PRICING_UPDATE → Manual si baisse > 30%
        - Autres → Auto-approval
        """
        
        # Changements qui nécessitent TOUJOURS une review manuelle
        if change_type in cls.MANUAL_REVIEW_REQUIRED:
            # Exception: PHOTO_ADD peut être auto-approuvé si profil déjà vérifié
            if change_type == 'PHOTO_ADD':
                # Si le profil a déjà des photos et est vérifié, on peut auto-approver
                photo_count = UnicornMedia.objects.filter(profile=profile, media_type='photo').count()
                if photo_count > 3 and profile.verified_id:
                    return False
            return True
        
        # PRICING_UPDATE: vérifier si baisse > 30%
        if change_type == 'PRICING_UPDATE':
            old_price = old_data.get('incall_1hour', 0)
            new_price = new_data.get('incall_1hour', 0)
            if old_price > 0 and new_price > 0:
                decrease_percent = ((old_price - new_price) / old_price) * 100
                if decrease_percent > 30:
                    logger.info(f"⚠️ Price decrease > 30%: {decrease_percent:.1f}% - Manual review required")
                    return True
        
        return False
    
    @classmethod
    def _can_auto_approve(cls, change_request):
        """
        ✅ Vérifie si un changement peut être auto-approuvé
        """
        # Si manual review explicitement requis
        if change_request.requires_manual_review:
            return False
        
        # Si le changement est dans la liste auto-approvable
        if change_request.change_type in cls.AUTO_APPROVABLE_CHANGES:
            return True
        
        return False
    
    @classmethod
    @transaction.atomic
    def apply_change_request(cls, change_request):
        """
        🔧 Applique un changement au profil
        
        Cette méthode est appelée après approval (manuel ou auto)
        """
        profile = change_request.profile
        change_type = change_request.change_type
        new_data = change_request.new_data
        
        try:
            if change_type == 'ABOUT_ME_UPDATE':
                cls._apply_about_me_update(profile, new_data)
            
            elif change_type == 'LOCATION_CHANGE':
                cls._apply_location_change(profile, new_data)
            
            elif change_type == 'SERVICE_UPDATE':
                cls._apply_service_update(profile, new_data)
            
            elif change_type == 'PRICING_UPDATE':
                cls._apply_pricing_update(profile, new_data)
            
            elif change_type == 'AVAILABILITY_UPDATE':
                cls._apply_availability_update(profile, new_data)
            
            elif change_type == 'CONTACT_UPDATE':
                cls._apply_contact_update(profile, new_data)
            
            elif change_type in ['PHOTO_ADD', 'PHOTO_REPLACE', 'PHOTO_DELETE', 'VERIFICATION_PHOTO']:
                cls._apply_photo_change(profile, change_type, new_data)
            
            else:
                logger.warning(f"⚠️ Unknown change type: {change_type}")
            
            # Log l'action
            ModerationLog.objects.create(
                change_request=change_request,
                action='APPROVED',
                note=f"Changes applied to profile {profile.escort_name}"
            )
            
            logger.info(f"✅ Changes applied successfully for {profile.escort_name}")
            
        except Exception as e:
            logger.error(f"❌ Error applying changes for {profile.escort_name}: {str(e)}")
            raise
    
    @classmethod
    def _apply_about_me_update(cls, profile, new_data):
        """Applique les changements de "About Me" """
        if 'about_me' in new_data:
            profile.about_me = new_data['about_me']
        # ✅ FIX: update_fields évite de déclencher les signaux pre_save inutiles
        profile.save(update_fields=['about_me', 'updated_at'])
    
    @classmethod
    def _apply_location_change(cls, profile, new_data):
        """Applique les changements de localisation"""
        if not hasattr(profile, 'location') or not profile.location:
            logger.warning(f"⚠️ Location not found for profile {profile.escort_name}")
            return
        
        location = profile.location
        if 'city_id' in new_data:
            from main.models import City
            try:
                location.city = City.objects.get(id=new_data['city_id'])
            except City.DoesNotExist:
                logger.error(f"❌ City not found: {new_data['city_id']}")
        
        if 'country_id' in new_data:
            from main.models import Country
            try:
                location.country = Country.objects.get(id=new_data['country_id'])
            except Country.DoesNotExist:
                logger.error(f"❌ Country not found: {new_data['country_id']}")
        
        if 'district_1_id' in new_data:
            from main.models import District
            if new_data['district_1_id']:
                try:
                    location.district_1 = District.objects.get(id=new_data['district_1_id'])
                except District.DoesNotExist:
                    logger.error(f"❌ District 1 not found: {new_data['district_1_id']}")
            else:
                location.district_1 = None
        
        if 'district_2_id' in new_data:
            from main.models import District
            if new_data['district_2_id']:
                try:
                    location.district_2 = District.objects.get(id=new_data['district_2_id'])
                except District.DoesNotExist:
                    logger.error(f"❌ District 2 not found: {new_data['district_2_id']}")
            else:
                location.district_2 = None
        
        # ✅ FIX: update_fields évite de déclencher les signaux pre_save inutiles
        location.save(update_fields=['city', 'country', 'district_1', 'district_2', 'updated_at'])
    
    @classmethod
    def _apply_service_update(cls, profile, new_data):
        """Applique les changements de services"""
        if not hasattr(profile, 'services') or not profile.services:
            logger.warning(f"⚠️ Services not found for profile {profile.escort_name}")
            return
        
        services = profile.services
        updated_fields = []
        for field, value in new_data.items():
            if hasattr(services, field):
                setattr(services, field, value)
                updated_fields.append(field)
        # ✅ FIX: update_fields évite de déclencher les signaux pre_save inutiles
        if updated_fields:
            updated_fields.append('updated_at')
            services.save(update_fields=updated_fields)
    
    @classmethod
    def _apply_pricing_update(cls, profile, new_data):
        """Applique les changements de tarifs"""
        if not hasattr(profile, 'pricing') or not profile.pricing:
            logger.warning(f"⚠️ Pricing not found for profile {profile.escort_name}")
            return
        
        pricing = profile.pricing
        updated_fields = []
        for field, value in new_data.items():
            if hasattr(pricing, field):
                setattr(pricing, field, value)
                updated_fields.append(field)
        # ✅ FIX: update_fields évite de déclencher les signaux pre_save inutiles
        if updated_fields:
            updated_fields.append('updated_at')
            pricing.save(update_fields=updated_fields)
    
    @classmethod
    def _apply_availability_update(cls, profile, new_data):
        """Applique les changements de disponibilité"""
        if not hasattr(profile, 'availability') or not profile.availability:
            logger.warning(f"⚠️ Availability not found for profile {profile.escort_name}")
            return
        
        availability = profile.availability
        updated_fields = []
        for field, value in new_data.items():
            if hasattr(availability, field):
                setattr(availability, field, value)
                updated_fields.append(field)
        # ✅ FIX: update_fields évite de déclencher les signaux pre_save inutiles
        if updated_fields:
            updated_fields.append('updated_at')
            availability.save(update_fields=updated_fields)
    
    @classmethod
    def _apply_contact_update(cls, profile, new_data):
        """Applique les changements de contact"""
        if not hasattr(profile, 'contact_info') or not profile.contact_info:
            logger.warning(f"⚠️ Contact info not found for profile {profile.escort_name}")
            return
        
        contact = profile.contact_info
        updated_fields = []
        for field, value in new_data.items():
            if hasattr(contact, field):
                setattr(contact, field, value)
                updated_fields.append(field)
        # ✅ FIX: update_fields évite de déclencher les signaux pre_save inutiles
        if updated_fields:
            updated_fields.append('updated_at')
            contact.save(update_fields=updated_fields)
    
    @classmethod
    def _apply_photo_change(cls, profile, change_type, new_data):
        """Applique les changements de photos"""
        if change_type == 'PHOTO_ADD':
            # Note: La photo a déjà été créée par le signal post_save
            # On ne fait que marquer le média comme vérifié si nécessaire
            media_id = new_data.get('media_id')
            if media_id:
                try:
                    media = UnicornMedia.objects.get(id=media_id, profile=profile)
                    if new_data.get('is_primary', False):
                        media.is_primary = True
                        media.save()
                except UnicornMedia.DoesNotExist:
                    logger.error(f"❌ Media not found: {media_id}")
        
        elif change_type == 'PHOTO_DELETE':
            # Supprimer une photo
            media_id = new_data.get('media_id') or new_data.get('photo_id')
            if media_id:
                try:
                    UnicornMedia.objects.filter(id=media_id, profile=profile).delete()
                except Exception as e:
                    logger.error(f"❌ Error deleting media {media_id}: {str(e)}")
        
        elif change_type == 'PHOTO_REPLACE':
            # Remplacer une photo
            media_id = new_data.get('media_id') or new_data.get('photo_id')
            if media_id:
                try:
                    photo = UnicornMedia.objects.get(id=media_id, profile=profile)
                    if 'supabase_url' in new_data:
                        photo.supabase_url = new_data['supabase_url']
                    if 'supabase_path' in new_data:
                        photo.supabase_path = new_data['supabase_path']
                    if 'is_primary' in new_data:
                        photo.is_primary = new_data['is_primary']
                    photo.save()
                except UnicornMedia.DoesNotExist:
                    logger.error(f"❌ Media not found: {media_id}")
        
        elif change_type == 'VERIFICATION_PHOTO':
            # Note: La photo a déjà été créée par le signal post_save
            # On marque juste le profil comme vérifié
            media_id = new_data.get('media_id')
            if media_id:
                try:
                    media = UnicornMedia.objects.get(id=media_id, profile=profile)
                    media.is_verified = True
                    media.save()
                except UnicornMedia.DoesNotExist:
                    logger.error(f"❌ Media not found: {media_id}")
            
            # Marquer le profil comme vérifié
            profile.verified_id = True
            profile.save()
    
    @classmethod
    def bulk_approve(cls, change_request_ids, reviewed_by):
        """
        ✅ Approuve plusieurs changements en masse
        """
        change_requests = ProfileChangeRequest.objects.filter(
            id__in=change_request_ids,
            status='PENDING'
        )
        
        for change_request in change_requests:
            change_request.approve(reviewed_by=reviewed_by)
        
        logger.info(f"✅ Bulk approved {len(change_requests)} change requests by {reviewed_by}")
    
    @classmethod
    def bulk_reject(cls, change_request_ids, reason, reviewed_by):
        """
        ❌ Rejette plusieurs changements en masse
        """
        change_requests = ProfileChangeRequest.objects.filter(
            id__in=change_request_ids,
            status='PENDING'
        )
        
        for change_request in change_requests:
            change_request.reject(reason=reason, reviewed_by=reviewed_by)
        
        logger.info(f"❌ Bulk rejected {len(change_requests)} change requests by {reviewed_by}")

