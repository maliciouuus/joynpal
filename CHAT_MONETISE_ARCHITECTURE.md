# 🧠 CHAT MONÉTISÉ - Architecture Complète

## Vue d'ensemble

Système de chat monétisé modulaire et scalable, où **chaque modèle = une entité chat autonome** avec son propre chat, règles, prix et opérateurs (humains/IA).

## 🏗️ Architecture

### 1. Modèles de Base de Données

#### `ChatConversation`
- Conversation entre un utilisateur et un modèle
- Une conversation unique par paire (user, model_profile)
- Statut : active, archived, blocked

#### `ChatMessage`
- Messages dans une conversation
- Types : text, media, gift, deal, system
- Support médias verrouillés avec prix de déverrouillage
- Support cadeaux avec montant

#### `ChatDeal`
- Deals personnalisés (OnlyFans-style)
- Le modèle propose un contenu à un prix
- Statuts : pending → accepted → paid → completed
- Livraison de média après paiement

#### `ChatController`
- Le cerveau qui décide qui répond (humain/IA/hybride)
- Configuration par modèle
- Modes : human, ai, hybrid, auto
- Règles business (auto-offer media/deals)

#### `ChatGift`
- Cadeaux envoyés dans le chat
- Montant + message optionnel
- Transaction wallet associée

### 2. API REST

Toutes les routes sont sous `/api/chat/` :

#### Conversations
- `GET /api/chat/conversations/` - Liste des conversations
- `GET /api/chat/conversations/{model_slug}/` - Détails d'une conversation
- `GET /api/chat/conversations/{conversation_id}/history/` - Historique

#### Messages
- `POST /api/chat/conversations/{conversation_id}/send-message/` - Envoyer un message texte
- `POST /api/chat/conversations/{conversation_id}/send-media/` - Envoyer un média
- `POST /api/chat/messages/{message_id}/unlock/` - Déverrouiller un média (paiement)

#### Cadeaux
- `POST /api/chat/conversations/{conversation_id}/send-gift/` - Envoyer un cadeau

#### Deals
- `POST /api/chat/conversations/{conversation_id}/create-deal/` - Créer un deal (modèle uniquement)
- `POST /api/chat/deals/{deal_id}/accept/` - Accepter un deal
- `POST /api/chat/deals/{deal_id}/pay/` - Payer un deal
- `POST /api/chat/deals/{deal_id}/complete/` - Compléter un deal (livrer média)

### 3. Services

#### `ChatControllerService`
- Gère le routing humain/IA
- Génère des réponses automatiques
- Décide quand proposer médias/deals

#### `ChatCommissionService`
- Distribution automatique des revenus
- 70% modèle, 30% plateforme
- Intégration avec le wallet existant

### 4. Flux de Paiement

1. **Déverrouillage média** :
   - Utilisateur paie → Wallet déduit
   - Commission distribuée (70/30)
   - Média déverrouillé

2. **Cadeau** :
   - Utilisateur envoie cadeau → Wallet déduit
   - Commission distribuée (70/30)
   - Message cadeau créé

3. **Deal** :
   - Modèle propose deal
   - Utilisateur accepte
   - Utilisateur paie → Wallet déduit
   - Commission distribuée (70/30)
   - Modèle livre le média
   - Deal complété

## 🚀 Prochaines Étapes

### MVP (Priorité 1)
- [x] Modèles de base de données
- [x] API REST complète
- [x] Service de commission
- [x] Chat Controller (structure)
- [ ] Interface utilisateur (frontend)
- [ ] WebSocket pour temps réel (Django Channels)

### Phase 2
- [ ] Intégration IA (OpenAI/autre)
- [ ] Dashboard pour chatteurs humains
- [ ] Notifications en temps réel
- [ ] Analytics et reporting

### Phase 3
- [ ] Appels vidéo (optionnel)
- [ ] Live streaming (optionnel)
- [ ] White-label API

## 📝 Notes Techniques

### Commission
- Taux configurable dans `ChatCommissionService`
- Distribution automatique via wallet
- Transactions tracées dans `WalletTransaction`

### Chat Controller
- Mode par défaut : `hybrid`
- Configuration IA en JSON
- Persona configurable par modèle

### Sécurité
- Toutes les routes nécessitent authentification
- Vérification des permissions (modèle peut créer deals, etc.)
- Transactions atomiques pour les paiements

## 🔌 Intégration Future

### WebSocket (Django Channels)
Pour le chat temps réel, ajouter :
```python
# routing.py
from channels.routing import URLRouter
from main.consumers import ChatConsumer

websocket_urlpatterns = [
    path('ws/chat/<int:conversation_id>/', ChatConsumer.as_asgi()),
]
```

### IA
Intégrer dans `ChatControllerService.generate_ai_response()` :
```python
# Exemple avec OpenAI
response = openai_client.chat.completions.create(
    model="gpt-4",
    messages=[
        {"role": "system", "content": persona},
        {"role": "user", "content": user_message.content}
    ]
)
```

## 📊 Exemple d'Utilisation

### Créer une conversation
```bash
POST /api/chat/conversations/model-slug/
```

### Envoyer un message
```bash
POST /api/chat/conversations/123/send-message/
{
  "content": "Salut !"
}
```

### Envoyer un média verrouillé
```bash
POST /api/chat/conversations/123/send-media/
{
  "media_url": "https://...",
  "media_type": "image",
  "is_locked": true,
  "unlock_price": "10.00"
}
```

### Déverrouiller un média
```bash
POST /api/chat/messages/456/unlock/
```

### Créer un deal
```bash
POST /api/chat/conversations/123/create-deal/
{
  "title": "Set photos personnalisé",
  "description": "10 photos exclusives",
  "price": "50.00",
  "content_type": "photo_set"
}
```

## 🎯 Avantages vs OnlyFans

✅ **API-first** : Tout passe par API, même l'UI officielle  
✅ **Modulaire** : Chaque modèle = instance autonome  
✅ **IA plug-and-play** : Facile d'intégrer n'importe quel service IA  
✅ **Chatteurs humains** : Support natif pour opérateurs externes  
✅ **Deals custom** : Système flexible de deals personnalisés  
✅ **Monitoring** : Analytics et reporting intégrés  

