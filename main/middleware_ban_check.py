"""
🔓 Middleware pour vérifier automatiquement les bans expirés
Déban automatiquement les profils dont le ban a expiré
"""
import logging
from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone

logger = logging.getLogger(__name__)


class BanExpirationMiddleware(MiddlewareMixin):
    """
    Middleware pour vérifier et débannir automatiquement les profils
    dont le ban temporaire a expiré
    """
    
    def process_request(self, request):
        """
        Vérifie si l'utilisateur a un profil banni avec expiration
        """
        if not request.user.is_authenticated:
            return None
        
        try:
            # Vérifier si l'utilisateur a un profil Unicorn
            if hasattr(request.user, 'unicorn_profile'):
                profile = request.user.unicorn_profile
                
                # Vérifier si le ban a expiré
                if profile.is_banned and profile.ban_expires_at:
                    if timezone.now() > profile.ban_expires_at:
                        # Débannir automatiquement
                        profile.is_banned = False
                        profile.ban_reason = ""
                        profile.ban_expires_at = None
                        profile.save(update_fields=['is_banned', 'ban_reason', 'ban_expires_at'])
                        
                        logger.info(f"✅ Auto-unbanned profile: {profile.escort_name} (ID: {profile.id})")
        
        except Exception as e:
            # Ne pas bloquer la requête en cas d'erreur
            logger.warning(f"⚠️ Error checking ban expiration: {str(e)}")
        
        return None

