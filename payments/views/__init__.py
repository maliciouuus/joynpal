from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponseRedirect
from django.utils import timezone
from decimal import Decimal
import logging
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from ..services.payment_factory import PaymentServiceFactory
from ..services.wallet_service import WalletService
from ..services.rose_service import RoseService
from ..services.withdrawal_service import WithdrawalService
from ..models import Payment, PaymentMethod
from ..models.rose_credit import RoseCredit, RoseTransaction, RoseWithdrawal
from ..models.account_verification import AccountVerification, PayoutAccount, CommissionSettings

logger = logging.getLogger(__name__)

@login_required
def russian_payment_instructions(request):
    """Page d'instructions pour le paiement en roubles"""
    return render(request, "private_area/russian_payment_instructions.html")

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


@login_required
def rose_wallet(request):
    """Vue pour gérer le wallet de Roses"""
    try:
        rose_service = RoseService()
        withdrawal_service = WithdrawalService()
        
        # Obtenir ou créer le wallet de Roses
        rose_credit = rose_service.get_or_create_credit(request.user)
        
        # Calculer le solde en USD
        settings = CommissionSettings.get_active()
        usd_balance = Decimal(str(rose_credit.balance)) * settings.rose_to_usd_rate
        
        # Vérifier si l'utilisateur peut retirer
        can_withdraw_check = withdrawal_service.can_request_withdrawal(request.user)
        can_withdraw = can_withdraw_check.get("can_withdraw", False)
        
        # Obtenir la vérification de compte
        try:
            account_verification = AccountVerification.objects.get(user=request.user)
            account_verified = account_verification.is_verified()
        except AccountVerification.DoesNotExist:
            account_verification = None
            account_verified = False
        
        # Vérifier si le compte de retrait est configuré
        try:
            payout_account = PayoutAccount.objects.get(user=request.user)
            payout_configured = payout_account.is_active and payout_account.is_verified
        except PayoutAccount.DoesNotExist:
            payout_account = None
            payout_configured = False
        
        # Compter les retraits en attente
        pending_withdrawals = RoseWithdrawal.objects.filter(
            user=request.user,
            status__in=["pending", "processing"]
        ).count()
        
        # Obtenir les transactions récentes
        recent_transactions = RoseTransaction.objects.filter(
            user=request.user
        ).order_by("-created_at")[:20]
        
        context = {
            "rose_credit": rose_credit,
            "usd_balance": usd_balance,
            "can_withdraw": can_withdraw,
            "account_verified": account_verified,
            "payout_configured": payout_configured,
            "pending_withdrawals": pending_withdrawals,
            "recent_transactions": recent_transactions,
        }
        
        return render(request, "payments/rose_wallet.html", context)
        
    except Exception as e:
        logger.error(f"Erreur rose_wallet: {str(e)}")
        messages.error(request, "Une erreur est survenue. Veuillez réessayer plus tard.")
        return redirect("main:private_area")


