"""
Vue principale de l'espace privé.
"""

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def private_area(request):
    """Vue principale de l'espace privé."""
    
    # Récupérer le profil utilisateur
    user_profile = request.user.user_profile
    
    # Préparer le contexte selon le type de compte
    context = {
        'user_profile': user_profile,
        'account_type': user_profile.account_type,
    }
    
    # Ajouter des données spécifiques selon le type de compte
    if user_profile.account_type == 'escort':
        try:
            escort_profile = user_profile.escort_profile
            context.update({
                'escort_profile': escort_profile,
                'completion_percentage': escort_profile.calculate_completion_percentage(),
                'next_incomplete_section': escort_profile.get_next_incomplete_section(),
            })
        except:
            # Pas encore de profil escort
            pass
        
        # Ajouter les statistiques pour le dashboard
        from payments.services.wallet_service import WalletService
        from payments.services.rose_service import RoseService
        from main.models import UnicornFavorite
        from django.db.models import Count
        from django.utils import timezone
        from datetime import timedelta
        
        # Wallet balance
        wallet_service = WalletService()
        wallet_balance = wallet_service.get_balance(request.user)
        
        # Earnings (roses reçues)
        rose_service = RoseService()
        earnings_data = rose_service.get_earnings(request.user)
        
        # Fans count
        fans_count = UnicornFavorite.objects.filter(
            profile__user=request.user,
            profile__is_active=True
        ).count()
        
        # Messages non lus (si le système de chat existe)
        try:
            from main.models.chat import ChatConversation
            unread_messages = ChatConversation.objects.filter(
                recipient=request.user,
                is_read=False
            ).count()
        except:
            unread_messages = 0
        
        # Revenus des 30 derniers jours
        thirty_days_ago = timezone.now() - timedelta(days=30)
        from payments.models.rose_credit import RoseTransaction
        from payments.models.account_verification import CommissionSettings
        from decimal import Decimal
        
        recent_transactions = RoseTransaction.objects.filter(
            user=request.user,
            transaction_type__in=["receive", "earn"],
            status="completed",
            created_at__gte=thirty_days_ago
        )
        
        settings = CommissionSettings.get_active()
        monthly_earnings = Decimal('0.00')
        for trans in recent_transactions:
            roses = trans.net_amount if trans.net_amount > 0 else trans.amount
            monthly_earnings += Decimal(str(roses)) * settings.rose_to_usd_rate
        
        context.update({
            'wallet_balance': float(wallet_balance),
            'total_earnings': float(monthly_earnings),
            'fans_count': fans_count,
            'unread_messages': unread_messages,
            'total_roses_received': earnings_data.get('total_earned_roses', 0),
        })
            
    elif user_profile.account_type == 'agency':
        try:
            agency_profile = user_profile.agency_profile
            context.update({
                'agency_profile': agency_profile,
                'escorts_count': agency_profile.unicorn_profiles.filter(is_active=True).count(),
            })
        except:
            # Pas encore de profil agence
            pass
            
    elif user_profile.account_type == 'member':
        # Récupérer les favoris et avis via UnicornFavorite et UnicornReview
        from main.models import UnicornFavorite, UnicornReview
        
        favorites = UnicornFavorite.objects.filter(
            user=request.user,
            profile__is_active=True
        ).select_related('profile', 'profile__user')
        
        reviews = UnicornReview.objects.filter(
            reviewer=request.user,
            is_hidden=False
        ).select_related('profile', 'profile__user', 'reviewer')
        
        context.update({
            'favorites': favorites,
            'favorites_count': favorites.count(),
            'reviews': reviews,
            'reviews_count': reviews.count(),
        })
    
    # Charger le template approprié
    template_name = f"private_area/{user_profile.account_type}_dashboard.html"
    return render(request, template_name, context)