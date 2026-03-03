"""
Unicorn Subscription Model
Gère les abonnements des profils Unicorn
"""
from django.db import models
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal


class UnicornSubscription(models.Model):
    """
    Modèle pour gérer les abonnements des profils Unicorn
    """
    
    BILLING_CYCLE_CHOICES = [
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]
    
    # Relation avec le profil Unicorn
    profile = models.OneToOneField(
        'main.UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='subscription',
        help_text="Profile Unicorn associé"
    )
    
    # Plan d'abonnement
    plan = models.ForeignKey(
        'main.SubscriptionPlan',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='unicorn_subscriptions',
        help_text="Plan d'abonnement actuel"
    )
    
    # Cycle de facturation
    billing_cycle = models.CharField(
        max_length=10,
        choices=BILLING_CYCLE_CHOICES,
        default='monthly',
        help_text="Cycle de facturation (mensuel ou annuel)"
    )
    
    # Prix payé
    price_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text="Prix payé pour cet abonnement"
    )
    
    # Dates
    activated_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date d'activation de l'abonnement"
    )
    
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date d'expiration de l'abonnement"
    )
    
    # Auto-renewal
    auto_renew = models.BooleanField(
        default=True,
        help_text="Renouvellement automatique"
    )
    
    # Statut
    is_active = models.BooleanField(
        default=True,
        help_text="Abonnement actif"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Unicorn Subscription"
        verbose_name_plural = "Unicorn Subscriptions"
        ordering = ['-created_at']
    
    def __str__(self):
        plan_name = self.plan.plan_type if self.plan else 'FREE'
        return f"{self.profile.escort_name} - {plan_name} ({self.billing_cycle})"
    
    @property
    def plan_name(self):
        """Retourne le nom du plan"""
        if self.plan:
            return self.plan.plan_type
        return 'FREE'
    
    @property
    def plan_emoji(self):
        """Retourne l'emoji du plan"""
        plan_emojis = {
            'BASIC': '💎',
            'PREMIUM': '👑',
            'VIP': '⭐',
            'FREE': '🆓'
        }
        return plan_emojis.get(self.plan_name, '🆓')
    
    @property
    def is_expired(self):
        """Vérifie si l'abonnement est expiré"""
        if not self.expires_at:
            return True
        return timezone.now() > self.expires_at
    
    @property
    def days_remaining(self):
        """Retourne le nombre de jours restants"""
        if not self.expires_at:
            return 0
        delta = self.expires_at - timezone.now()
        return max(0, delta.days)
    
    def activate(self, plan, billing_cycle='monthly', price_paid=None):
        """
        Active un abonnement avec logique intelligente:
        - RENOUVELLEMENT (même plan) : STACK les jours
        - UPGRADE (plan différent) : Upgrade immédiat + garde les jours restants
        """
        old_plan = self.plan
        is_upgrade = old_plan and old_plan.id != plan.id
        
        # Mettre à jour le plan et le cycle
        self.plan = plan
        self.billing_cycle = billing_cycle
        
        # 🎯 DÉTERMINER LA BASE DE CALCUL
        if self.is_active and self.expires_at and self.expires_at > timezone.now():
            # ✅ Subscription active avec des jours restants
            
            if is_upgrade:
                # 🚀 UPGRADE IMMÉDIAT : Convertir les jours restants au nouveau plan
                days_remaining = (self.expires_at - timezone.now()).days
                print(f"🚀 UPGRADE DETECTED: {old_plan.plan_type} → {plan.plan_type}")
                print(f"   → Converting {days_remaining} days from {old_plan.plan_type} to {plan.plan_type}")
                
                # Partir de l'expiration actuelle (garde les jours)
                base_date = self.expires_at
            else:
                # 📅 RENOUVELLEMENT : Ajouter les jours à la fin
                print(f"📅 RENEWAL: Adding days to existing {plan.plan_type} subscription")
                base_date = self.expires_at
        else:
            # ✅ Nouveau départ (expiré ou jamais activé)
            base_date = timezone.now()
            self.activated_at = timezone.now()
            print(f"📅 NEW START: Starting {plan.plan_type} subscription from now")
        
        # Calculer la nouvelle date d'expiration
        if billing_cycle == 'monthly':
            self.expires_at = base_date + timedelta(days=30)
            self.price_paid = price_paid or plan.monthly_price
            days_added = 30
        else:  # yearly
            self.expires_at = base_date + timedelta(days=365)
            self.price_paid = price_paid or plan.yearly_price
            days_added = 365
        
        total_days = (self.expires_at - timezone.now()).days
        print(f"   → Added {days_added} days. Total remaining: {total_days} days")
        print(f"   → New expiration: {self.expires_at.strftime('%Y-%m-%d %H:%M')}")
        
        self.is_active = True
        self.save()
    
    def renew(self):
        """
        Renouvelle l'abonnement
        """
        if not self.plan:
            return False
        
        # Ajouter la durée appropriée
        if self.billing_cycle == 'monthly':
            self.expires_at = self.expires_at + timedelta(days=30)
        else:  # yearly
            self.expires_at = self.expires_at + timedelta(days=365)
        
        self.is_active = True
        self.save()
        return True
    
    def cancel(self):
        """
        Annule l'abonnement
        """
        self.auto_renew = False
        self.is_active = False
        self.save()
    
    def upgrade(self, new_plan, billing_cycle=None, price_paid=None):
        """
        Upgrade vers un nouveau plan
        """
        self.plan = new_plan
        
        if billing_cycle:
            self.billing_cycle = billing_cycle
        
        # Mettre à jour le prix
        if price_paid:
            self.price_paid = price_paid
        elif billing_cycle == 'monthly':
            self.price_paid = new_plan.monthly_price
        else:
            self.price_paid = new_plan.yearly_price
        
        # Réactiver si nécessaire
        if self.is_expired:
            if self.billing_cycle == 'monthly':
                self.expires_at = timezone.now() + timedelta(days=30)
            else:
                self.expires_at = timezone.now() + timedelta(days=365)
        
        self.is_active = True
        self.save()
    
    def get_display_data(self):
        """
        Retourne les données pour l'affichage
        """
        return {
            'plan_name': self.plan_name,
            'plan_emoji': self.plan_emoji,
            'billing_cycle': self.billing_cycle,
            'price_paid': float(self.price_paid),
            'is_active': self.is_active,
            'is_expired': self.is_expired,
            'days_remaining': self.days_remaining,
            'activated_at': self.activated_at.isoformat() if self.activated_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'auto_renew': self.auto_renew
        }