@login_required
def verification_and_payout(request):
    """Vue combinée pour la vérification KYC et la configuration du compte de retrait"""
    try:
        # Obtenir ou créer la vérification
        verification, created = AccountVerification.objects.get_or_create(
            user=request.user
        )
        
        # Vérifier si le compte est vérifié
        account_verified = verification.is_verified()
        
        # Obtenir ou créer le compte de retrait
        payout_account, created = PayoutAccount.objects.get_or_create(
            user=request.user
        )
        
        if request.method == "POST":
            form_type = request.POST.get("form_type")
            
            if form_type == "verification":
                # Traitement du formulaire de vérification
                verification.full_name = request.POST.get("full_name", "")
                verification.date_of_birth = request.POST.get("date_of_birth") or None
                verification.country = request.POST.get("country", "")
                verification.city = request.POST.get("city", "")
                verification.address = request.POST.get("address", "")
                verification.id_document_type = request.POST.get("id_document_type", "")
                
                # Upload des fichiers vers Supabase
                from main.services.supabase_storage import SupabaseStorageService
                storage_service = SupabaseStorageService()
                
                # Upload ID document front
                if 'id_document_front' in request.FILES:
                    try:
                        file = request.FILES['id_document_front']
                        file_path = storage_service.generate_file_path(
                            profile_id=request.user.id,
                            media_type='kyc',
                            file_name=file.name
                        )
                        # Utiliser le bucket escort-verification (privé)
                        result = storage_service.upload_file(
                            file=file,
                            profile_id=request.user.id,
                            media_type='kyc',
                            file_name=f"id_front_{file.name}"
                        )
                        if result.get('success') and result.get('data') and result['data'].get('supabase_url'):
                            verification.id_document_front = result['data']['supabase_url']
                    except Exception as e:
                        logger.error(f"Erreur upload ID front: {str(e)}")
                        messages.error(request, f"Erreur lors de l'upload du document recto: {str(e)}")
                
                # Upload ID document back
                if 'id_document_back' in request.FILES:
                    try:
                        file = request.FILES['id_document_back']
                        result = storage_service.upload_file(
                            file=file,
                            profile_id=request.user.id,
                            media_type='kyc',
                            file_name=f"id_back_{file.name}"
                        )
                        if result.get('success') and result.get('data') and result['data'].get('supabase_url'):
                            verification.id_document_back = result['data']['supabase_url']
                    except Exception as e:
                        logger.error(f"Erreur upload ID back: {str(e)}")
                        messages.error(request, f"Erreur lors de l'upload du document verso: {str(e)}")
                
                # Upload selfie with ID
                if 'selfie_with_id' in request.FILES:
                    try:
                        file = request.FILES['selfie_with_id']
                        result = storage_service.upload_file(
                            file=file,
                            profile_id=request.user.id,
                            media_type='kyc',
                            file_name=f"selfie_{file.name}"
                        )
                        if result.get('success') and result.get('data') and result['data'].get('supabase_url'):
                            verification.selfie_with_id = result['data']['supabase_url']
                    except Exception as e:
                        logger.error(f"Erreur upload selfie: {str(e)}")
                        messages.error(request, f"Erreur lors de l'upload du selfie: {str(e)}")
                
                if verification.status == "not_started":
                    verification.status = "pending"
                    verification.submitted_at = timezone.now()
                
                verification.save()
                messages.success(request, "Vérification soumise avec succès. En attente de validation.")
                return redirect("payments:verification_and_payout")
                
            elif form_type == "payout":
                # Vérifier que le compte est vérifié
                if not account_verified:
                    messages.warning(request, "Vous devez compléter la vérification de compte avant de configurer votre compte de retrait.")
                    return redirect("payments:verification_and_payout")
                
                # Traitement du formulaire de payout
                payout_account.payment_method = request.POST.get("payment_method", "bank_transfer")
                
                if payout_account.payment_method == "bank_transfer":
                    payout_account.bank_account_holder = request.POST.get("bank_account_holder", "")
                    payout_account.bank_iban = request.POST.get("bank_iban", "")
                    payout_account.bank_swift = request.POST.get("bank_swift", "")
                    payout_account.bank_name = request.POST.get("bank_name", "")
                    payout_account.bank_address = request.POST.get("bank_address", "")
                    payout_account.bank_country = request.POST.get("bank_country", "")
                    # Réinitialiser les champs crypto
                    payout_account.crypto_wallet_address = ""
                    payout_account.crypto_type = ""
                    payout_account.crypto_network = ""
                else:  # crypto
                    payout_account.crypto_type = request.POST.get("crypto_type", "")
                    payout_account.crypto_network = request.POST.get("crypto_network", "")
                    payout_account.crypto_wallet_address = request.POST.get("crypto_wallet_address", "")
                    # Réinitialiser les champs bancaires
                    payout_account.bank_account_holder = ""
                    payout_account.bank_iban = ""
                    payout_account.bank_swift = ""
                    payout_account.bank_name = ""
                    payout_account.bank_address = ""
                    payout_account.bank_country = ""
                
                # Le compte doit être vérifié par l'admin avant d'être actif
                payout_account.is_active = False
                payout_account.is_verified = False
                
                payout_account.save()
                messages.success(request, "Compte de retrait configuré. En attente de vérification par l'administrateur.")
                return redirect("payments:verification_and_payout")
        
        context = {
            "verification": verification,
            "payout_account": payout_account,
            "account_verified": account_verified,
        }
        
        return render(request, "payments/kyc_verification.html", context)
        
    except Exception as e:
        logger.error(f"Erreur verification_and_payout: {str(e)}")
        messages.error(request, "Une erreur est survenue. Veuillez réessayer plus tard.")
        return redirect("main:private_area")


