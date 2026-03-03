"""
🧠 CHAT MONÉTISÉ - MODÈLES DE BASE DE DONNÉES
Architecture modulaire et scalable pour un système de chat par modèle
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
from main.models.unicorn.base import UnicornEscortProfile


class ChatConversation(models.Model):
    """
    Conversation entre un utilisateur et un modèle
    Chaque modèle = une instance de conversation autonome
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='chat_conversations',
        verbose_name="Utilisateur"
    )
    model_profile = models.ForeignKey(
        UnicornEscortProfile,
        on_delete=models.CASCADE,
        related_name='chat_conversations',
        verbose_name="Modèle"
    )
    
    # Statut de la conversation
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('archived', 'Archivée'),
        ('blocked', 'Bloquée'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active',
        verbose_name="Statut"
    )
    
    # Métadonnées
    last_message_at = models.DateTimeField(null=True, blank=True, verbose_name="Dernier message")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créée le")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Modifiée le")
    
    # Index pour performance
    class Meta:
        verbose_name = "Conversation de chat"
        verbose_name_plural = "Conversations de chat"
        unique_together = ['user', 'model_profile']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['model_profile', 'status']),
            models.Index(fields=['last_message_at']),
        ]
        ordering = ['-last_message_at', '-created_at']
    
    def __str__(self):
        return f"Chat: {self.user.username} ↔ {self.model_profile.escort_name}"
    
    def update_last_message(self):
        """Met à jour la date du dernier message"""
        self.last_message_at = timezone.now()
        self.save(update_fields=['last_message_at', 'updated_at'])


class ChatMessage(models.Model):
    """
    Message dans une conversation
    Supporte texte, médias, cadeaux, deals
    """
    conversation = models.ForeignKey(
        ChatConversation,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name="Conversation"
    )
    
    # Auteur du message
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_chat_messages',
        verbose_name="Expéditeur"
    )
    
    # Type de message
    MESSAGE_TYPE_CHOICES = [
        ('text', 'Texte'),
        ('media', 'Média'),
        ('gift', 'Cadeau'),
        ('deal', 'Deal'),
        ('system', 'Système'),
    ]
    message_type = models.CharField(
        max_length=20,
        choices=MESSAGE_TYPE_CHOICES,
        default='text',
        verbose_name="Type"
    )
    
    # Contenu
    content = models.TextField(blank=True, verbose_name="Contenu")
    
    # Pour les médias
    media_url = models.URLField(blank=True, null=True, verbose_name="URL média")
    media_type = models.CharField(
        max_length=50,
        blank=True,
        choices=[('image', 'Image'), ('video', 'Vidéo'), ('audio', 'Audio')],
        verbose_name="Type de média"
    )
    
    # Pour les médias privés verrouillés
    is_locked = models.BooleanField(default=False, verbose_name="Verrouillé")
    unlock_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Prix de déverrouillage"
    )
    is_unlocked = models.BooleanField(default=False, verbose_name="Déverrouillé")
    unlocked_at = models.DateTimeField(null=True, blank=True, verbose_name="Déverrouillé le")
    
    # Pour les cadeaux
    gift_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Montant du cadeau"
    )
    
    # Pour les deals
    deal = models.ForeignKey(
        'ChatDeal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='messages',
        verbose_name="Deal associé"
    )
    
    # Statut
    is_read = models.BooleanField(default=False, verbose_name="Lu")
    read_at = models.DateTimeField(null=True, blank=True, verbose_name="Lu le")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    
    class Meta:
        verbose_name = "Message de chat"
        verbose_name_plural = "Messages de chat"
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
            models.Index(fields=['sender', 'created_at']),
            models.Index(fields=['is_read', 'created_at']),
        ]
    
    def __str__(self):
        return f"Message {self.message_type} - {self.sender.username} - {self.created_at}"
    
    def mark_as_read(self):
        """Marque le message comme lu"""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=['is_read', 'read_at'])


