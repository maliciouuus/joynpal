"""
📧 Subscription Email Service - World Class Escort Directory
Service d'envoi d'emails pour les abonnements qui expirent bientôt
"""
from django.utils import timezone
from datetime import timedelta
from main.models import UnicornSubscription
from main.services.notification_service import NotificationService
import logging

logger = logging.getLogger(__name__)


class SubscriptionEmailService:
    """
    📧 Service d'emails pour les abonnements
    Envoie des emails de rappel pour les abonnements qui expirent bientôt
    """
    
    # Jours avant expiration pour envoyer les emails
    REMINDER_DAYS = [7, 3, 1]  # 7 jours, 3 jours, 1 jour avant expiration
    
    @classmethod
    def get_subscriptions_expiring_soon(cls, days_before=7):
        """
        🔍 Récupère les abonnements qui expirent dans X jours
        
        Args:
            days_before: Nombre de jours avant expiration (défaut: 7)
        
        Returns:
            QuerySet de UnicornSubscription
        """
        now = timezone.now()
        target_date = now + timedelta(days=days_before)
        
        # Abonnements qui expirent dans X jours (±1 jour de marge)
        start_date = target_date - timedelta(days=1)
        end_date = target_date + timedelta(days=1)
        
        return UnicornSubscription.objects.filter(
            is_active=True,
            expires_at__gte=start_date,
            expires_at__lte=end_date,
            auto_renew=False  # Seulement ceux qui ne renouvellent pas automatiquement
        ).select_related('profile__user', 'plan')
    
    @classmethod
    def send_expiration_reminder(cls, subscription, days_remaining):
        """
        📧 Envoie un email de rappel d'expiration
        
        Args:
            subscription: UnicornSubscription
            days_remaining: Nombre de jours restants
        """
        try:
            profile = subscription.profile
            user = profile.user
            
            if not user or not user.email:
                logger.warning(f"⚠️ No email for user {user.username if user else 'unknown'}")
                return False
            
            # ✅ Forcer l'anglais pour tous les emails
            language = 'en'
            
            # Charger le template
            template = cls._load_expiration_template(language, days_remaining)
            
            # Construire le sujet et le corps
            name = profile.escort_name
            plan_name = subscription.plan.plan_type if subscription.plan else 'FREE'
            plan_emoji = subscription.plan_emoji
            
            subject = template.get('subject', '⚠️ Your subscription expires soon!')
            subject = subject.replace('{{plan}}', plan_name)
            subject = subject.replace('{{days}}', str(days_remaining))
            
            greeting = template.get('greeting', 'Hello {{name}},').replace('{{name}}', name)
            body_text = template.get('body', 'Your subscription expires soon!')
            body_text = body_text.replace('{{plan}}', plan_name)
            body_text = body_text.replace('{{days}}', str(days_remaining))
            body_text = body_text.replace('{{expires_at}}', subscription.expires_at.strftime('%d/%m/%Y') if subscription.expires_at else 'N/A')
            
            # Prix pour renouveler
            if subscription.plan:
                if subscription.billing_cycle == 'monthly':
                    price = subscription.plan.monthly_price
                else:
                    price = subscription.plan.yearly_price
            else:
                price = 0
            
            body = f"""
            <p style="font-size: 16px; color: #333;">{greeting}</p>
            <p style="font-size: 14px; color: #555; line-height: 1.6;">{body_text}</p>
            <div style="background: #fff3cd; padding: 20px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #ffc107;">
                <h3 style="margin-top: 0; color: #856404;">⚠️ Subscription Details:</h3>
                <p style="margin: 5px 0; color: #333;"><strong>Plan:</strong> {plan_emoji} {plan_name}</p>
                <p style="margin: 5px 0; color: #333;"><strong>Days Remaining:</strong> {days_remaining} day(s)</p>
                <p style="margin: 5px 0; color: #333;"><strong>Expires At:</strong> {subscription.expires_at.strftime('%d/%m/%Y %H:%M') if subscription.expires_at else 'N/A'}</p>
                <p style="margin: 5px 0; color: #333;"><strong>Renewal Price:</strong> ${price}</p>
            </div>
            <p style="font-size: 14px; color: #555; font-weight: bold;">💡 Don't lose your premium features! Renew now to continue enjoying all the benefits.</p>
            <p style="font-size: 14px; color: #777; margin-top: 30px;">{template.get('footer', 'The FuckNRoses Team')}</p>
            """
            
            # URL pour renouveler
            from django.conf import settings
            renewal_url = f"{settings.SITE_URL}/subscription/renew/"
            
            # Envoyer l'email
            NotificationService.send_email(
                to_email=user.email,
                subject=subject,
                body=body,
                profile_url=renewal_url
            )
            
            logger.info(f"✅ Expiration reminder sent to {user.email} for {profile.escort_name} ({days_remaining} days remaining)")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error sending expiration reminder: {str(e)}")
            return False
    
    @classmethod
    def send_expiration_notice(cls, subscription):
        """
        📧 Envoie un email d'expiration (abonnement expiré)
        
        Args:
            subscription: UnicornSubscription
        """
        try:
            profile = subscription.profile
            user = profile.user
            
            if not user or not user.email:
                logger.warning(f"⚠️ No email for user {user.username if user else 'unknown'}")
                return False
            
            # ✅ Forcer l'anglais pour tous les emails
            language = 'en'
            
            # Charger le template
            template = cls._load_expiration_template(language, 0)
            
            # Construire le sujet et le corps
            name = profile.escort_name
            plan_name = subscription.plan.plan_type if subscription.plan else 'FREE'
            
            subject = template.get('expired_subject', '❌ Your subscription has expired')
            subject = subject.replace('{{plan}}', plan_name)
            
            greeting = template.get('greeting', 'Hello {{name}},').replace('{{name}}', name)
            body_text = template.get('expired_body', 'Your subscription has expired!')
            body_text = body_text.replace('{{plan}}', plan_name)
            
            body = f"""
            <p style="font-size: 16px; color: #333;">{greeting}</p>
            <p style="font-size: 14px; color: #555; line-height: 1.6;">{body_text}</p>
            <div style="background: #f8d7da; padding: 20px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #dc3545;">
                <h3 style="margin-top: 0; color: #721c24;">❌ Subscription Expired:</h3>
                <p style="margin: 5px 0; color: #333;"><strong>Plan:</strong> {plan_name}</p>
                <p style="margin: 5px 0; color: #333;"><strong>Expired At:</strong> {subscription.expires_at.strftime('%d/%m/%Y %H:%M') if subscription.expires_at else 'N/A'}</p>
            </div>
            <p style="font-size: 14px; color: #555; font-weight: bold;">💡 Renew now to restore your premium features!</p>
            <p style="font-size: 14px; color: #777; margin-top: 30px;">{template.get('footer', 'The FuckNRoses Team')}</p>
            """
            
            # URL pour renouveler
            from django.conf import settings
            renewal_url = f"{settings.SITE_URL}/subscription/renew/"
            
            # Envoyer l'email
            NotificationService.send_email(
                to_email=user.email,
                subject=subject,
                body=body,
                profile_url=renewal_url
            )
            
            logger.info(f"✅ Expiration notice sent to {user.email} for {profile.escort_name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error sending expiration notice: {str(e)}")
            return False
    
    @classmethod
    def _load_expiration_template(cls, language, days_remaining):
        """
        📄 Charge un template d'email d'expiration
        
        Args:
            language: Code langue (ex: 'fr')
            days_remaining: Nombre de jours restants
        
        Returns:
            dict avec les clés du template
        """
        import os
        import json
        from django.conf import settings
        
        template_path = os.path.join(
            settings.BASE_DIR,
            'translations',
            'emails',
            'subscription',
            'expiration_reminder',
            f'{language}.json'
        )
        
        # Si le fichier n'existe pas, fallback sur EN
        if not os.path.exists(template_path):
            template_path = os.path.join(
                settings.BASE_DIR,
                'translations',
                'emails',
                'subscription',
                'expiration_reminder',
                'en.json'
            )
        
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return cls._get_fallback_template(days_remaining)
    
    @classmethod
    def _get_fallback_template(cls, days_remaining):
        """
        🆘 Template de fallback si le JSON n'existe pas
        """
        if days_remaining == 0:
            return {
                'subject': '❌ Your subscription has expired',
                'expired_subject': '❌ Your subscription has expired',
                'greeting': 'Hello {{name}},',
                'body': 'Your subscription expires in {{days}} day(s)!',
                'expired_body': 'Your subscription has expired! Renew now to restore your premium features.',
                'footer': 'The FuckNRoses Team'
            }
        
        return {
            'subject': f'⚠️ Your subscription expires in {days_remaining} day(s)!',
            'greeting': 'Hello {{name}},',
            'body': f'Your subscription expires in {days_remaining} day(s)! Don\'t lose your premium features!',
            'footer': 'The FuckNRoses Team'
        }
    
    @classmethod
    def send_all_reminders(cls):
        """
        📧 Envoie tous les rappels d'expiration
        """
        total_sent = 0
        
        for days_before in cls.REMINDER_DAYS:
            subscriptions = cls.get_subscriptions_expiring_soon(days_before)
            
            for subscription in subscriptions:
                days_remaining = subscription.days_remaining
                
                # Vérifier que c'est bien le bon jour
                if days_remaining == days_before or (days_before == 1 and days_remaining <= 1):
                    if cls.send_expiration_reminder(subscription, days_remaining):
                        total_sent += 1
        
        # Envoyer aussi les emails pour les abonnements expirés
        expired_subscriptions = UnicornSubscription.objects.filter(
            is_active=True,
            expires_at__lt=timezone.now()
        ).select_related('profile__user', 'plan')
        
        for subscription in expired_subscriptions:
            if cls.send_expiration_notice(subscription):
                total_sent += 1
        
        logger.info(f"✅ Sent {total_sent} expiration reminder emails")
        return total_sent

