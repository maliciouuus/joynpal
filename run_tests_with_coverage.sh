#!/bin/bash
# 🧪 Script pour exécuter les tests avec coverage 100% (méthode correcte)

echo "🧪 Running tests with 100% coverage requirement..."

# Installer les dépendances de test si nécessaire
pip install -q pytest pytest-django pytest-cov coverage factory-boy

# Exécuter les tests avec coverage run (méthode correcte)
coverage run --source=main.services.moderation_service,main.services.notification_service,main.services.subscription_email_service,main.services.subscription_service,main.services.saas_service,main.signals.moderation_signals,main.models.moderation -m pytest main/tests/ --reuse-db -v --tb=short

# Générer le rapport de couverture
coverage report --show-missing --fail-under=100

# Générer le rapport HTML
coverage html

echo "✅ Tests completed!"