@login_required
def clients_tracking(request):
    """Vue pour que les filles trackent leurs clients et leurs dépenses"""
    try:
        from django.db.models import Sum, Count, Max
        from django.utils import timezone
        from datetime import timedelta
        
        # Vérifier que l'utilisateur est une fille/agence
        if not hasattr(request.user, 'user_profile') or request.user.user_profile.account_type not in ['escort', 'agency']:
            messages.error(request, "This page is only available for models and agencies.")
            return redirect("main:private_area")
        
        # Obtenir toutes les transactions où l'utilisateur est le destinataire (Roses)
        from ..models.rose_credit import RoseTransaction
        from django.contrib.auth.models import User
        
        received_transactions = RoseTransaction.objects.filter(
            recipient=request.user,
            transaction_type='receive',
            status='completed'
        ).select_related('user', 'recipient', 'conversation')
        
        # Obtenir les paiements via liens de paiement
        from ..models.payment_link import PaymentLink
        from ..models import Payment
        payment_links_used = PaymentLink.objects.filter(
            creator=request.user,
            status='used',
            payment__isnull=False
        ).select_related('payment', 'payment__user')
        
        # Grouper par client
        clients_data = []
        clients_dict = {}
        
        # Traiter les transactions roses
        for trans in received_transactions:
            client = trans.user  # Le client qui a envoyé
            if client.id not in clients_dict:
                clients_dict[client.id] = {
                    'client': client,
                    'total_roses': 0,
                    'total_spent': Decimal('0.00'),
                    'transactions': [],
                    'payment_links': [],
                    'last_activity': trans.created_at
                }
            
            clients_dict[client.id]['total_roses'] += trans.amount
            # Convertir roses en USD (utiliser net_amount si disponible)
            from ..models.account_verification import CommissionSettings
            settings = CommissionSettings.get_active()
            roses_for_conversion = trans.net_amount if trans.net_amount > 0 else trans.amount
            usd_amount = Decimal(str(roses_for_conversion)) * settings.rose_to_usd_rate
            clients_dict[client.id]['total_spent'] += usd_amount
            clients_dict[client.id]['transactions'].append({
                'type': 'roses',
                'transaction': trans,
                'amount_usd': float(usd_amount),
                'roses': trans.amount,
                'date': trans.created_at,
                'description': trans.description
            })
            
            if trans.created_at > clients_dict[client.id]['last_activity']:
                clients_dict[client.id]['last_activity'] = trans.created_at
        
        # Traiter les paiements via liens
        for payment_link in payment_links_used:
            if payment_link.payment and payment_link.payment.user:
                client = payment_link.payment.user
                if client.id not in clients_dict:
                    clients_dict[client.id] = {
                        'client': client,
                        'total_roses': 0,
                        'total_spent': Decimal('0.00'),
                        'transactions': [],
                        'payment_links': [],
                        'last_activity': payment_link.used_at or payment_link.payment.created_at
                    }
                
                # Calculer le montant net (après commission)
                settings = CommissionSettings.get_active()
                commission_percent = settings.send_commission_percent
                commission_amount = (payment_link.amount * commission_percent) / Decimal("100.00")
                net_amount = payment_link.amount - commission_amount
                
                clients_dict[client.id]['total_spent'] += net_amount
                clients_dict[client.id]['payment_links'].append({
                    'type': 'payment_link',
                    'payment_link': payment_link,
                    'payment': payment_link.payment,
                    'amount_usd': float(net_amount),
                    'gross_amount': float(payment_link.amount),
                    'commission': float(commission_amount),
                    'date': payment_link.used_at or payment_link.payment.created_at,
                    'description': f"Paiement via lien: {payment_link.title or payment_link.link_id}"
                })
                clients_dict[client.id]['transactions'].append({
                    'type': 'payment_link',
                    'payment_link': payment_link,
                    'payment': payment_link.payment,
                    'amount_usd': float(net_amount),
                    'gross_amount': float(payment_link.amount),
                    'commission': float(commission_amount),
                    'date': payment_link.used_at or payment_link.payment.created_at,
                    'description': f"Paiement via lien: {payment_link.title or payment_link.link_id}"
                })
                
                payment_date = payment_link.used_at or payment_link.payment.created_at
                if payment_date > clients_dict[client.id]['last_activity']:
                    clients_dict[client.id]['last_activity'] = payment_date
        
        # Convertir en liste et trier par total dépensé
        clients_data = sorted(clients_dict.values(), key=lambda x: float(x['total_spent']), reverse=True)
        
        # Convertir Decimal en float pour le template et trier les transactions par date
        import json
        from django.utils.dateformat import format
        for client_data in clients_data:
            client_data['total_spent'] = float(client_data['total_spent'])
            # Trier les transactions par date (plus récentes en premier)
            client_data['transactions'].sort(key=lambda x: x['date'], reverse=True)
            
            # Préparer les transactions pour JSON (sérialiser les dates)
            transactions_json = []
            for trans in client_data['transactions']:
                trans_json = {
                    'type': trans['type'],
                    'amount_usd': trans['amount_usd'],
                    'date': trans['date'].strftime('%Y-%m-%d %H:%M') if hasattr(trans['date'], 'strftime') else str(trans['date']),
                    'description': trans['description']
                }
                if trans['type'] == 'roses':
                    trans_json['roses'] = trans['roses']
                elif trans['type'] == 'payment_link':
                    trans_json['gross_amount'] = trans['gross_amount']
                    trans_json['commission'] = trans['commission']
                transactions_json.append(trans_json)
            
            client_data['transactions_json'] = json.dumps(transactions_json)
        
        # Calculer les stats
        total_clients = len(clients_data)
        total_earnings = sum(float(c['total_spent']) for c in clients_data)
        total_roses_received = sum(c['total_roses'] for c in clients_data)
        
        # Clients actifs (7 derniers jours)
        seven_days_ago = timezone.now() - timedelta(days=7)
        active_clients = len([c for c in clients_data if c['last_activity'] >= seven_days_ago])
        
        # Obtenir les liens de paiement de l'utilisateur
        from ..models.payment_link import PaymentLink
        payment_links = PaymentLink.objects.filter(creator=request.user).order_by('-created_at')[:10]
        
        context = {
            "clients_data": clients_data,
            "total_clients": total_clients,
            "total_earnings": total_earnings,
            "total_roses_received": total_roses_received,
            "active_clients": active_clients,
            "payment_links": payment_links,
        }
        
        return render(request, "payments/clients_tracking.html", context)
        
    except Exception as e:
        logger.error(f"Erreur clients_tracking: {str(e)}")
        messages.error(request, "Une erreur est survenue. Veuillez réessayer plus tard.")
        return redirect("main:private_area")


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def quick_send_roses(request):
    """API pour envoyer rapidement des roses depuis le profil ou le chat"""
    try:
        from ..services.rose_service import RoseService
        from django.contrib.auth.models import User
        
        # Vérifier que l'utilisateur est un membre (pas escort/agency)
        if not hasattr(request.user, 'user_profile') or request.user.user_profile.account_type != 'member':
            return Response(
                {'error': 'Only members can send roses. Please create a member account.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        recipient_id = request.data.get('recipient_id')
        roses_amount = int(request.data.get('roses_amount', 0))
        conversation_id = request.data.get('conversation_id')
        description = request.data.get('description', '')
        
        if not recipient_id or roses_amount <= 0:
            return Response(
                {'error': 'Invalid parameters'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        recipient = User.objects.get(id=recipient_id)
        
        # Vérifier que le destinataire est une escort/agency
        if not hasattr(recipient, 'user_profile') or recipient.user_profile.account_type not in ['escort', 'agency']:
            return Response(
                {'error': 'Invalid recipient'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        rose_service = RoseService()
        
        result = rose_service.send_roses(
            sender=request.user,
            recipient=recipient,
            roses_amount=roses_amount,
            conversation_id=conversation_id,
            description=description or f"Quick send {roses_amount} roses"
        )
        
        if result.get('success'):
            return Response({
                'success': True,
                'transaction_id': result.get('transaction_id'),
                'message': f'Successfully sent {roses_amount} roses!'
            })
        else:
            return Response(
                {'error': result.get('error', 'Failed to send roses')},
                status=status.HTTP_400_BAD_REQUEST
            )
            
    except User.DoesNotExist:
        return Response(
            {'error': 'Recipient not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Erreur quick_send_roses: {str(e)}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@login_required
def request_withdrawal(request):
    """Vue pour demander un retrait de Roses"""
    try:
        withdrawal_service = WithdrawalService()
        rose_service = RoseService()
        
        # Vérifier si l'utilisateur peut retirer
        can_withdraw_check = withdrawal_service.can_request_withdrawal(request.user)
        
        if not can_withdraw_check.get("can_withdraw", False):
            reason = can_withdraw_check.get("reason", "Unknown reason")
            messages.error(request, f"Vous ne pouvez pas retirer pour le moment: {reason}")
            return redirect("payments:rose_wallet")
        
        if request.method == "POST":
            roses_amount = int(request.POST.get("roses_amount", 0))
            
            if roses_amount <= 0:
                messages.error(request, "Le montant doit être supérieur à 0")
                return redirect("payments:request_withdrawal")
            
            # Créer la demande de retrait
            result = withdrawal_service.request_withdrawal(
                user=request.user,
                roses_amount=roses_amount
            )
            
            if result.get("success"):
                messages.success(request, "Demande de retrait créée avec succès. En attente de traitement.")
                return redirect("payments:rose_wallet")
            else:
                error_msg = result.get("error", "Erreur inconnue")
                messages.error(request, f"Erreur: {error_msg}")
                return redirect("payments:request_withdrawal")
        
        # Obtenir le wallet de Roses
        rose_credit = rose_service.get_or_create_credit(request.user)
        settings = CommissionSettings.get_active()
        
        # Calculer les montants pour affichage
        min_withdrawal = settings.min_withdrawal_roses
        max_withdrawal = rose_credit.balance
        
        context = {
            "rose_credit": rose_credit,
            "min_withdrawal": min_withdrawal,
            "max_withdrawal": max_withdrawal,
            "conversion_rate": settings.rose_to_usd_rate,
        }
        
        return render(request, "payments/request_withdrawal.html", context)
        
    except Exception as e:
        logger.error(f"Erreur request_withdrawal: {str(e)}")
        messages.error(request, "Une erreur est survenue. Veuillez réessayer plus tard.")
        return redirect("payments:rose_wallet")


@login_required
@api_view(['POST'])
def create_payment_link(request):
    """API pour créer un lien de paiement"""
    try:
        # Vérifier que l'utilisateur est une fille/agence
        if not hasattr(request.user, 'user_profile') or request.user.user_profile.account_type not in ['escort', 'agency']:
            return JsonResponse({
                'success': False,
                'error': 'Seules les filles et agences peuvent créer des liens de paiement.'
            }, status=403)
        
        from ..models.payment_link import PaymentLink
        from decimal import Decimal
        
        # Récupérer les données
        amount = Decimal(request.POST.get('amount', 0))
        gift_type = request.POST.get('gift_type', 'support')
        title = request.POST.get('title', '')
        description = request.POST.get('description', '')
        personal_goal_description = request.POST.get('personal_goal_description', '')
        expires_days = request.POST.get('expires_days', None)
        
        # Validation
        if amount <= 0:
            return JsonResponse({
                'success': False,
                'error': 'Le montant doit être supérieur à 0.'
            }, status=400)
        
        if amount > Decimal('10000.00'):
            return JsonResponse({
                'success': False,
                'error': 'Le montant maximum est de $10,000.'
            }, status=400)
        
        # Créer le lien
        payment_link = PaymentLink.objects.create(
            creator=request.user,
            amount=amount,
            gift_type=gift_type,
            title=title,
            description=description,
            personal_goal_description=personal_goal_description if gift_type == 'personal_goal' else '',
            status='active'
        )
        
        # Ajouter expiration si spécifiée
        if expires_days:
            from django.utils import timezone
            from datetime import timedelta
            payment_link.expires_at = timezone.now() + timedelta(days=int(expires_days))
            payment_link.save()
        
        return JsonResponse({
            'success': True,
            'link_id': payment_link.link_id,
            'payment_url': payment_link.get_payment_url(),
            'amount': str(payment_link.amount),
            'title': payment_link.title,
            'gift_type': payment_link.gift_type,
        })
        
    except Exception as e:
        logger.error(f"Erreur création lien paiement: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Une erreur est survenue lors de la création du lien.'
        }, status=500)


def payment_link_page(request, link_id):
    """Page pour afficher et payer via un lien de paiement (accessible sans login pour le client)"""
    try:
        from ..models.payment_link import PaymentLink
        
        payment_link = PaymentLink.objects.get(link_id=link_id)
        
        # Vérifier si le lien est actif
        if not payment_link.is_active():
            return render(request, 'payments/payment_link_expired.html', {
                'payment_link': payment_link
            })
        
        # Si c'est une requête POST, traiter le paiement
        if request.method == 'POST':
            # Vérifier que l'utilisateur est connecté
            if not request.user.is_authenticated:
                messages.error(request, 'Vous devez être connecté pour effectuer un paiement.')
                return redirect('main:login')
            
            provider = request.POST.get('provider', 'couverture')
            
            # Créer le paiement
            from ..services.payment_factory import PaymentServiceFactory
            factory = PaymentServiceFactory()
            
            result = factory.create_payment(
                provider=provider,
                amount=payment_link.amount,
                user=request.user,
                email=request.user.email,
                description=payment_link.title or f"Payment via link: {link_id}",
                redirect_url=request.build_absolute_uri(f'/pay/{link_id}/success/'),
                metadata={
                    'payment_link_id': link_id,
                    'recipient_id': payment_link.creator.id,
                }
            )
            
            if result.get('success'):
                # Mettre à jour le lien avec le paiement
                from ..models import Payment
                payment = Payment.objects.get(order_id=result['order_id'])
                payment_link.payment = payment
                payment_link.save()
                
                # Rediriger vers la page de paiement
                return redirect(result.get('payment_url', '/'))
            else:
                messages.error(request, result.get('error', 'Erreur lors de la création du paiement.'))
        
        context = {
            'payment_link': payment_link,
        }
        
        return render(request, 'payments/payment_link_page.html', context)
        
    except PaymentLink.DoesNotExist:
        messages.error(request, 'Lien de paiement introuvable.')
        return redirect('main:index')
    except Exception as e:
        logger.error(f"Erreur payment_link_page: {str(e)}")
        messages.error(request, 'Une erreur est survenue.')
        return redirect('main:index')
