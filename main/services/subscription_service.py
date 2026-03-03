"""
Service pour gérer les abonnements de profils Unicorn
"""
import logging
from decimal import Decimal
from django.utils import timezone
from django.db import transaction
from datetime import timedelta

from ..models import UnicornEscortProfile, UnicornSubscription, SubscriptionPlan
from payments.services.wallet_service import WalletService

logger = logging.getLogger(__name__)


class ProfileSubscriptionService:
    """
    Service pour gérer les upgrades et downgrades de profils
    """
    
    def __init__(self):
        self.wallet_service = WalletService()
        self.logger = logger
    
    def get_or_create_subscription(self, profile):
        """
        Obtenir ou créer un abonnement pour un profil
        """
        subscription, created = UnicornSubscription.objects.get_or_create(
            profile=profile,
            defaults={
                'plan': None,
                'billing_cycle': 'monthly',
                'is_active': False
            }
        )
        
        if created:
            self.logger.info(f"Subscription créée pour {profile.escort_name}")
        
        return subscription
    
    def can_upgrade(self, profile, plan, billing_cycle='monthly'):
        """
        Vérifie si le profil peut être upgradé
        """
        # ✅ Déterminer quel utilisateur payer (agency ou escort)
        if profile.agency:
            # Si le profil appartient à une agence, utiliser le wallet de l'agence
            user = profile.agency.user_profile.user
            print(f"💰 Using AGENCY wallet: {user.username}")
        else:
            # Sinon, utiliser le wallet de l'escort
            user = profile.user
            print(f"💰 Using ESCORT wallet: {user.username}")
        
        wallet_balance = self.wallet_service.get_balance(user)
        print(f"   Balance: ${wallet_balance}")
        
        # Prix du plan
        if billing_cycle == 'monthly':
            price = plan.monthly_price
        else:
            price = plan.yearly_price
        
        print(f"   Price: ${price}")
        
        # Vérifier si l'utilisateur a assez de fonds
        if wallet_balance < price:
            return False, f"Insufficient balance. Need ${price}, have ${wallet_balance}"
        
        return True, "OK"
    
    @transaction.atomic
    def upgrade_profile(self, profile, plan, billing_cycle='monthly'):
        """
        Upgrade un profil vers un nouveau plan
        
        Returns:
            dict: {
                'success': bool,
                'message': str,
                'subscription': UnicornSubscription or None
            }
        """
        from django.db import transaction
        
        try:
            # 🔒 PROTECTION CONTRE LES DOUBLES CLICS
            # Utiliser une transaction atomique avec select_for_update pour verrouiller le profil
            with transaction.atomic():
                # Verrouiller le profil pour éviter les modifications concurrentes
                profile = UnicornEscortProfile.objects.select_for_update().get(id=profile.id)
                
                # ✅ Déterminer quel utilisateur payer (agency ou escort)
                if profile.agency:
                    user = profile.agency.user_profile.user
                    print(f"💳 Paying with AGENCY wallet: {user.username}")
                else:
                    user = profile.user
                    print(f"💳 Paying with ESCORT wallet: {user.username}")
                
                # Déterminer le prix
                if billing_cycle == 'monthly':
                    price = plan.monthly_price
                else:
                    price = plan.yearly_price
                
                # 🛡️ VÉRIFIER SI UNE SUBSCRIPTION ACTIVE EXISTE DÉJÀ POUR CE PLAN
                # ✅ MAIS AUTORISER LE RENOUVELLEMENT (STACK MODE)
                existing_sub = UnicornSubscription.objects.filter(
                    profile=profile,
                    plan=plan,
                    billing_cycle=billing_cycle,
                    is_active=True
                ).first()
                
                if existing_sub:
                    print(f"📅 STACK MODE: Existing subscription found, will ADD days instead of replacing")
                    # ✅ On continue quand même (activate() va ajouter les jours)
                
                # Vérifier si l'upgrade est possible
                can_upgrade, message = self.can_upgrade(profile, plan, billing_cycle)
                if not can_upgrade:
                    return {
                        'success': False,
                        'message': message,
                        'subscription': None
                    }
                
                # Déduire les fonds du wallet
                description = f"Upgrade to {plan.plan_type} ({billing_cycle})"
                success = self.wallet_service.deduct_funds(user, price, description)
                
                if not success:
                    return {
                        'success': False,
                        'message': 'Failed to deduct funds from wallet',
                        'subscription': None
                    }
                
                # Obtenir ou créer la subscription
                subscription = self.get_or_create_subscription(profile)
                
                # Activer ou upgrader
                subscription.activate(plan, billing_cycle, price)
            
            self.logger.info(f"Profile {profile.escort_name} upgraded to {plan.plan_type}")
            
            return {
                'success': True,
                'message': f'Successfully upgraded to {plan.plan_type}',
                'subscription': subscription
            }
            
        except Exception as e:
            self.logger.error(f"Error upgrading profile: {str(e)}")
            return {
                'success': False,
                'message': f'Error: {str(e)}',
                'subscription': None
            }
    
    def renew_subscription(self, profile):
        """
        Renouvelle automatiquement un abonnement
        """
        try:
            subscription = self.get_or_create_subscription(profile)
            
            if not subscription.plan or not subscription.auto_renew:
                return False
            
            # Déterminer le prix
            if subscription.billing_cycle == 'monthly':
                price = subscription.plan.monthly_price
            else:
                price = subscription.plan.yearly_price
            
            user = profile.user
            wallet_balance = self.wallet_service.get_balance(user)
            
            if wallet_balance < price:
                self.logger.warning(f"Insufficient balance for renewal: {profile.escort_name}")
                return False
            
            # Déduire les fonds
            description = f"Renewal {subscription.plan.plan_type} ({subscription.billing_cycle})"
            success = self.wallet_service.deduct_funds(user, price, description)
            
            if success:
                subscription.renew()
                self.logger.info(f"Subscription renewed for {profile.escort_name}")
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error renewing subscription: {str(e)}")
            return False
    
    def cancel_subscription(self, profile):
        """
        Annule un abonnement
        """
        try:
            subscription = self.get_or_create_subscription(profile)
            subscription.cancel()
            self.logger.info(f"Subscription cancelled for {profile.escort_name}")
            return True
        except Exception as e:
            self.logger.error(f"Error cancelling subscription: {str(e)}")
            return False
    
    def get_subscription_info(self, profile):
        """
        Retourne les informations d'abonnement d'un profil
        """
        try:
            subscription = self.get_or_create_subscription(profile)
            return subscription.get_display_data()
        except Exception as e:
            self.logger.error(f"Error getting subscription info: {str(e)}")
            return {
                'plan_name': 'FREE',
                'plan_emoji': '🆓',
                'billing_cycle': 'monthly',
                'is_active': False,
                'is_expired': True
            }
    
    def check_expired_subscriptions(self):
        """
        Vérifie et désactive les abonnements expirés
        """
        expired_subscriptions = UnicornSubscription.objects.filter(
            is_active=True,
            expires_at__lt=timezone.now()
        )
        
        count = 0
        for subscription in expired_subscriptions:
            if subscription.auto_renew:
                # Essayer de renouveler
                renewed = self.renew_subscription(subscription.profile)
                if not renewed:
                    subscription.is_active = False
                    subscription.save()
                    count += 1
            else:
                subscription.is_active = False
                subscription.save()
                count += 1
        
        self.logger.info(f"Désactivé {count} abonnements expirés")
        return count

