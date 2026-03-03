"""
Configuration du module payments
"""
from django.conf import settings

# Configuration BTCPay
BTCPAY_API_URL = getattr(settings, "BTCPAY_API_URL", "https://btcpay.fucknroses.com")
BTCPAY_API_KEY = getattr(settings, "BTCPAY_API_KEY", "")
BTCPAY_STORE_ID = getattr(settings, "BTCPAY_STORE_ID", "")
BTCPAY_WEBHOOK_SECRET = getattr(settings, "BTCPAY_WEBHOOK_SECRET", "")

# Configuration Couverture
COUVERTURE_API_URL = getattr(settings, "COUVERTURE_API_URL", "https://api.couverture.com")
COUVERTURE_API_KEY = getattr(settings, "COUVERTURE_API_KEY", "")
COUVERTURE_WEBHOOK_SECRET = getattr(settings, "COUVERTURE_WEBHOOK_SECRET", "")

# Configuration des providers de paiement
PAYMENT_PROVIDERS = {
    "btcpay": {
        "name": "BTCPay",
        "display_name": "₿ Bitcoin (BTCPay)",
        "is_active": True,
        "min_amount": 10.00,
        "max_amount": 10000.00,
        "currency": "USD"
    },
    "couverture": {
        "name": "Couverture", 
        "display_name": "💳 Credit Card (Couverture)",
        "is_active": True,
        "min_amount": 10.00,
        "max_amount": 10000.00,
        "currency": "USD"
    }
}

# Configuration des webhooks
WEBHOOK_CONFIG = {
    "btcpay": {
        "url": "/webhooks/btcpay/",
        "secret_header": "BTCPay-Sig",
        "secret_key": getattr(settings, "BTCPAY_WEBHOOK_SECRET", "")
    },
    "couverture": {
        "url": "/webhooks/couverture/",
        "secret_header": None,
        "secret_key": None
    }
}

# Configuration des wallets
WALLET_CONFIG = {
    "min_balance": 0.00,
    "max_balance": 100000.00,
    "transaction_fee": 0.00,
    "currency": "USD"
}

# Configuration des notifications
NOTIFICATION_CONFIG = {
    "payment_completed": True,
    "payment_failed": True,
    "wallet_low_balance": True,
    "email_notifications": True
}
