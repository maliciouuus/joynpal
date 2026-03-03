#!/bin/bash

# Script de déploiement manuel sur VPS
# Usage: ./deploy_manual.sh

set -e

VPS_HOST="141.227.139.66"
VPS_USER="fedora"
PROJECT_DIR="/home/fedora/fucknroses-new"

echo "🚀 Déploiement manuel sur VPS: $VPS_HOST"
echo "📍 Répertoire: $PROJECT_DIR"
echo ""

ssh -o StrictHostKeyChecking=no $VPS_USER@$VPS_HOST << 'ENDSSH'
set -e

cd /home/fedora/fucknroses-new || cd /home/fedora/fucknroses || { echo "❌ Répertoire non trouvé"; exit 1; }

echo "📍 Répertoire actuel: $(pwd)"
echo ""

# Arrêter les conteneurs
echo "🛑 Arrêt des conteneurs..."
docker-compose down --remove-orphans || true
echo ""

# Redémarrer Docker
echo "🔄 Redémarrage Docker..."
sudo systemctl restart docker
sleep 5
echo ""

# Supprimer les anciennes images
echo "🗑️  Suppression des anciennes images..."
docker rmi purityoff/fucknroses:latest || true
docker image prune -af || true
echo ""

# Pull de la dernière image
echo "📥 Téléchargement de la dernière image..."
docker pull purityoff/fucknroses:latest --no-cache || docker pull purityoff/fucknroses:latest
echo ""

# Afficher l'image
echo "✅ Image téléchargée:"
docker images | grep purityoff/fucknroses | head -1
echo ""

# Démarrer les services
echo "🚀 Démarrage des services..."
docker-compose up -d
echo ""

# Attendre le démarrage
echo "⏳ Attente du démarrage (20s)..."
sleep 20
echo ""

# Vérifier les conteneurs
echo "🔍 Statut des conteneurs:"
docker-compose ps
echo ""

# Tester Redis
echo "🔍 Test Redis:"
docker exec fucknroses_web python -c "import redis; r=redis.Redis(host='redis', port=6379); print('✅ Redis OK:', r.ping())" || echo "⚠️ Redis KO"
echo ""

# Afficher les logs
echo "📋 Derniers logs (30 lignes):"
docker-compose logs --tail=30
echo ""

echo "✅ Déploiement terminé!"
echo "🌐 Site: http://$VPS_HOST (HTTP temporaire à cause du rate limit SSL)"
echo "⏰ SSL sera réactivé après expiration du rate limit Let's Encrypt"

ENDSSH

echo ""
echo "✅ Déploiement manuel terminé avec succès!"


