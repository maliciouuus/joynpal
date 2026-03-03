"""
🧠 CHAT MONÉTISÉ - API REST
API propre et modulaire pour le système de chat
Tout passe par API, même l'UI officielle
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
from decimal import Decimal
import logging

from main.models.chat import (
    ChatConversation,
    ChatMessage,
    ChatDeal,
    ChatController,
    ChatGift,
)
from main.models.unicorn.base import UnicornEscortProfile
from payments.services.wallet_service import WalletService
from payments.models import WalletTransaction

logger = logging.getLogger(__name__)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_conversations(request):
    """
    GET /api/chat/conversations/
    Liste toutes les conversations de l'utilisateur
    """
    conversations = ChatConversation.objects.filter(
        user=request.user,
        status='active'
    ).select_related('model_profile', 'model_profile__user').order_by('-last_message_at')
    
    data = []
    for conv in conversations:
        last_message = conv.messages.last()
        unread_count = conv.messages.filter(is_read=False).exclude(sender=request.user).count()
        
        data.append({
            'id': conv.id,
            'model_id': conv.model_profile.id,
            'model_name': conv.model_profile.escort_name,
            'model_slug': conv.model_profile.slug,
            'last_message': {
                'content': last_message.content[:100] if last_message else '',
                'type': last_message.message_type if last_message else 'text',
                'created_at': last_message.created_at.isoformat() if last_message else None,
            } if last_message else None,
            'unread_count': unread_count,
            'last_message_at': conv.last_message_at.isoformat() if conv.last_message_at else None,
        })
    
    return Response({'conversations': data})


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def conversation_detail(request, model_slug):
    """
    GET /api/chat/conversations/{model_slug}/
    POST /api/chat/conversations/{model_slug}/
    
    Récupère ou crée une conversation avec un modèle
    """
    model_profile = get_object_or_404(UnicornEscortProfile, slug=model_slug, is_active=True)
    
    if request.method == 'GET':
        # Récupérer la conversation existante ou créer une nouvelle
        conversation, created = ChatConversation.objects.get_or_create(
            user=request.user,
            model_profile=model_profile,
            defaults={'status': 'active'}
        )
        
        # Récupérer les messages
        messages = conversation.messages.select_related('sender').order_by('created_at')
        
        messages_data = []
        for msg in messages:
            messages_data.append({
                'id': msg.id,
                'sender_id': msg.sender.id,
                'sender_username': msg.sender.username,
                'message_type': msg.message_type,
                'content': msg.content,
                'media_url': msg.media_url if msg.is_unlocked else None,
                'media_type': msg.media_type,
                'is_locked': msg.is_locked,
                'unlock_price': str(msg.unlock_price) if msg.unlock_price else None,
                'is_unlocked': msg.is_unlocked,
                'gift_amount': str(msg.gift_amount) if msg.gift_amount else None,
                'deal_id': msg.deal.id if msg.deal else None,
                'is_read': msg.is_read,
                'created_at': msg.created_at.isoformat(),
            })
        
        return Response({
            'conversation_id': conversation.id,
            'model_id': model_profile.id,
            'model_name': model_profile.escort_name,
            'messages': messages_data,
            'created': created,
        })
    
    elif request.method == 'POST':
        # Créer une nouvelle conversation
        conversation, created = ChatConversation.objects.get_or_create(
            user=request.user,
            model_profile=model_profile,
            defaults={'status': 'active'}
        )
        
        return Response({
            'conversation_id': conversation.id,
            'created': created,
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_message(request, conversation_id):
    """
    POST /api/chat/conversations/{conversation_id}/send-message/
    
    Envoie un message texte dans une conversation
    """
    conversation = get_object_or_404(
        ChatConversation,
        id=conversation_id,
        user=request.user
    )
    
    # Vérifier si le chat est activé pour ce modèle
    try:
        chat_controller = conversation.model_profile.chat_controller
        if not chat_controller.is_chat_enabled:
            return Response(
                {'error': 'Les messages sont désactivés pour ce modèle. Veuillez réessayer plus tard.'},
                status=status.HTTP_403_FORBIDDEN
            )
    except ChatController.DoesNotExist:
        # Si pas de controller, on crée un par défaut avec chat activé
        from main.models.chat import ChatController
        chat_controller = ChatController.objects.create(
            model_profile=conversation.model_profile,
            is_chat_enabled=True
        )
    
    content = request.data.get('content', '').strip()
    if not content:
        return Response(
            {'error': 'Le contenu du message est requis'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Créer le message
    message = ChatMessage.objects.create(
        conversation=conversation,
        sender=request.user,
        message_type='text',
        content=content,
    )
    
    # Mettre à jour la conversation
    conversation.update_last_message()
    
    # Déclencher le Chat Controller pour générer une réponse (IA/humain)
    from main.services.chat_controller_service import ChatControllerService
    controller_service = ChatControllerService()
    controller_service.process_new_message(conversation, message)
    
    return Response({
        'message_id': message.id,
        'created_at': message.created_at.isoformat(),
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_media(request, conversation_id):
    """
    POST /api/chat/conversations/{conversation_id}/send-media/
    
    Envoie un média (verrouillé ou non) dans une conversation
    """
    conversation = get_object_or_404(
        ChatConversation,
        id=conversation_id,
        user=request.user
    )
    
    # Vérifier si le chat est activé (sauf si c'est l'escort elle-même qui envoie)
    is_escort = conversation.model_profile.user == request.user
    if not is_escort:
        try:
            chat_controller = conversation.model_profile.chat_controller
            if not chat_controller.is_chat_enabled:
                return Response(
                    {'error': 'Les messages sont désactivés pour ce modèle. Veuillez réessayer plus tard.'},
                    status=status.HTTP_403_FORBIDDEN
                )
        except ChatController.DoesNotExist:
            # Si pas de controller, on crée un par défaut avec chat activé
            chat_controller = ChatController.objects.create(
                model_profile=conversation.model_profile,
                is_chat_enabled=True
            )
    
    media_url = request.data.get('media_url')
    media_type = request.data.get('media_type', 'image')
    is_locked = request.data.get('is_locked', False)
    unlock_price = request.data.get('unlock_price')
    
    if not media_url:
        return Response(
            {'error': 'L\'URL du média est requise'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Créer le message média
    message = ChatMessage.objects.create(
        conversation=conversation,
        sender=request.user,
        message_type='media',
        media_url=media_url,
        media_type=media_type,
        is_locked=is_locked,
        unlock_price=Decimal(unlock_price) if unlock_price else None,
    )
    
    conversation.update_last_message()
    
    return Response({
        'message_id': message.id,
        'is_locked': message.is_locked,
        'unlock_price': str(message.unlock_price) if message.unlock_price else None,
        'created_at': message.created_at.isoformat(),
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def unlock_media(request, message_id):
    """
    POST /api/chat/messages/{message_id}/unlock/
    
    Déverrouille un média privé (paiement requis)
    """
    message = get_object_or_404(
        ChatMessage,
        id=message_id,
        conversation__user=request.user,
        is_locked=True,
        is_unlocked=False
    )
    
    if not message.unlock_price:
        return Response(
            {'error': 'Ce média n\'a pas de prix de déverrouillage'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    wallet_service = WalletService()
    
    # Vérifier le solde
    balance = wallet_service.get_balance(request.user)
    if balance < message.unlock_price:
        return Response(
            {'error': 'Solde insuffisant', 'required': str(message.unlock_price), 'balance': str(balance)},
            status=status.HTTP_402_PAYMENT_REQUIRED
        )
    
    # Déduire les fonds
    with transaction.atomic():
        success = wallet_service.deduct_funds(
            request.user,
            message.unlock_price,
            f"Déverrouillage média chat - Message #{message.id}"
        )
        
        if not success:
            return Response(
                {'error': 'Échec du paiement'},
                status=status.HTTP_402_PAYMENT_REQUIRED
            )
        
        # Déverrouiller le média
        message.is_unlocked = True
        message.unlocked_at = timezone.now()
        message.save(update_fields=['is_unlocked', 'unlocked_at'])
        
        # Calculer et distribuer la commission (70% modèle, 30% plateforme)
        from main.services.chat_commission_service import ChatCommissionService
        commission_service = ChatCommissionService()
        commission_service.process_unlock_media_payment(
            model_user=message.conversation.model_profile.user,
            amount=message.unlock_price,
            message_id=message.id
        )
    
    return Response({
        'message_id': message.id,
        'unlocked': True,
        'unlocked_at': message.unlocked_at.isoformat(),
        'media_url': message.media_url,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_gift(request, conversation_id):
    """
    POST /api/chat/conversations/{conversation_id}/send-gift/
    
    Envoie un cadeau (tip) à un modèle
    """
    conversation = get_object_or_404(
        ChatConversation,
        id=conversation_id,
        user=request.user
    )
    
    # Vérifier si le chat est activé
    try:
        chat_controller = conversation.model_profile.chat_controller
        if not chat_controller.is_chat_enabled:
            return Response(
                {'error': 'Les messages sont désactivés pour ce modèle. Veuillez réessayer plus tard.'},
                status=status.HTTP_403_FORBIDDEN
            )
    except ChatController.DoesNotExist:
        # Si pas de controller, on crée un par défaut avec chat activé
        chat_controller = ChatController.objects.create(
            model_profile=conversation.model_profile,
            is_chat_enabled=True
        )
    
    amount = request.data.get('amount')
    gift_message = request.data.get('message', '')
    
    if not amount:
        return Response(
            {'error': 'Le montant est requis'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        amount = Decimal(str(amount))
    except (ValueError, TypeError):
        return Response(
            {'error': 'Montant invalide'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if amount <= 0:
        return Response(
            {'error': 'Le montant doit être positif'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    wallet_service = WalletService()
    
    # Vérifier le solde
    balance = wallet_service.get_balance(request.user)
    if balance < amount:
        return Response(
            {'error': 'Solde insuffisant', 'required': str(amount), 'balance': str(balance)},
            status=status.HTTP_402_PAYMENT_REQUIRED
        )
    
    # Traiter le cadeau
    with transaction.atomic():
        # Déduire les fonds
        success = wallet_service.deduct_funds(
            request.user,
            amount,
            f"Cadeau chat - {conversation.model_profile.escort_name}"
        )
        
        if not success:
            return Response(
                {'error': 'Échec du paiement'},
                status=status.HTTP_402_PAYMENT_REQUIRED
            )
        
        # Créer le cadeau
        gift = ChatGift.objects.create(
            conversation=conversation,
            sender=request.user,
            recipient=conversation.model_profile,
            amount=amount,
            message=gift_message,
        )
        
        # Créer le message cadeau
        message = ChatMessage.objects.create(
            conversation=conversation,
            sender=request.user,
            message_type='gift',
            content=gift_message or f"Cadeau de ${amount}",
            gift_amount=amount,
        )
        
        # Ajouter les fonds au wallet du modèle (70% après commission)
        from main.services.chat_commission_service import ChatCommissionService
        commission_service = ChatCommissionService()
        commission_service.process_gift_payment(
            model_user=conversation.model_profile.user,
            amount=amount,
            gift_id=gift.id
        )
        
        conversation.update_last_message()
    
    return Response({
        'gift_id': gift.id,
        'message_id': message.id,
        'amount': str(amount),
        'created_at': gift.created_at.isoformat(),
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_deal(request, conversation_id):
    """
    POST /api/chat/conversations/{conversation_id}/create-deal/
    
    Crée un deal personnalisé (seulement pour le modèle)
    """
    conversation = get_object_or_404(
        ChatConversation,
        id=conversation_id,
        model_profile__user=request.user  # Seulement le modèle peut créer un deal
    )
    
    title = request.data.get('title')
    description = request.data.get('description')
    price = request.data.get('price')
    content_type = request.data.get('content_type', 'custom')
    
    if not all([title, description, price]):
        return Response(
            {'error': 'Titre, description et prix sont requis'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        price = Decimal(str(price))
    except (ValueError, TypeError):
        return Response(
            {'error': 'Prix invalide'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Créer le deal
    deal = ChatDeal.objects.create(
        conversation=conversation,
        model_profile=conversation.model_profile,
        user=conversation.user,
        title=title,
        description=description,
        price=price,
        content_type=content_type,
        status='pending',
    )
    
    # Créer le message deal
    message = ChatMessage.objects.create(
        conversation=conversation,
        sender=request.user,
        message_type='deal',
        content=f"Deal proposé: {title} - ${price}",
        deal=deal,
    )
    
    conversation.update_last_message()
    
    return Response({
        'deal_id': deal.id,
        'message_id': message.id,
        'title': deal.title,
        'price': str(deal.price),
        'status': deal.status,
        'created_at': deal.created_at.isoformat(),
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def accept_deal(request, deal_id):
    """
    POST /api/chat/deals/{deal_id}/accept/
    
    Accepte un deal (l'utilisateur accepte)
    """
    deal = get_object_or_404(
        ChatDeal,
        id=deal_id,
        user=request.user,
        status='pending'
    )
    
    deal.accept()
    
    # Créer un message système
    ChatMessage.objects.create(
        conversation=deal.conversation,
        sender=request.user,
        message_type='system',
        content=f"Deal accepté: {deal.title}",
    )
    
    deal.conversation.update_last_message()
    
    return Response({
        'deal_id': deal.id,
        'status': deal.status,
        'accepted_at': deal.accepted_at.isoformat(),
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def pay_deal(request, deal_id):
    """
    POST /api/chat/deals/{deal_id}/pay/
    
    Paye un deal accepté
    """
    deal = get_object_or_404(
        ChatDeal,
        id=deal_id,
        user=request.user,
        status='accepted'
    )
    
    wallet_service = WalletService()
    
    # Vérifier le solde
    balance = wallet_service.get_balance(request.user)
    if balance < deal.price:
        return Response(
            {'error': 'Solde insuffisant', 'required': str(deal.price), 'balance': str(balance)},
            status=status.HTTP_402_PAYMENT_REQUIRED
        )
    
    # Payer le deal
    with transaction.atomic():
        success = wallet_service.deduct_funds(
            request.user,
            deal.price,
            f"Paiement deal: {deal.title}"
        )
        
        if not success:
            return Response(
                {'error': 'Échec du paiement'},
                status=status.HTTP_402_PAYMENT_REQUIRED
            )
        
        deal.mark_as_paid()
        
        # Créer un message système
        ChatMessage.objects.create(
            conversation=deal.conversation,
            sender=request.user,
            message_type='system',
            content=f"Deal payé: {deal.title} - ${deal.price}",
        )
        
        deal.conversation.update_last_message()
    
    return Response({
        'deal_id': deal.id,
        'status': deal.status,
        'paid_at': deal.paid_at.isoformat(),
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def complete_deal(request, deal_id):
    """
    POST /api/chat/deals/{deal_id}/complete/
    
    Complète un deal payé (livre le média) - seulement pour le modèle
    """
    deal = get_object_or_404(
        ChatDeal,
        id=deal_id,
        model_profile__user=request.user,
        status='paid'
    )
    
    media_url = request.data.get('media_url')
    
    if not media_url:
        return Response(
            {'error': 'L\'URL du média est requise'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    deal.complete(media_url=media_url)
    
    # Créer un message avec le média livré
    ChatMessage.objects.create(
        conversation=deal.conversation,
        sender=request.user,
        message_type='media',
        content=f"Contenu livré: {deal.title}",
        media_url=media_url,
        media_type='video',  # ou déterminer automatiquement
    )
    
    deal.conversation.update_last_message()
    
    return Response({
        'deal_id': deal.id,
        'status': deal.status,
        'completed_at': deal.completed_at.isoformat(),
        'media_url': deal.delivered_media_url,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_chat_enabled(request):
    """
    POST /api/chat/toggle-chat-enabled/
    
    Active ou désactive le chat pour l'escort connectée
    """
    try:
        # Vérifier que l'utilisateur a un profil
        if not hasattr(request.user, 'user_profile'):
            logger.error(f"User {request.user.id} has no user_profile")
            return Response(
                {'error': 'Profil utilisateur non trouvé'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Vérifier que l'utilisateur est une escort
        if request.user.user_profile.account_type != 'escort':
            logger.warning(f"User {request.user.id} is not an escort (type: {request.user.user_profile.account_type})")
            return Response(
                {'error': 'Accès réservé aux escorts'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Récupérer le profil escort (on accepte même si inactif pour cette fonctionnalité)
        try:
            escort_profile = UnicornEscortProfile.objects.get(user=request.user)
        except UnicornEscortProfile.DoesNotExist:
            logger.error(f"Escort profile not found for user {request.user.id} (username: {request.user.username})")
            return Response(
                {
                    'error': 'Profil escort non trouvé. Veuillez créer un profil d\'escort d\'abord.',
                    'details': 'Vous devez avoir un profil escort actif pour utiliser cette fonctionnalité.'
                },
                status=status.HTTP_404_NOT_FOUND
            )
        except UnicornEscortProfile.MultipleObjectsReturned:
            # Si plusieurs profils, prendre le premier actif ou le premier
            escort_profile = UnicornEscortProfile.objects.filter(user=request.user).first()
            logger.warning(f"Multiple escort profiles found for user {request.user.id}, using first one")
        
        # Récupérer ou créer le ChatController
        try:
            chat_controller = escort_profile.chat_controller
        except ChatController.DoesNotExist:
            logger.info(f"Creating ChatController for escort {escort_profile.id}")
            chat_controller = ChatController.objects.create(
                model_profile=escort_profile,
                is_chat_enabled=True
            )
        
        # Toggle l'état
        old_state = chat_controller.is_chat_enabled
        chat_controller.is_chat_enabled = not chat_controller.is_chat_enabled
        chat_controller.save(update_fields=['is_chat_enabled', 'updated_at'])
        
        logger.info(f"Chat toggled for escort {escort_profile.id}: {old_state} -> {chat_controller.is_chat_enabled}")
        
        return Response({
            'is_chat_enabled': chat_controller.is_chat_enabled,
            'message': 'Chat activé' if chat_controller.is_chat_enabled else 'Chat désactivé',
        })
    
    except Exception as e:
        logger.error(f"Error in toggle_chat_enabled: {str(e)}", exc_info=True)
        return Response(
            {'error': f'Erreur serveur: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def chat_history(request, conversation_id):
    """
    GET /api/chat/conversations/{conversation_id}/history/
    
    Récupère l'historique complet d'une conversation
    """
    conversation = get_object_or_404(
        ChatConversation,
        id=conversation_id,
        user=request.user
    )
    
    limit = int(request.GET.get('limit', 50))
    offset = int(request.GET.get('offset', 0))
    
    messages = conversation.messages.select_related('sender', 'deal').order_by('-created_at')[offset:offset+limit]
    
    messages_data = []
    for msg in reversed(messages):  # Inverser pour avoir l'ordre chronologique
        messages_data.append({
            'id': msg.id,
            'sender_id': msg.sender.id,
            'sender_username': msg.sender.username,
            'message_type': msg.message_type,
            'content': msg.content,
            'media_url': msg.media_url if msg.is_unlocked else None,
            'media_type': msg.media_type,
            'is_locked': msg.is_locked,
            'unlock_price': str(msg.unlock_price) if msg.unlock_price else None,
            'is_unlocked': msg.is_unlocked,
            'gift_amount': str(msg.gift_amount) if msg.gift_amount else None,
            'deal': {
                'id': msg.deal.id,
                'title': msg.deal.title,
                'price': str(msg.deal.price),
                'status': msg.deal.status,
            } if msg.deal else None,
            'is_read': msg.is_read,
            'created_at': msg.created_at.isoformat(),
        })
    
    return Response({
        'conversation_id': conversation.id,
        'messages': messages_data,
        'total': conversation.messages.count(),
    })