class ChatDeal(models.Model):
    """
    Deal personnalisé (OnlyFans-style)
    Le modèle propose un contenu personnalisé à un prix
    """
    conversation = models.ForeignKey(
        ChatConversation,
        on_delete=models.CASCADE,
        related_name='deals',
        verbose_name="Conversation"
    )
    
    # Créateur du deal (le modèle)
    model_profile = models.ForeignKey(
        UnicornEscortProfile,
        on_delete=models.CASCADE,
        related_name='chat_deals',
        verbose_name="Modèle"
    )
    
    # Utilisateur destinataire
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_deals',
        verbose_name="Utilisateur"
    )
    
    # Détails du deal
    title = models.CharField(max_length=200, verbose_name="Titre")
    description = models.TextField(verbose_name="Description")
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Prix"
    )
    
    # Type de contenu (sans explicite, juste catégories)
    CONTENT_TYPE_CHOICES = [
        ('photo_set', 'Set de photos'),
        ('video', 'Vidéo'),
        ('custom', 'Contenu personnalisé'),
        ('other', 'Autre'),
    ]
    content_type = models.CharField(
        max_length=50,
        choices=CONTENT_TYPE_CHOICES,
        default='custom',
        verbose_name="Type de contenu"
    )
    
    # Statut du deal
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('accepted', 'Accepté'),
        ('paid', 'Payé'),
        ('completed', 'Complété'),
        ('cancelled', 'Annulé'),
        ('expired', 'Expiré'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Statut"
    )
    
    # Média livré (après paiement)
    delivered_media_url = models.URLField(blank=True, null=True, verbose_name="URL média livré")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    accepted_at = models.DateTimeField(null=True, blank=True, verbose_name="Accepté le")
    paid_at = models.DateTimeField(null=True, blank=True, verbose_name="Payé le")
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name="Complété le")
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name="Expire le")
    
    class Meta:
        verbose_name = "Deal de chat"
        verbose_name_plural = "Deals de chat"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['model_profile', 'status']),
            models.Index(fields=['status', 'created_at']),
        ]
    
    def __str__(self):
        return f"Deal: {self.title} - ${self.price} - {self.status}"
    
    def accept(self):
        """Accepte le deal"""
        if self.status == 'pending':
            self.status = 'accepted'
            self.accepted_at = timezone.now()
            self.save(update_fields=['status', 'accepted_at'])
    
    def mark_as_paid(self):
        """Marque le deal comme payé"""
        if self.status == 'accepted':
            self.status = 'paid'
            self.paid_at = timezone.now()
            self.save(update_fields=['status', 'paid_at'])
    
    def complete(self, media_url=None):
        """Complète le deal et livre le média"""
        if self.status == 'paid':
            self.status = 'completed'
            self.completed_at = timezone.now()
            if media_url:
                self.delivered_media_url = media_url
            self.save(update_fields=['status', 'completed_at', 'delivered_media_url'])


class ChatController(models.Model):
    """
    Chat Controller - Le cerveau qui décide qui répond (humain/IA/hybride)
    Chaque modèle a son propre controller
    """
    model_profile = models.OneToOneField(
        UnicornEscortProfile,
        on_delete=models.CASCADE,
        related_name='chat_controller',
        verbose_name="Modèle"
    )
    
    # Mode de réponse
    MODE_CHOICES = [
        ('human', 'Humain uniquement'),
        ('ai', 'IA uniquement'),
        ('hybrid', 'Hybride (IA + humain)'),
        ('auto', 'Automatique'),
    ]
    mode = models.CharField(
        max_length=20,
        choices=MODE_CHOICES,
        default='hybrid',
        verbose_name="Mode"
    )
    
    # Chatteurs humains assignés
    human_chatters = models.ManyToManyField(
        User,
        blank=True,
        related_name='managed_chat_controllers',
        verbose_name="Chatteurs humains",
        help_text="Utilisateurs autorisés à répondre pour ce modèle"
    )
    
    # Configuration IA (JSON)
    ai_config = models.JSONField(
        default=dict,
        blank=True,
        verbose_name="Configuration IA",
        help_text="Persona, règles, limites pour l'IA"
    )
    
    # Règles business
    auto_offer_media = models.BooleanField(
        default=False,
        verbose_name="Proposer médias automatiquement"
    )
    auto_offer_deals = models.BooleanField(
        default=False,
        verbose_name="Proposer deals automatiquement"
    )
    min_message_count_for_deal = models.IntegerField(
        default=10,
        verbose_name="Nombre min de messages avant deal"
    )
    
    # Prix par défaut
    default_media_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('10.00'),
        verbose_name="Prix média par défaut"
    )
    
    # Activation du chat
    is_chat_enabled = models.BooleanField(
        default=True,
        verbose_name="Chat activé",
        help_text="Si désactivé, les clients ne pourront pas envoyer de messages"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Modifié le")
    
    class Meta:
        verbose_name = "Chat Controller"
        verbose_name_plural = "Chat Controllers"
    
    def __str__(self):
        return f"Controller: {self.model_profile.escort_name} - {self.mode}"
    
    def get_ai_persona(self):
        """Retourne la configuration IA"""
        return self.ai_config.get('persona', {
            'tone': 'friendly',
            'style': 'flirty',
            'premium': True
        })
    
    def should_use_ai(self, conversation):
        """Décide si on doit utiliser l'IA pour cette conversation"""
        if self.mode == 'ai':
            return True
        elif self.mode == 'human':
            return False
        elif self.mode == 'hybrid':
            # Logique hybride : IA si pas de chatteur humain disponible
            return not self.human_chatters.filter(is_active=True).exists()
        return False


class ChatGift(models.Model):
    """
    Cadeau envoyé dans le chat
    """
    conversation = models.ForeignKey(
        ChatConversation,
        on_delete=models.CASCADE,
        related_name='gifts',
        verbose_name="Conversation"
    )
    
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_gifts',
        verbose_name="Expéditeur"
    )
    
    recipient = models.ForeignKey(
        UnicornEscortProfile,
        on_delete=models.CASCADE,
        related_name='received_gifts',
        verbose_name="Destinataire"
    )
    
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Montant"
    )
    
    message = models.TextField(blank=True, verbose_name="Message")
    
    # Transaction wallet associée
    transaction = models.ForeignKey(
        'payments.WalletTransaction',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='chat_gifts',
        verbose_name="Transaction"
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    
    class Meta:
        verbose_name = "Cadeau de chat"
        verbose_name_plural = "Cadeaux de chat"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['sender', 'created_at']),
            models.Index(fields=['recipient', 'created_at']),
        ]
    
    def __str__(self):
        return f"Cadeau: ${self.amount} - {self.sender.username} → {self.recipient.escort_name}"

