"""
🧠 CHAT CONTROLLER SERVICE
Le cerveau qui décide qui répond (humain/IA/hybride)
"""

import logging
from typing import Dict, Any, Optional
from django.contrib.auth.models import User
from main.models.chat import ChatConversation, ChatMessage, ChatController
from main.models.unicorn.base import UnicornEscortProfile

logger = logging.getLogger(__name__)


class ChatControllerService:
    """
    Service pour gérer le Chat Controller
    Décide automatiquement qui répond (humain/IA/hybride)
    """
    
    def __init__(self):
        self.logger = logger
    
    def get_or_create_controller(self, model_profile: UnicornEscortProfile) -> ChatController:
        """Obtenir ou créer un Chat Controller pour un modèle"""
        controller, created = ChatController.objects.get_or_create(
            model_profile=model_profile,
            defaults={
                'mode': 'hybrid',
                'ai_config': {
                    'persona': {
                        'tone': 'friendly',
                        'style': 'flirty',
                        'premium': True
                    },
                    'goal': 'engagement + upsell',
                    'limits': []
                }
            }
        )
        if created:
            self.logger.info(f"Chat Controller créé pour {model_profile.escort_name}")
        return controller
    
    def should_use_ai(self, conversation: ChatConversation) -> bool:
        """
        Détermine si on doit utiliser l'IA pour répondre
        """
        try:
            controller = conversation.model_profile.chat_controller
        except ChatController.DoesNotExist:
            controller = self.get_or_create_controller(conversation.model_profile)
        
        return controller.should_use_ai(conversation)
    
    def generate_ai_response(
        self,
        conversation: ChatConversation,
        user_message: ChatMessage
    ) -> Optional[str]:
        """
        Génère une réponse IA pour une conversation
        TODO: Intégrer avec OpenAI ou autre service IA
        """
        try:
            controller = conversation.model_profile.chat_controller
        except ChatController.DoesNotExist:
            controller = self.get_or_create_controller(conversation.model_profile)
        
        persona = controller.get_ai_persona()
        
        # TODO: Appel API IA réel
        # Pour l'instant, réponse basique
        responses = [
            "Merci pour ton message ! 😊",
            "C'est gentil de me parler ! 💕",
            "J'adore discuter avec toi ! ✨",
            "Tu es adorable ! 😘",
        ]
        
        # Logique basique : répondre selon le contexte
        if "bonjour" in user_message.content.lower() or "salut" in user_message.content.lower():
            return "Salut ! Comment ça va ? 😊"
        
        # TODO: Intégrer avec OpenAI API
        # response = openai_client.chat.completions.create(
        #     model="gpt-4",
        #     messages=[
        #         {"role": "system", "content": f"Tu es {conversation.model_profile.escort_name}. {persona}"},
        #         {"role": "user", "content": user_message.content}
        #     ]
        # )
        # return response.choices[0].message.content
        
        return responses[0]  # Placeholder
    
    def process_new_message(
        self,
        conversation: ChatConversation,
        user_message: ChatMessage
    ) -> Optional[ChatMessage]:
        """
        Traite un nouveau message utilisateur
        Génère une réponse automatique si nécessaire (IA ou humain)
        """
        if not self.should_use_ai(conversation):
            # Mode humain : pas de réponse automatique
            self.logger.info(f"Mode humain pour {conversation.model_profile.escort_name} - pas de réponse auto")
            return None
        
        # Générer une réponse IA
        ai_response = self.generate_ai_response(conversation, user_message)
        
        if not ai_response:
            return None
        
        # Créer le message de réponse
        response_message = ChatMessage.objects.create(
            conversation=conversation,
            sender=conversation.model_profile.user,
            message_type='text',
            content=ai_response,
        )
        
        conversation.update_last_message()
        
        self.logger.info(f"Réponse IA générée pour conversation {conversation.id}")
        
        return response_message
    
    def should_offer_media(self, conversation: ChatConversation) -> bool:
        """
        Détermine si on doit proposer un média automatiquement
        """
        try:
            controller = conversation.model_profile.chat_controller
        except ChatController.DoesNotExist:
            return False
        
        if not controller.auto_offer_media:
            return False
        
        # Vérifier le nombre de messages
        message_count = conversation.messages.filter(sender=conversation.user).count()
        
        # Proposer après X messages
        return message_count >= 5
    
    def should_offer_deal(self, conversation: ChatConversation) -> bool:
        """
        Détermine si on doit proposer un deal automatiquement
        """
        try:
            controller = conversation.model_profile.chat_controller
        except ChatController.DoesNotExist:
            return False
        
        if not controller.auto_offer_deals:
            return False
        
        # Vérifier le nombre de messages
        message_count = conversation.messages.filter(sender=conversation.user).count()
        
        return message_count >= controller.min_message_count_for_deal
    
    def create_auto_deal(
        self,
        conversation: ChatConversation,
        title: str,
        description: str,
        price: float
    ) -> Optional[ChatMessage]:
        """
        Crée automatiquement un deal et l'envoie dans la conversation
        """
        from main.models.chat import ChatDeal
        
        deal = ChatDeal.objects.create(
            conversation=conversation,
            model_profile=conversation.model_profile,
            user=conversation.user,
            title=title,
            description=description,
            price=price,
            status='pending',
        )
        
        message = ChatMessage.objects.create(
            conversation=conversation,
            sender=conversation.model_profile.user,
            message_type='deal',
            content=f"J'ai quelque chose de spécial pour toi ! 😉 {title} - ${price}",
            deal=deal,
        )
        
        conversation.update_last_message()
        
        return message

