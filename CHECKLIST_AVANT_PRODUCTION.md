# ✅ CHECKLIST AVANT PRODUCTION

**Date:** 9 Novembre 2025  
**Objectif:** Lancement FuckNRoses en production  

---

## 🚨 CRITIQUE (À FAIRE MAINTENANT)

### 1. ✅ SYSTÈME DE MODÉRATION
```
✅ Interface WordPress-style OK
✅ Filtres moderation_status dans toutes vues publiques
✅ Emails automatiques
✅ Historique complet
✅ Bulk actions

⚠️ À FAIRE:
- Tester approve/reject sur profils de test
- Vérifier emails reçus
```

### 2. ⚠️ MIGRATIONS DATABASE
```
✅ Migrations créées localement:
   - 0087: Ajout champs modération
   - 0088: Suppression ancien système
   - 0089: Notes et historique
   - 0090: Fix logique migration

❌ PAS ENCORE APPLIQUÉES EN PRODUCTION !

🔧 À FAIRE SUR VPS:
cd ~/fucknroses-new
git pull origin main
docker-compose exec web python manage.py migrate
docker-compose restart web
```

### 3. ⚠️ PROFILS EN PRODUCTION
```
Situation actuelle en prod:
- Tous les profils visibles (ancien système)
- Pas de moderation_status

Après migration:
- Profils is_active=True → ACTIVE (visibles)
- Profils is_active=False → PENDING (invisibles)

⚠️ RISQUE: 
Si des profils incomplets sont is_active=True,
ils resteront visibles après migration.

🔧 À FAIRE APRÈS MIGRATION:
1. Review tous profils ACTIVE
2. Reject ceux qui sont incomplets/mauvais
3. Approve les bons
```

### 4. ✅ SÉCURITÉ FILTRES
```
✅ escort_list_views.py: moderation_status='ACTIVE'
✅ search_views.py: moderation_status='ACTIVE'
✅ escort_category_views.py: moderation_status='ACTIVE'
✅ core_views.py: moderation_status='ACTIVE'
✅ unicorn_detail_view.py: Vérification status
✅ member_views.py: Favoris filtrés

✅ TOUS LES FILTRES SONT EN PLACE !
```

### 5. ⚠️ TESTS RAPIDES
```
❌ À TESTER AVANT PROD:

Test 1: Nouveau profil
- Créer profil escort
- Vérifier status PENDING
- Profil invisible sur site
- Admin peut voir en pending list

Test 2: Approve profil
- Admin approve profil
- Status → ACTIVE
- Email reçu
- Profil visible sur site

Test 3: Reject profil
- Admin reject profil
- Status → REJECTED
- Email reçu
- Profil invisible

Test 4: Re-soumission
- Escort modifie profil rejeté
- Profil repasse en PENDING automatiquement
- Admin peut re-review

Test 5: Images
- Vérifier images Supabase s'affichent
- Test sur /trending/
- Test sur /escorts/
- Test sur page détail
```

---

## ⚠️ IMPORTANT (À FAIRE CETTE SEMAINE)

### 6. 🔒 CONFIGURATION PRODUCTION
```
✅ À VÉRIFIER dans .env prod:
- DEBUG=False
- EMAIL_PORT=2525 (pas 587)
- SITE_DOMAIN=fucknroses.com
- PROTOCOL=https
- SECRET_KEY différent de local
- REDIS password configuré

⚠️ À AJOUTER si pas présent:
- SENTRY_DSN (monitoring erreurs)
- ALLOWED_HOSTS correct
```

### 7. 📧 EMAILS
```
✅ Configuration Brevo OK
✅ Port 2525 fonctionne
✅ Templates emails OK

⚠️ À TESTER:
- Envoyer email de test
- Vérifier réception
- Vérifier contenu (pas localhost)
- Vérifier liens cliquables
```

### 8. 🗄️ DATABASE BACKUP
```
❌ CRITIQUE: Backup avant migration !

cd ~/fucknroses-new
docker-compose exec -T postgres pg_dump -U postgres fucknroses > backup_avant_migration_$(date +%Y%m%d).sql

⚠️ Garder ce backup pendant 1 mois minimum
```

### 9. 📊 PERFORMANCES
```
À TESTER avec profils réels:

1. Liste admin 100+ profils
   - Doit charger < 2 secondes

2. Page trending
   - Doit charger < 1 seconde

3. Recherche
   - Résultats < 1 seconde

⚠️ Si lent:
- Ajouter indexes composites
- Activer cache Redis
```

---

## ✅ BON À AVOIR (Peut attendre)

