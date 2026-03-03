"""
🚀 SAAS Service - World Class Escort Directory
Service complet pour gérer le SAAS avec fonctionnalités avancées
"""
from django.utils import timezone
from django.db.models import Q, Count, Sum
from datetime import timedelta
from decimal import Decimal
from main.models import (
    UnicornEscortProfile, UnicornSubscription, SubscriptionPlan,
    UnicornMedia, ProfileChangeRequest
)
import logging

logger = logging.getLogger(__name__)


class SAASService:
    """
    🚀 Service SAAS complet
    Gère toutes les fonctionnalités SAAS pour maximiser les revenus
    """
    
    @classmethod
    def get_revenue_stats(cls, start_date=None, end_date=None):
        """
        💰 Récupère les statistiques de revenus
        
        Args:
            start_date: Date de début (optionnel)
            end_date: Date de fin (optionnel)
        
        Returns:
            dict avec les stats de revenus
        """
        if not start_date:
            start_date = timezone.now() - timedelta(days=30)
        if not end_date:
            end_date = timezone.now()
        
        # Revenus totaux
        total_revenue = UnicornSubscription.objects.filter(
            activated_at__gte=start_date,
            activated_at__lte=end_date
        ).aggregate(total=Sum('price_paid'))['total'] or Decimal('0.00')
        
        # Revenus par plan
        revenue_by_plan = UnicornSubscription.objects.filter(
            activated_at__gte=start_date,
            activated_at__lte=end_date
        ).values('plan__plan_type').annotate(
            total=Sum('price_paid'),
            count=Count('id')
        )
        
        # Revenus mensuels vs annuels
        revenue_by_cycle = UnicornSubscription.objects.filter(
            activated_at__gte=start_date,
            activated_at__lte=end_date
        ).values('billing_cycle').annotate(
            total=Sum('price_paid'),
            count=Count('id')
        )
        
        # Abonnements actifs
        active_subscriptions = UnicornSubscription.objects.filter(
            is_active=True,
            expires_at__gt=timezone.now()
        ).count()
        
        # Abonnements expirant bientôt (7 jours)
        expiring_soon = UnicornSubscription.objects.filter(
            is_active=True,
            expires_at__gte=timezone.now(),
            expires_at__lte=timezone.now() + timedelta(days=7)
        ).count()
        
        # Taux de conversion
        total_profiles = UnicornEscortProfile.objects.count()
        subscribed_profiles = UnicornEscortProfile.objects.filter(
            subscription__is_active=True
        ).count()
        
        conversion_rate = (subscribed_profiles / total_profiles * 100) if total_profiles > 0 else 0
        
        return {
            'total_revenue': float(total_revenue),
            'revenue_by_plan': list(revenue_by_plan),
            'revenue_by_cycle': list(revenue_by_cycle),
            'active_subscriptions': active_subscriptions,
            'expiring_soon': expiring_soon,
            'total_profiles': total_profiles,
            'subscribed_profiles': subscribed_profiles,
            'conversion_rate': round(conversion_rate, 2),
            'period': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            }
        }
    
    @classmethod
    def get_user_engagement_stats(cls, profile):
        """
        📊 Récupère les statistiques d'engagement d'un utilisateur
        
        Args:
            profile: UnicornEscortProfile
        
        Returns:
            dict avec les stats d'engagement
        """
        # Photos
        photo_count = UnicornMedia.objects.filter(
            profile=profile,
            media_type='photo',
            is_active=True
        ).count()
        
        # Changements de profil
        change_request_count = ProfileChangeRequest.objects.filter(
            profile=profile
        ).count()
        
        # Abonnement
        subscription = None
        if hasattr(profile, 'subscription'):
            subscription = profile.subscription
        
        # Statut d'activation
        is_active = profile.is_active
        is_complete = profile.is_complete
        is_verified = profile.verified_id
        is_creator = profile.creator_certified
        
        return {
            'photo_count': photo_count,
            'change_request_count': change_request_count,
            'is_active': is_active,
            'is_complete': is_complete,
            'is_verified': is_verified,
            'is_creator': is_creator,
            'subscription': subscription.get_display_data() if subscription else None,
            'engagement_score': cls._calculate_engagement_score(
                photo_count, change_request_count, is_active, is_complete, is_verified, subscription
            )
        }
    
    @classmethod
    def _calculate_engagement_score(cls, photo_count, change_request_count, is_active, is_complete, is_verified, subscription):
        """
        📈 Calcule un score d'engagement
        """
        score = 0
        
        # Photos (max 30 points)
        score += min(photo_count * 5, 30)
        
        # Changements (max 20 points)
        score += min(change_request_count * 2, 20)
        
        # Statut (max 50 points)
        if is_active:
            score += 20
        if is_complete:
            score += 15
        if is_verified:
            score += 15
        
        # Abonnement (max 50 points)
        if subscription and subscription.is_active:
            score += 50
        
        return min(score, 100)  # Max 100
    
    @classmethod
    def get_top_earners(cls, limit=10):
        """
        💰 Récupère les profils qui génèrent le plus de revenus
        
        Args:
            limit: Nombre de profils à retourner
        
        Returns:
            QuerySet de profils avec leurs revenus
        """
        # Pour l'instant, on retourne les profils avec les abonnements les plus chers
        # Plus tard, on pourra ajouter d'autres métriques (clics, vues, etc.)
        
        top_profiles = UnicornEscortProfile.objects.filter(
            subscription__is_active=True
        ).annotate(
            total_revenue=Sum('subscription__price_paid')
        ).order_by('-subscription__price_paid')[:limit]
        
        return top_profiles
    
    @classmethod
    def get_at_risk_profiles(cls):
        """
        ⚠️ Récupère les profils à risque (abonnements expirant bientôt sans auto-renew)
        
        Returns:
            QuerySet de profils à risque
        """
        return UnicornEscortProfile.objects.filter(
            subscription__is_active=True,
            subscription__auto_renew=False,
            subscription__expires_at__gte=timezone.now(),
            subscription__expires_at__lte=timezone.now() + timedelta(days=7)
        ).select_related('subscription', 'subscription__plan')
    
    @classmethod
    def send_retention_emails(cls):
        """
        📧 Envoie des emails de rétention aux profils à risque
        """
        from main.services.subscription_email_service import SubscriptionEmailService
        
        at_risk_profiles = cls.get_at_risk_profiles()
        
        total_sent = 0
        for profile in at_risk_profiles:
            subscription = profile.subscription
            days_remaining = subscription.days_remaining
            
            if days_remaining <= 7:
                if SubscriptionEmailService.send_expiration_reminder(subscription, days_remaining):
                    total_sent += 1
        
        logger.info(f"✅ Sent {total_sent} retention emails to at-risk profiles")
        return total_sent
    
    @classmethod
    def get_churn_prediction(cls, profile):
        """
        📉 Prédit le risque de churn pour un profil
        
        Args:
            profile: UnicornEscortProfile
        
        Returns:
            dict avec le risque de churn et les raisons
        """
        risk_score = 0
        reasons = []
        
        # Vérifier l'abonnement
        subscription = None
        if hasattr(profile, 'subscription'):
            subscription = profile.subscription
        
        if not subscription or not subscription.is_active:
            risk_score += 50
            reasons.append('No active subscription')
        elif subscription.expires_at and subscription.days_remaining <= 7:
            risk_score += 30
            reasons.append(f'Subscription expires in {subscription.days_remaining} days')
        
        if not subscription or not subscription.auto_renew:
            risk_score += 20
            reasons.append('Auto-renew disabled')
        
        # Vérifier l'engagement
        photo_count = UnicornMedia.objects.filter(
            profile=profile,
            media_type='photo',
            is_active=True
        ).count()
        
        if photo_count < 3:
            risk_score += 10
            reasons.append('Low photo count')
        
        # Vérifier l'activité
        if not profile.is_active:
            risk_score += 20
            reasons.append('Profile inactive')
        
        # Catégoriser le risque
        if risk_score >= 70:
            risk_level = 'HIGH'
        elif risk_score >= 40:
            risk_level = 'MEDIUM'
        else:
            risk_level = 'LOW'
        
        return {
            'risk_score': risk_score,
            'risk_level': risk_level,
            'reasons': reasons,
            'recommendations': cls._get_churn_recommendations(risk_level, reasons)
        }
    
    @classmethod
    def _get_churn_recommendations(cls, risk_level, reasons):
        """
        💡 Retourne des recommandations pour réduire le churn
        """
        recommendations = []
        
        if 'No active subscription' in reasons:
            recommendations.append('Offer a discounted subscription')
        if 'Subscription expires' in str(reasons):
            recommendations.append('Send retention email with discount')
        if 'Auto-renew disabled' in reasons:
            recommendations.append('Offer bonus for enabling auto-renew')
        if 'Low photo count' in reasons:
            recommendations.append('Encourage to add more photos')
        if 'Profile inactive' in reasons:
            recommendations.append('Re-engagement campaign')
        
        return recommendations
    
    @classmethod
    def get_mrr(cls):
        """
        💰 Calcule le MRR (Monthly Recurring Revenue)
        
        Returns:
            float: MRR
        """
        # Abonnements mensuels actifs
        monthly_mrr = UnicornSubscription.objects.filter(
            is_active=True,
            billing_cycle='monthly',
            expires_at__gt=timezone.now()
        ).aggregate(total=Sum('price_paid'))['total'] or Decimal('0.00')
        
        # Abonnements annuels actifs (divisé par 12)
        yearly_mrr = UnicornSubscription.objects.filter(
            is_active=True,
            billing_cycle='yearly',
            expires_at__gt=timezone.now()
        ).aggregate(total=Sum('price_paid'))['total'] or Decimal('0.00')
        
        yearly_mrr_monthly = yearly_mrr / 12
        
        total_mrr = monthly_mrr + yearly_mrr_monthly
        
        return float(total_mrr)
    
    @classmethod
    def get_ltv(cls):
        """
        💰 Calcule le LTV moyen (Lifetime Value)
        
        Returns:
            float: LTV moyen
        """
        # Calculer le LTV moyen basé sur les abonnements
        total_revenue = UnicornSubscription.objects.aggregate(
            total=Sum('price_paid')
        )['total'] or Decimal('0.00')
        
        total_customers = UnicornEscortProfile.objects.filter(
            subscription__isnull=False
        ).count()
        
        if total_customers > 0:
            avg_ltv = total_revenue / total_customers
        else:
            avg_ltv = Decimal('0.00')
        
        return float(avg_ltv)
    
    @classmethod
    def get_cac(cls):
        """
        💰 Calcule le CAC (Customer Acquisition Cost)
        
        Note: Pour l'instant, on retourne 0 car on n'a pas de tracking des coûts d'acquisition.
        
        FUTUR: Pour implémenter le CAC tracking complet:
        1. Créer modèle MarketingCost (campagnes, publicité, etc.)
        2. Tracker les coûts par canal (Google Ads, Facebook, etc.)
        3. Calculer: CAC = Total Marketing Costs / New Customers
        
        Pour l'instant, cette métrique n'est pas prioritaire.
        
        Returns:
            float: CAC (0.0 = pas de tracking pour l'instant)
        """
        # ⏸️ FUTURE FEATURE: Marketing cost tracking not implemented yet
        # This is intentional - focus is on core product first
        return 0.0
    
    @classmethod
    def get_saas_metrics(cls):
        """
        📊 Récupère toutes les métriques SAAS importantes
        
        Returns:
            dict avec toutes les métriques
        """
        return {
            'mrr': cls.get_mrr(),
            'ltv': cls.get_ltv(),
            'cac': cls.get_cac(),
            'ltv_cac_ratio': cls.get_ltv() / cls.get_cac() if cls.get_cac() > 0 else 0,
            'revenue_stats': cls.get_revenue_stats(),
            'active_subscriptions': UnicornSubscription.objects.filter(
                is_active=True,
                expires_at__gt=timezone.now()
            ).count(),
            'churn_rate': cls._calculate_churn_rate(),
            'retention_rate': cls._calculate_retention_rate()
        }
    
    @classmethod
    def _calculate_churn_rate(cls):
        """
        📉 Calcule le taux de churn
        """
        # Abonnements expirés dans les 30 derniers jours
        expired_last_month = UnicornSubscription.objects.filter(
            expires_at__gte=timezone.now() - timedelta(days=30),
            expires_at__lte=timezone.now(),
            is_active=False
        ).count()
        
        # Abonnements actifs il y a 30 jours
        active_30_days_ago = UnicornSubscription.objects.filter(
            activated_at__lte=timezone.now() - timedelta(days=30),
            is_active=True
        ).count()
        
        if active_30_days_ago > 0:
            churn_rate = (expired_last_month / active_30_days_ago) * 100
        else:
            churn_rate = 0
        
        return round(churn_rate, 2)
    
    @classmethod
    def _calculate_retention_rate(cls):
        """
        📈 Calcule le taux de rétention
        """
        churn_rate = cls._calculate_churn_rate()
        retention_rate = 100 - churn_rate
        return round(retention_rate, 2)

