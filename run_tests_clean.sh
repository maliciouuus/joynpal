#!/bin/bash
# 🧪 Script pour exécuter les tests avec coverage 100% (nettoyage complet)

echo "🧪 Running tests with 100% coverage requirement (clean database)..."

# Installer les dépendances de test si nécessaire
pip install -q pytest pytest-django pytest-cov coverage factory-boy

# Nettoyer la base de données de test
echo "🧹 Cleaning test database..."
python3 manage.py flush --noinput --settings=fucknroses.settings 2>/dev/null || true

# Exécuter les tests avec pytest et coverage (sans --reuse-db pour forcer la recréation)
python3 -m pytest main/tests/ \
    --cov=main.services.moderation_service \
    --cov=main.services.notification_service \
    --cov=main.services.subscription_email_service \
    --cov=main.services.subscription_service \
    --cov=main.services.saas_service \
    --cov=main.signals.moderation_signals \
    --cov=main.models.moderation \
    --cov-report=html \
    --cov-report=term-missing \
    --cov-report=xml \
    --cov-fail-under=100 \
    --create-db \
    -v \
    --tb=short

echo "✅ Tests completed!"

