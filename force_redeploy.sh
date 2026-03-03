#!/bin/bash

# 🚀 SCRIPT DE FORCE REDEPLOY
# Utilise ce script sur le VPS pour forcer le téléchargement de la dernière image Docker

echo "🔥 FORCE REDEPLOY - Suppression complète et redémarrage"
echo "=================================================="

# Arrêter tous les conteneurs
echo "🛑 Arrêt des conteneurs..."
docker-compose down --remove-orphans

# Supprimer TOUTES les images fucknroses
echo "🗑️  Suppression de TOUTES les images fucknroses..."
docker images | grep purityoff/fucknroses | awk '{print $3}' | xargs docker rmi -f 2>/dev/null || true

# Nettoyer le cache Docker
echo "🧹 Nettoyage du cache Docker..."
docker system prune -af --volumes

# Login Docker Hub
echo "🔐 Login Docker Hub..."
echo "$DOCKER_PASSWORD" | docker login -u "$DOCKER_USERNAME" --password-stdin

# Pull la dernière image
echo "📥 Téléchargement de la dernière image depuis Docker Hub..."
docker pull purityoff/fucknroses:latest

# Vérifier l'image téléchargée
echo "✅ Informations de l'image téléchargée:"
docker inspect purityoff/fucknroses:latest | grep -E "(Created|Id)" | head -5

# Redémarrer avec docker-compose
echo "🚀 Redémarrage avec docker-compose..."
docker-compose pull
docker-compose up -d

# Attendre le démarrage
echo "⏳ Attente du démarrage (15 secondes)..."
sleep 15

# Vérifier le statut
echo "📊 Statut des conteneurs:"
docker-compose ps

echo ""
echo "✅ REDEPLOY TERMINÉ !"
echo "🌐 Site disponible sur: https://fucknroses.com"
echo ""
echo "📋 Pour voir les logs:"
echo "   docker-compose logs -f web"

