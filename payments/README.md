# 💳 Module Payments - Architecture Modulaire

## 🏗️ Structure du Module

```
payments/
├── models/                 # Modèles de données
│   ├── payment.py         # Modèle de base Payment
│   ├── wallet.py          # Wallets et transactions
│   ├── btcpay_payment.py  # Paiements BTCPay
│   └── couverture_payment.py # Paiements Couverture
├── services/              # Services métier
│   ├── base_service.py    # Service de base abstrait
│   ├── btcpay_service.py  # Service BTCPay
│   ├── couverture_service.py # Service Couverture
│   ├── wallet_service.py  # Service wallets
│   └── payment_factory.py # Factory pattern
├── webhooks/              # Gestion des webhooks
│   └── __init__.py       # Webhooks BTCPay et Couverture
├── views/                 # Vues Django
│   └── __init__.py       # Vues de paiement
├── urls.py               # URLs du module
├── apps.py               # Configuration Django
└── config.py             # Configuration du module
```

## 🚀 Fonctionnalités

### ✅ Providers Supportés
- **BTCPay** : Paiements Bitcoin
- **Couverture** : Paiements par carte bancaire

### ✅ Services Modulaires
- **PaymentFactory** : Gestion centralisée des providers
- **WalletService** : Gestion des portefeuilles
- **BaseService** : Interface commune pour tous les providers

### ✅ Webhooks Sécurisés
- **BTCPay** : Webhook avec signature
- **Couverture** : Webhook GET/POST

## 🔧 Utilisation

### Créer un Paiement
```python
from payments.services.payment_factory import PaymentServiceFactory

factory = PaymentServiceFactory()
result = factory.create_payment(
    provider="btcpay",
    amount=Decimal("50.00"),
    user=request.user,
    email=request.user.email
)
```

### Gérer un Wallet
```python
from payments.services.wallet_service import WalletService

wallet_service = WalletService()
wallet_service.add_funds(user, Decimal("100.00"), "Deposit")
```

## 🗑️ Suppression des Anciens Services

### Fichiers Supprimés
- `main/btcpay_service.py` → `payments/services/btcpay_service.py`
- `main/payment_couverture_service.py` → `payments/services/couverture_service.py`
- `payments/nowpayments_service.py` → **SUPPRIMÉ**
- `main/models/payments.py` → **REMPLACÉ** par les modèles modulaires

### Modèles Supprimés
- `CryptoPayment` → **SUPPRIMÉ**
- `NOWPayment` → **SUPPRIMÉ**
- `PayGatePayment` → **SUPPRIMÉ**

## 📋 Migration

1. **Exécuter le script de migration** :
   ```bash
   python migrate_payments.py
   ```

2. **Mettre à jour les URLs principales** :
   ```python
   # Dans fucknroses/urls.py
   path("payments/", include("payments.urls")),
   ```

3. **Mettre à jour les templates**

## ✅ Avantages

- **Modularité** : Chaque provider est isolé
- **Extensibilité** : Ajout facile de nouveaux providers
- **Maintenabilité** : Code organisé et testable
- **Sécurité** : Webhooks sécurisés
- **Performance** : Services optimisés

## 🔄 Prochaines Étapes

1. Mettre à jour les URLs principales
2. Créer les templates
3. Tester les services
4. Documenter l API
5. Déployer en production
