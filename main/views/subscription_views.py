from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from decimal import Decimal
import logging

from ..models import SubscriptionPlan
from payments.models import UserWallet, WalletTransaction
from payments.services.payment_factory import PaymentServiceFactory

logger = logging.getLogger(__name__)

@login_required
def subscription_plans(request):
    """Vue pour afficher les plans d abonnement"""
    try:
        plans = SubscriptionPlan.objects.filter(is_active=True)
        
        context = {
            "plans": plans
        }
        
        return render(request, "private_area/subscription_plans.html", context)
        
    except Exception as e:
        logger.error(f"Erreur subscription_plans: {str(e)}")
        messages.error(request, "Erreur lors du chargement des plans")
        return redirect("main:index")

@login_required
def buy_subscription(request, plan_id):
    """Vue pour acheter un abonnement"""
    try:
        plan = SubscriptionPlan.objects.get(id=plan_id, is_active=True)
        
        # Obtenir ou créer le wallet
        wallet, created = UserWallet.objects.get_or_create(user=request.user)
        
        # Vérifier le solde
        if wallet.balance < plan.monthly_price:
            messages.error(request, "Solde insuffisant")
            return redirect("payments:my_wallet")
        
        # Créer la transaction
        transaction = WalletTransaction.objects.create(
            user=request.user,
            wallet=wallet,
            transaction_type="spend",
            amount=plan.monthly_price,
            description=f"Abonnement {plan.name}",
            provider="internal",
            status="completed"
        )
        
        # Déduire les fonds
        wallet.deduct_funds(plan.monthly_price)
        
        # Mettre à jour l abonnement
        request.user.escort_profile.plan_type = plan.plan_type
        request.user.escort_profile.plan_period = "monthly"
        request.user.escort_profile.save()
        
        messages.success(request, "Abonnement activé avec succès")
        return redirect("main:private_area")
        
    except SubscriptionPlan.DoesNotExist:
        messages.error(request, "Plan non trouvé")
        return redirect("subscription_plans")
    except Exception as e:
        logger.error(f"Erreur buy_subscription: {str(e)}")
        messages.error(request, "Erreur lors de l achat de l abonnement")
        return redirect("subscription_plans")
