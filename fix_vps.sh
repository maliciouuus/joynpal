#!/bin/bash
# Script de diagnostic et fix complet pour le VPS

echo "🔍 === DIAGNOSTIC COMPLET DU VPS ==="
echo ""

# 1. Vérifier la connexion
echo "1️⃣ Test de connexion SSH..."
if ssh -o ConnectTimeout=5 fedora@fucknroses.com "echo 'SSH OK'"; then
    echo "✅ SSH fonctionne"
else
    echo "❌ SSH ne fonctionne pas"
    exit 1
fi
echo ""

# 2. Vérifier Docker
echo "2️⃣ Vérification Docker..."
ssh fedora@fucknroses.com "docker --version && docker-compose --version"
echo ""

# 3. Vérifier les containers
echo "3️⃣ État des containers..."
ssh fedora@fucknroses.com "docker ps -a"
echo ""

# 4. Vérifier le répertoire
echo "4️⃣ Vérification du répertoire..."
ssh fedora@fucknroses.com "ls -la /home/fedora/fucknroses-new/ | head -20"
echo ""

# 5. Vérifier le fichier .env
echo "5️⃣ Vérification du fichier .env..."
ssh fedora@fucknroses.com "test -f /home/fedora/fucknroses-new/.env && echo '✅ .env existe' || echo '❌ .env manquant'"
echo ""

# 6. Arrêter tous les containers
echo "6️⃣ Arrêt de tous les containers..."
ssh fedora@fucknroses.com "cd /home/fedora/fucknroses-new && docker-compose down --remove-orphans"
echo ""

# 7. Nettoyer les anciennes images
echo "7️⃣ Nettoyage des anciennes images..."
ssh fedora@fucknroses.com "docker image prune -af"
echo ""

# 8. Pull de la dernière image
echo "8️⃣ Pull de la dernière image..."
ssh fedora@fucknroses.com "docker pull purityoff/fucknroses:latest"
echo ""

# 9. Vérifier l'image
echo "9️⃣ Vérification de l'image..."
ssh fedora@fucknroses.com "docker images | grep fucknroses"
echo ""

# 10. Démarrer les services
echo "🔟 Démarrage des services..."
ssh fedora@fucknroses.com "cd /home/fedora/fucknroses-new && docker-compose up -d"
echo ""

# 11. Attendre le démarrage
echo "⏳ Attente du démarrage (20 secondes)..."
sleep 20
echo ""

# 12. Vérifier les containers
echo "1️⃣1️⃣ État final des containers..."
ssh fedora@fucknroses.com "docker ps"
echo ""

# 13. Vérifier les logs
echo "1️⃣2️⃣ Logs récents..."
ssh fedora@fucknroses.com "cd /home/fedora/fucknroses-new && docker-compose logs --tail=30"
echo ""

# 14. Test HTTP
echo "1️⃣3️⃣ Test HTTP..."
ssh fedora@fucknroses.com "curl -I http://localhost 2>&1 | head -5"
echo ""

# 15. Test HTTPS
echo "1️⃣4️⃣ Test HTTPS..."
curl -Ik https://fucknroses.com 2>&1 | head -10
echo ""

echo "✅ === DIAGNOSTIC TERMINÉ ==="

