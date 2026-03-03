"""
🧠 CHAT MONÉTISÉ - URLs
Routes API pour le système de chat
"""

from django.urls import path
from main.views import chat_api

app_name = 'chat'

urlpatterns = [
    # Conversations
    path('api/chat/conversations/', chat_api.get_conversations, name='get_conversations'),
    path('api/chat/conversations/<str:model_slug>/', chat_api.conversation_detail, name='conversation_detail'),
    path('api/chat/conversations/<int:conversation_id>/history/', chat_api.chat_history, name='chat_history'),
    
    # Messages
    path('api/chat/conversations/<int:conversation_id>/send-message/', chat_api.send_message, name='send_message'),
    path('api/chat/conversations/<int:conversation_id>/send-media/', chat_api.send_media, name='send_media'),
    path('api/chat/messages/<int:message_id>/unlock/', chat_api.unlock_media, name='unlock_media'),
    
    # Cadeaux
    path('api/chat/conversations/<int:conversation_id>/send-gift/', chat_api.send_gift, name='send_gift'),
    
    # Deals
    path('api/chat/conversations/<int:conversation_id>/create-deal/', chat_api.create_deal, name='create_deal'),
    path('api/chat/deals/<int:deal_id>/accept/', chat_api.accept_deal, name='accept_deal'),
    path('api/chat/deals/<int:deal_id>/pay/', chat_api.pay_deal, name='pay_deal'),
    path('api/chat/deals/<int:deal_id>/complete/', chat_api.complete_deal, name='complete_deal'),
    
    # Chat settings
    path('api/chat/toggle-chat-enabled/', chat_api.toggle_chat_enabled, name='toggle_chat_enabled'),
]

