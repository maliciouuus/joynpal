#!/bin/bash
# 🧪 Script rapide pour lancer les tests et voir la couverture

echo "🧪 Running tests quickly..."

python3 -m pytest main/tests/ \
    --cov=main \
    --cov-report=term \
    --cov-report=html \
    -q \
    --tb=line \
    2>&1 | grep -E "TOTAL|passed|failed|ERROR" | tail -5

echo ""
echo "📊 Coverage report: htmlcov/index.html"
echo "✅ Tests completed!"

