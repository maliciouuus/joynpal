#!/bin/bash

# 🔍 Script de vérification VPS après déploiement
# Usage: ./check_vps_status.sh

VPS_IP="141.227.139.66"

echo "🔍 Vérification VPS: $VPS_IP"
echo "================================"
echo ""

# 1. Vérifier si le VPS répond
echo "1️⃣ Test connectivité VPS..."
if ping -c 2 $VPS_IP &> /dev/null; then
    echo "   ✅ VPS répond au ping"
else
    echo "   ❌ VPS ne répond pas au ping"
    exit 1
fi
echo ""

# 2. Vérifier HTTP (port 80)
echo "2️⃣ Test HTTP (port 80)..."
if curl -s -o /dev/null -w "%{http_code}" http://$VPS_IP --connect-timeout 5 | grep -q "200\|301\|302"; then
    echo "   ✅ Port 80 accessible"
else
    echo "   ⚠️ Port 80 non accessible"
fi
echo ""

# 3. Vérifier HTTPS (port 443)
echo "3️⃣ Test HTTPS (port 443)..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" https://fucknroses.com --connect-timeout 10 -k)
if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "301" ] || [ "$HTTP_CODE" = "302" ]; then
    echo "   ✅ HTTPS accessible (code: $HTTP_CODE)"
else
    echo "   ⚠️ HTTPS non accessible (code: $HTTP_CODE)"
fi
echo ""

# 4. Vérifier certificat SSL
echo "4️⃣ Test certificat SSL..."
SSL_INFO=$(echo | openssl s_client -connect fucknroses.com:443 -servername fucknroses.com 2>/dev/null | openssl x509 -noout -issuer 2>/dev/null)
if echo "$SSL_INFO" | grep -q "Let's Encrypt"; then
    echo "   ✅ Certificat Let's Encrypt détecté"
    echo "   📋 $SSL_INFO"
else
    echo "   ⚠️ Certificat Let's Encrypt non détecté"
    echo "   📋 $SSL_INFO"
fi
echo ""

# 5. Vérifier dates certificat
echo "5️⃣ Dates certificat SSL..."
CERT_DATES=$(echo | openssl s_client -connect fucknroses.com:443 -servername fucknroses.com 2>/dev/null | openssl x509 -noout -dates 2>/dev/null)
if [ ! -z "$CERT_DATES" ]; then
    echo "   📅 $CERT_DATES"
else
    echo "   ⚠️ Impossible de récupérer les dates"
fi
echo ""

# 6. Test page d'accueil
echo "6️⃣ Test page d'accueil..."
HOMEPAGE=$(curl -s https://fucknroses.com -L --connect-timeout 10 -k | head -c 100)
if [ ! -z "$HOMEPAGE" ]; then
    echo "   ✅ Page d'accueil accessible"
    echo "   📄 Début: ${HOMEPAGE:0:50}..."
else
    echo "   ⚠️ Page d'accueil vide ou inaccessible"
fi
echo ""

echo "================================"
echo "✅ Vérification terminée!"
echo ""
echo "Pour vérifier les containers Docker sur le VPS:"
echo "ssh root@$VPS_IP 'docker ps'"
echo ""
echo "Pour voir les logs:"
echo "ssh root@$VPS_IP 'docker logs fucknroses_web --tail 50'"

