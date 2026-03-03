# Configuration pour le module payments

# Ajouter à INSTALLED_APPS dans settings.py
INSTALLED_APPS_PAYMENTS = [
    "payments",  # Module payments
]

# Configuration des providers de paiement
PAYMENT_PROVIDERS = {
    "btcpay": {
        "enabled": True,
        "min_amount": 10.00,
        "max_amount": 10000.00,
        "currency": "USD",
        "timeout": 3600,  # 1 heure
    },
    "couverture": {
        "enabled": True,
        "min_amount": 10.00,
        "max_amount": 10000.00,
        "currency": "USD",
        "timeout": 1800,  # 30 minutes
    }
}

# Configuration des webhooks
WEBHOOK_SETTINGS = {
    "btcpay": {
        "secret_header": "BTCPay-Sig",
        "timeout": 30,
        "retry_attempts": 3,
    },
    "couverture": {
        "timeout": 30,
        "retry_attempts": 3,
    }
}

# Configuration des wallets
WALLET_SETTINGS = {
    "min_balance": 0.00,
    "max_balance": 100000.00,
    "transaction_fee": 0.00,
    "currency": "USD",
    "auto_create": True,
}

# Configuration des notifications
NOTIFICATION_SETTINGS = {
    "payment_completed": True,
    "payment_failed": True,
    "wallet_low_balance": True,
    "email_notifications": True,
    "low_balance_threshold": 10.00,
}

# URLs à ajouter dans fucknroses/urls.py
PAYMENT_URLS = [
    path("payments/", include("payments.urls")),
]

# Middleware à ajouter (optionnel)
PAYMENT_MIDDLEWARE = [
    "payments.middleware.PaymentMiddleware",  # Si nécessaire
]

# Configuration de la base de données pour les paiements
PAYMENT_DATABASE_CONFIG = {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": "payments_db",  # Optionnel: base séparée
    "USER": "payments_user",
    "PASSWORD": "payments_pass",
    "HOST": "localhost",
    "PORT": "5432",
}

# Configuration des logs
PAYMENT_LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "payment_file": {
            "class": "logging.FileHandler",
            "filename": "logs/payments.log",
            "level": "INFO",
        },
    },
    "loggers": {
        "payments": {
            "handlers": ["payment_file"],
            "level": "INFO",
            "propagate": False,
        },
    },
}
