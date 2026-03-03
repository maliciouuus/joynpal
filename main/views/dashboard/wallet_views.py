from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponseRedirect
from decimal import Decimal
import logging
from payments.services.payment_factory import PaymentServiceFactory
from payments.services.wallet_service import WalletService
from payments.models import Payment, PaymentMethod

logger = logging.getLogger(__name__)

@login_required
def my_wallet(request):
    """Vue pour gérer le portefeuille de l utilisateur"""
    try:
        wallet_service = WalletService()
        wallet = wallet_service.get_or_create_wallet(request.user)
        
        # Traitement des dépôts
        if request.method == "POST":
            amount = Decimal(request.POST.get("amount", 0))
            provider = request.POST.get("provider", "couverture")
            
            if amount < Decimal("20.00"):
                messages.error(request, "Montant minimum: $20.00")
                return HttpResponseRedirect(request.path)
            
            # Créer le paiement
            factory = PaymentServiceFactory()
            result = factory.create_payment(
                provider=provider,
                amount=amount,
                user=request.user,
                email=request.user.email,
                description=f"Wallet deposit via {provider}"
            )
            
            if result["success"]:
                messages.success(request, "Paiement créé avec succès")
                return redirect(result["payment_url"])
            else:
                error_msg = result.get("error") or "Erreur inconnue"
                messages.error(request, f"Erreur: {error_msg}")
                return HttpResponseRedirect(request.path)
        
        context = {
            "wallet": wallet,
            "payment_methods": PaymentMethod.objects.filter(is_active=True),
            "min_amount": Decimal("20.00")
        }
        
        return render(request, "private_area/my_wallet.html", context)
        
    except Exception as e:
        logger.error(f"Erreur my_wallet: {str(e)}")
        messages.error(request, "Une erreur est survenue. Veuillez réessayer plus tard.")
        return redirect("main:private_area") 