### 10. 🔐 SÉCURITÉ AVANCÉE
```
- Rate limiting sur recherche
- CAPTCHA sur création profil
- Détection spam automatique
- IP ban pour abus
```

### 11. 📈 MONITORING
```
- Sentry pour erreurs
- Logs centralisés
- Alertes email si erreurs
- Dashboard admin stats
```

### 12. ⚡ OPTIMISATIONS
```
- Celery pour emails background
- Cache Redis pour counts
- CDN pour images
- Compression images auto
```

---

## 📋 PLAN D'ACTION IMMÉDIAT

### AUJOURD'HUI (1-2h)

```bash
# 1. Tests locaux (30 min)
✅ Créer profil test
✅ Approve/Reject
✅ Vérifier emails
✅ Tester images

# 2. Commit final (5 min)
git add .
git commit -m "🚀 Final checks avant production"
git push origin main

# 3. Review code critique (15 min)
- Relire admin.py
- Relire signals
- Relire vues publiques
```

### CE SOIR (30 min - FENÊTRE MAINTENANCE)

```bash
# 1. SSH vers VPS
ssh fedora@141.227.139.66

# 2. Backup database
cd ~/fucknroses-new
docker-compose exec -T postgres pg_dump -U postgres fucknroses > backup_$(date +%Y%m%d_%H%M).sql

# 3. Pull code
git pull origin main

# 4. Migrations
docker-compose exec web python manage.py migrate

# 5. Restart
docker-compose restart web

# 6. Vérifier logs
docker-compose logs -f web

# 7. Tests rapides
curl https://fucknroses.com/
curl https://fucknroses.com/trending/
curl https://fucknroses.com/escorts/

# 8. Test admin
https://fucknroses.com/admin/main/unicornescortprofile/
```

### APRÈS DÉPLOIEMENT (1h monitoring)

```
1. ✅ Vérifier profils ACTIVE visibles
2. ✅ Vérifier profils PENDING invisibles
3. ✅ Créer profil test et approve
4. ✅ Tester recherche
5. ✅ Tester images
6. ✅ Vérifier emails reçus
7. ✅ Surveiller logs erreurs

⚠️ Si problème majeur:
docker-compose down
# Restore backup
psql -U postgres fucknroses < backup_XXXXXX.sql
git checkout [commit-avant]
docker-compose up -d
```

---

## 🎯 RÉSUMÉ EXÉCUTIF

### CE QUI EST PRÊT ✅
```
✅ Système modération complet
✅ Interface admin optimisée
✅ Filtres sécurité dans toutes vues
✅ Emails automatiques
✅ Templates responsive
✅ Vidéos verticales
✅ Subscription éditable
```

### CE QUI MANQUE ⚠️
```
⚠️ Migrations pas appliquées en prod
⚠️ Tests pas faits
⚠️ Backup avant migration
⚠️ Monitoring erreurs pas setup
```

### TEMPS ESTIMÉ ⏱️
```
Tests locaux: 30 min
Déploiement: 30 min
Monitoring post-deploy: 1h
─────────────────────
TOTAL: 2h
```

---

## ✅ CHECKLIST FINALE

Coche chaque point avant de déployer:

```
□ Tests locaux approve/reject OK
□ Emails reçus et corrects
□ Images affichées correctement
□ Code commité et pushé
□ Backup database prod fait
□ Fenêtre maintenance planifiée
□ git pull sur VPS
□ python manage.py migrate sur VPS
□ docker-compose restart
□ Logs vérifiés (pas d'erreur)
□ Site accessible (fucknroses.com)
□ Admin accessible
□ Profils ACTIVE visibles
□ Profils PENDING invisibles
□ Recherche fonctionne
□ Trending fonctionne
□ Créer profil test → PENDING
□ Approve profil test → Email reçu
□ Profil test visible après approve
□ Monitoring 1h sans erreur

✅ SI TOUS COCHÉS → PRODUCTION OK ! 🚀
```

---

## 🚨 ROLLBACK PLAN

Si ça casse en prod:

```bash
# 1. Se connecter
ssh fedora@141.227.139.66

# 2. Stopper
cd ~/fucknroses-new
docker-compose down

# 3. Restore database
docker-compose exec -T postgres psql -U postgres fucknroses < backup_XXXXXX.sql

# 4. Revenir au commit précédent
git log --oneline -5  # Trouver commit avant
git checkout [commit-hash]

# 5. Redémarrer
docker-compose up -d

# 6. Vérifier
curl https://fucknroses.com/
docker-compose logs -f web
```

---

*Checklist créée le 9 Novembre 2025*
*Prêt pour production si tous points cochés*

