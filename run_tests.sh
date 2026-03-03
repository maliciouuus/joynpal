#!/bin/bash
# 🧪 Script pour exécuter les tests avec coverage 100%

echo "🧪 Running tests with 100% coverage requirement..."

# Installer les dépendances de test si nécessaire
pip install -q pytest pytest-django pytest-cov coverage factory-boy

# Exécuter les tests avec pytest et coverage (100% sur tout le projet)
# SQLite sera utilisé automatiquement pour les tests (plus simple et rapide)
python3 -m pytest main/tests/ \
    --cov=main \
    --cov-report=html \
    --cov-report=term-missing \
    --cov-report=xml \
    --cov-fail-under=100 \
    -v \
    --tb=short

echo "✅ Tests completed!"

