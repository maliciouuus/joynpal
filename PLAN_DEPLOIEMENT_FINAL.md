# 🚀 PLAN DE DÉPLOIEMENT FINAL

**Date:** 8 Novembre 2025  
**VPS:** 141.227.139.66  
**Domaine:** fucknroses.com

---

## 📋 FICHIERS MODIFIÉS AUJOURD'HUI

### 1. Système de Paiement (7 fixes)
- `payments/models/wallet.py` - Race conditions
- `payments/models/payment.py` - Idempotence webhooks
- `payments/services/couverture_service.py` - Exception handling
- `payments/services/btcpay_service.py` - Timeouts + EscortDollars
- `payments/services/payment_factory.py` - Order ID sécurisé
- `payments/services/wallet_service.py` - EscortDollars
- `payments/migrations/0004_add_processed_at_idempotence.py`

### 2. Admin & Gestion (4 fixes)
- `main/models/unicorn/base.py` - Soft delete + ban expiration
- `main/views/unicorn_escort.py` - Confirmation suppression
- `main/admin.py` - Limites actions + format_html fix
- `main/models/report.py` - Ban temporaire
- `main/admin/report_admin.py` - Unban action
- `templates/unicorn/confirm_delete_profile.html` - Nouveau
- `main/migrations/0085_add_soft_delete_and_ban_expiration.py`

### 3. Affiliation (2 fichiers)
- `main/middleware_affiliate.py` - Capture ref
- `main/views/dashboard/auth_views.py` - Fix AffiliateService

### 4. Configuration (2 fixes)
- `docker-compose.yml` - Redis password
- `Caddyfile` - SSL automatique Let's Encrypt

### 5. Middleware
- `main/middleware_ban_check.py` - Débannissement auto (créé)

---

## 🎯 ÉTAPES DE DÉPLOIEMENT

### Étape 1: Vérifier l'état actuel du VPS

```bash
# Tester connectivité
./check_vps_status.sh
```

**Résultat attendu:**
- ✅ VPS répond au ping
- ⚠️ HTTPS non accessible (normal, SSL désactivé actuellement)

---

### Étape 2: Push vers Git

```bash
cd /home/sacha/Public/test/fucknroses16

# Voir les fichiers modifiés
git status

# Ajouter tous les fichiers
git add .

# Commit avec message clair
git commit -m "Fix: Paiements sécurisés + Admin protégé + SSL Let's Encrypt + Redis password

- Paiements: Race conditions, webhooks idempotence, timeouts
- Admin: Soft delete, ban temporaire, confirmations, limites 50
- Affiliation: Middleware capture ref, EscortDollars intégré
- SSL: Let's Encrypt automatique activé
- Redis: Password ajouté pour sécurité
- Migrations: 0004 (payments), 0085 (main)"

# Push
git push
```

---

### Étape 3: Surveiller la Pipeline GitHub Actions

**URL:** https://github.com/maliciouuus/fucknroses16/actions

**Étapes de la pipeline:**
1. ✅ Checkout code
2. ✅ Build Docker image
3. ✅ Push vers Docker Hub
4. ✅ Attendre 5 secondes (propagation)
5. ✅ SSH vers VPS
6. ✅ Pull nouvelle image
7. ✅ Restart containers
8. ✅ Apply migrations

**Durée estimée:** 2-3 minutes

---

### Étape 4: Vérifier le déploiement

**Attendre 3 minutes puis:**

```bash
# 1. Vérifier status général
./check_vps_status.sh

# 2. Vérifier containers Docker
ssh root@141.227.139.66 "docker ps"

# 3. Vérifier logs Django
ssh root@141.227.139.66 "docker logs fucknroses_web --tail 50"

# 4. Vérifier Redis
ssh root@141.227.139.66 "docker exec -it fucknroses_redis redis-cli -a fucknroses_redis_2025 ping"

# 5. Vérifier migrations
ssh root@141.227.139.66 "docker exec -it fucknroses_web python manage.py showmigrations | tail -10"
```

---

### Étape 5: Tests Fonctionnels

#### Test 1: HTTPS Fonctionne
```bash
curl -I https://fucknroses.com
# Attendu: HTTP/2 200
```

#### Test 2: Certificat Let's Encrypt
```bash
echo | openssl s_client -connect fucknroses.com:443 -servername fucknroses.com 2>/dev/null | grep "Issuer"
# Attendu: Issuer: C=US, O=Let's Encrypt
```

#### Test 3: Redis Password
```bash
ssh root@141.227.139.66 "docker logs fucknroses_web 2>&1 | grep Redis"
# Attendu: ✅ Redis Enterprise connecté (PAS de warning)
```

#### Test 4: Page d'accueil
```bash
curl -s https://fucknroses.com | grep "<title>"
# Attendu: <title>...</title>
```

---

## ✅ CHECKLIST POST-DÉPLOIEMENT

