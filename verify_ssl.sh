#!/bin/bash

# 🔍 Script de vérification SSL pour Caddy
# Vérifie que les certificats SSL sont correctement générés et persistants

set -e

# Couleurs pour les logs
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" >&2
}

warn() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log "🔍 Vérification SSL Caddy..."

# Vérifier que les répertoires existent
if [ -d "./caddy_data" ] && [ -d "./caddy_config" ]; then
    log "✅ Répertoires de persistance SSL trouvés"
    info "   - caddy_data: $(du -sh ./caddy_data 2>/dev/null | cut -f1 || echo 'vide')"
    info "   - caddy_config: $(du -sh ./caddy_config 2>/dev/null | cut -f1 || echo 'vide')"
else
    error "❌ Répertoires de persistance SSL manquants"
    exit 1
fi

# Vérifier que Caddy est en cours d'exécution
if docker-compose ps caddy | grep -q "Up"; then
    log "✅ Caddy est en cours d'exécution"
else
    error "❌ Caddy n'est pas en cours d'exécution"
    exit 1
fi

# Vérifier les certificats dans caddy_data
if [ -d "./caddy_data/caddy/certificates" ]; then
    cert_count=$(find ./caddy_data/caddy/certificates -name "*.crt" 2>/dev/null | wc -l)
    if [ "$cert_count" -gt 0 ]; then
        log "✅ Certificats SSL trouvés ($cert_count certificats)"
        find ./caddy_data/caddy/certificates -name "*.crt" 2>/dev/null | while read cert; do
            info "   - $(basename "$cert")"
        done
    else
        warn "⚠️  Aucun certificat SSL trouvé (peut être normal lors du premier démarrage)"
    fi
else
    warn "⚠️  Répertoire des certificats pas encore créé"
fi

# Test de connectivité HTTPS
log "🌐 Test de connectivité HTTPS..."
if curl -s -I https://fucknroses.com | head -1 | grep -q "200\|301\|302"; then
    log "✅ HTTPS fonctionne correctement"
    
    # Vérifier les détails du certificat
    info "🔒 Détails du certificat SSL:"
    openssl s_client -connect fucknroses.com:443 -servername fucknroses.com </dev/null 2>/dev/null | \
    openssl x509 -noout -dates -subject -issuer 2>/dev/null | \
    while IFS= read -r line; do
        info "   $line"
    done
else
    warn "⚠️  HTTPS pas encore disponible (peut être normal lors du premier démarrage)"
fi

# Vérifier les logs Caddy pour les erreurs SSL
log "📋 Derniers logs Caddy (SSL):"
docker-compose logs caddy | grep -i -E "(certificate|ssl|tls|acme|let.s.encrypt)" | tail -5 | while IFS= read -r line; do
    info "   $line"
done

log "🔍 Vérification SSL terminée!"
log ""
log "📋 Résumé:"
log "   - Répertoires persistants: ✅"
log "   - Caddy en fonctionnement: $(docker-compose ps caddy | grep -q 'Up' && echo '✅' || echo '❌')"
log "   - Certificats SSL: $([ -d './caddy_data/caddy/certificates' ] && echo '✅' || echo '⚠️')"
log "   - HTTPS accessible: $(curl -s -I https://fucknroses.com >/dev/null 2>&1 && echo '✅' || echo '⚠️')" 