### Vérifications Critiques
- [ ] HTTPS fonctionne (https://fucknroses.com)
- [ ] Certificat Let's Encrypt valide
- [ ] Redis connecté sans warning
- [ ] Migrations appliquées (0004, 0085)
- [ ] Containers en état "Up"
- [ ] Logs sans erreurs critiques

### Tests Fonctionnels
- [ ] Inscription membre fonctionne
- [ ] Connexion fonctionne
- [ ] Page escort detail fonctionne
- [ ] Upload photo fonctionne
- [ ] Filtres fonctionnent
- [ ] Reviews fonctionnent

### Tests Admin
- [ ] Connexion admin fonctionne
- [ ] Actions limitées à 50 profils
- [ ] Suppression demande confirmation
- [ ] Ban temporaire fonctionne
- [ ] Unban fonctionne

### Tests Paiement (Optionnel - Mode Test)
- [ ] Création paiement BTCPay
- [ ] Webhook BTCPay traité
- [ ] Wallet crédité
- [ ] EscortDollars notifié

---

## 🚨 SI PROBLÈME APRÈS DÉPLOIEMENT

### Problème 1: HTTPS ne fonctionne pas

**Diagnostic:**
```bash
ssh root@141.227.139.66 "docker logs fucknroses_web 2>&1 | grep -i 'certificate\|acme\|let'"
```

**Solution:**
```bash
# Redémarrer Caddy
ssh root@141.227.139.66 "docker exec fucknroses_web caddy reload --config /etc/caddy/Caddyfile"
```

### Problème 2: Redis warning persiste

**Diagnostic:**
```bash
ssh root@141.227.139.66 "docker exec fucknroses_redis redis-cli ping"
# Si erreur "NOAUTH" → Password pas configuré
```

**Solution:**
```bash
# Vérifier docker-compose.yml sur VPS
ssh root@141.227.139.66 "cat /home/sacha/fucknroses-new/docker-compose.yml | grep requirepass"
# Devrait afficher: --requirepass fucknroses_redis_2025
```

### Problème 3: Migrations non appliquées

**Diagnostic:**
```bash
ssh root@141.227.139.66 "docker exec fucknroses_web python manage.py showmigrations | grep '\[ \]'"
```

**Solution:**
```bash
# Appliquer manuellement
ssh root@141.227.139.66 "docker exec fucknroses_web python manage.py migrate"
```

### Problème 4: Containers ne démarrent pas

**Diagnostic:**
```bash
ssh root@141.227.139.66 "docker ps -a"
ssh root@141.227.139.66 "docker logs fucknroses_web"
```

**Solution:**
```bash
# Restart complet
ssh root@141.227.139.66 "cd /home/sacha/fucknroses-new && docker-compose restart"
```

---

## 📊 RÉSULTAT ATTENDU

### Avant Déploiement
```
❌ https://fucknroses.com → Erreur SSL
⚠️ Redis not available (AUTH <password> called...)
⚠️ Bugs paiement (race conditions, webhooks)
⚠️ Admin non sécurisé (suppression sans confirmation)
```

### Après Déploiement
```
✅ https://fucknroses.com → Fonctionne avec Let's Encrypt
✅ Redis Enterprise connecté pour traductions modulaires
✅ Paiements sécurisés (idempotence, atomic updates)
✅ Admin sécurisé (confirmations, soft delete, ban temporaire)
✅ Affiliation complète (capture ref, EscortDollars)
```

---

## 🎯 COMMANDES RAPIDES

### Vérification rapide (1 commande)
```bash
./check_vps_status.sh && echo "✅ VPS OK" || echo "❌ VPS KO"
```

### Logs en temps réel
```bash
ssh root@141.227.139.66 "docker logs -f fucknroses_web"
```

### Restart rapide si besoin
```bash
ssh root@141.227.139.66 "cd /home/sacha/fucknroses-new && docker-compose restart web"
```

### Vérifier certificat SSL
```bash
echo | openssl s_client -connect fucknroses.com:443 -servername fucknroses.com 2>/dev/null | openssl x509 -noout -text | grep -A 2 "Validity"
```

---

## 📞 SUPPORT

**Si tout échoue:**

1. Rollback vers version précédente:
```bash
ssh root@141.227.139.66 "cd /home/sacha/fucknroses-new && docker-compose down && docker pull purityoff/fucknroses:previous && docker-compose up -d"
```

2. Vérifier logs GitHub Actions:
https://github.com/maliciouuus/fucknroses16/actions

3. Contacter support Docker Hub si image ne pull pas

---

## ✅ PRÊT À DÉPLOYER!

**Commandes à exécuter dans l'ordre:**

```bash
# 1. Vérifier état actuel
./check_vps_status.sh

# 2. Push vers Git
git add .
git commit -m "Fix: Paiements + Admin + SSL + Redis"
git push

# 3. Attendre 3 minutes

# 4. Vérifier déploiement
./check_vps_status.sh

# 5. Tester HTTPS
curl -I https://fucknroses.com
```

**Temps total:** ~5 minutes

**GO! 🚀**

