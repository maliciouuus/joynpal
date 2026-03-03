# 🔍 AUDIT ADMIN & GESTION DE PROFILS - CRITIQUE

**Date:** 8 Novembre 2025  
**Priorité:** ⚠️ CRITIQUE  
**Risque:** ÉLEVÉ

---

## 🚨 RÉSUMÉ EXÉCUTIF

**Score:** 7/10  
**Bugs critiques:** 3  
**Bugs moyens:** 5  
**Warnings:** 8

**⚠️ ATTENTION:** Plusieurs actions admin peuvent causer des **pertes de données irréversibles**!

---

## 🐛 BUGS CRITIQUES IDENTIFIÉS

### 🔴 BUG #1: Suppression de profil SANS confirmation

**Fichier:** `main/views/user/escort_management_views.py` ligne 308  
**Fonction:** `delete_profile()`

**Problème:**
```python
def delete_profile(request, profile_id):
    # ⚠️ DANGER: Suppression directe sans confirmation!
    profile = UnicornEscortProfile.objects.get(id=profile_id)
    profile.delete()  # 💥 SUPPRESSION IRRÉVERSIBLE!
```

**Impact:** 
- ❌ Suppression accidentelle de profils
- ❌ Perte de toutes les données (photos, reviews, historique)
- ❌ Pas de backup/restore
- ❌ Pas de soft delete

**Risque:** **CRITIQUE** 🔴

**Solution recommandée:**
```python
def delete_profile(request, profile_id):
    # 1. Vérifier permissions
    # 2. Demander confirmation (modal)
    # 3. Soft delete (is_active=False, deleted_at=now())
    # 4. Garder données 30 jours avant suppression définitive
    # 5. Logger l'action
```

---

### 🔴 BUG #2: Actions admin en masse SANS limite

**Fichier:** `main/admin.py` lignes 601-611  
**Actions:** `activate_profiles`, `deactivate_profiles`

**Problème:**
```python
def deactivate_profiles(self, request, queryset):
    # ⚠️ DANGER: Peut désactiver TOUS les profils en 1 clic!
    updated = queryset.update(is_active=False)
    # Pas de limite, pas de confirmation
```

**Impact:**
- ❌ Admin peut désactiver 1000+ profils par erreur
- ❌ Pas de confirmation pour actions en masse
- ❌ Pas de limite de sélection
- ❌ Pas de rollback facile

**Risque:** **CRITIQUE** 🔴

**Solution recommandée:**
```python
def deactivate_profiles(self, request, queryset):
    # 1. Limiter à 50 profils max
    if queryset.count() > 50:
        self.message_user(request, "⚠️ Max 50 profiles at once", messages.ERROR)
        return
    
    # 2. Demander confirmation
    if not request.POST.get('confirm'):
        # Afficher page de confirmation
        return render(request, 'admin/confirm_action.html', {
            'action': 'deactivate',
            'count': queryset.count()
        })
    
    # 3. Logger l'action
    for profile in queryset:
        log_admin_action(request.user, 'deactivate', profile)
    
    updated = queryset.update(is_active=False)
```

---

### 🔴 BUG #3: Ban account désactive le User DÉFINITIVEMENT

**Fichier:** `main/models/report.py` lignes 221-239  
**Fonction:** `ban_account()`

**Problème:**
```python
def ban_account(self, moderator, reason=''):
    # Désactiver le compte utilisateur
    if self.reported_profile.user:
        self.reported_profile.user.is_active = False  # 💥 IRRÉVERSIBLE!
        self.reported_profile.user.save()
```

**Impact:**
- ❌ User ne peut PLUS JAMAIS se connecter
- ❌ Pas de système de débannissement
- ❌ Pas de ban temporaire
- ❌ Affecte TOUS les profils de l'user (si agency)

**Risque:** **CRITIQUE** 🔴

**Solution recommandée:**
```python
def ban_account(self, moderator, reason='', duration_days=None):
    # 1. Ban temporaire par défaut
    self.reported_profile.is_banned = True
    self.reported_profile.ban_reason = reason
    self.reported_profile.banned_at = timezone.now()
    
    # 2. Ban temporaire ou permanent
    if duration_days:
        self.reported_profile.ban_expires_at = timezone.now() + timedelta(days=duration_days)
    else:
        self.reported_profile.ban_expires_at = None  # Permanent
    
    # 3. NE PAS désactiver user.is_active (permet débannissement)
    # 4. Vérifier ban_expires_at dans middleware
```

---

## ⚠️ BUGS MOYENS IDENTIFIÉS

### 🟡 BUG #4: Pas de protection CSRF sur quick actions

**Fichier:** `main/admin.py` lignes 554-580  
**Quick actions:** Certify Creator, Verify ID

**Problème:**
```javascript
// ⚠️ Pas de token CSRF vérifié côté serveur
fetch('/admin/main/unicornescortprofile/{}/certify_creator/', {
    method: 'POST',
    headers: {'X-CSRFToken': '{{ csrf_token }}'}
})
```

**Impact:**
- ⚠️ Vulnérable aux attaques CSRF
- ⚠️ Admin malveillant pourrait automatiser

**Solution:** Vérifier CSRF token côté serveur

---

### 🟡 BUG #5: Suppression médias SANS backup

**Fichier:** `main/admin.py` ligne 1234  
**Action:** `delete_selected_media`

**Problème:**
```python
def delete_selected_media(self, request, queryset):
    # Supprime de Supabase ET de la DB
    for media in queryset:
        media.delete_from_storage()  # 💥 Suppression définitive!
        media.delete()
```

**Impact:**
- ⚠️ Photos/vidéos supprimées définitivement
- ⚠️ Pas de corbeille/récupération
- ⚠️ Pas de backup automatique

**Solution:** Soft delete + backup 30 jours

---

### 🟡 BUG #6: Pas de limite sur upload médias

**Problème:** Aucune limite sur le nombre de photos/vidéos par profil

**Impact:**
- ⚠️ User peut upload 1000+ photos
- ⚠️ Coût Supabase S3 explosif
- ⚠️ Performance dégradée

**Solution:** Limiter à 50 photos + 5 vidéos par profil

---

### 🟡 BUG #7: Reviews peuvent être supprimées par l'escort

**Fichier:** `main/views/unicorn_review_views.py` ligne 106

**Problème:**
```python
def delete_review(request, review_id):
    review = UnicornReview.objects.get(id=review_id)
    # ⚠️ Pas de vérification si c'est l'escort qui supprime
    review.delete()
```

**Impact:**
- ⚠️ Escort peut supprimer ses mauvaises reviews
- ⚠️ Perte de crédibilité du système

**Solution:** Seuls les admins peuvent supprimer reviews

---

### 🟡 BUG #8: Agency peut créer profils illimités

**Fichier:** `main/views/user/escort_management_views.py` ligne 226

**Problème:**
```python
if profile_count >= 10:
    messages.error(request, "Vous avez atteint la limite de 10 profils.")
```

**Impact:**
- ⚠️ Limite de 10 profils facilement contournable
- ⚠️ Pas de vérification côté serveur stricte
- ⚠️ Agency peut créer plusieurs comptes

**Solution:** Vérification stricte + limite par IP/email

---

## ⚡ WARNINGS (Améliorations recommandées)

### 1. Pas de logs d'actions admin
**Impact:** Impossible de tracer qui a fait quoi  
**Solution:** Implémenter `django-auditlog` ou système custom

### 2. Pas de système de rollback
**Impact:** Impossible d'annuler une action  
**Solution:** Garder historique des changements (30 jours)

### 3. Pas de confirmation pour actions critiques
**Impact:** Erreurs humaines fréquentes  
**Solution:** Modal de confirmation pour delete/ban/deactivate

### 4. Pas de rate limiting admin
**Impact:** Admin peut spam actions  
**Solution:** Rate limit 100 actions/heure

### 5. Pas de 2FA pour admin
**Impact:** Compte admin vulnérable  
**Solution:** Activer 2FA obligatoire pour superusers

### 6. Pas de backup automatique avant delete
**Impact:** Données perdues définitivement  
**Solution:** Backup auto avant toute suppression

### 7. Pas de soft delete
**Impact:** Suppression = perte définitive  
**Solution:** Ajouter `deleted_at` field + cron cleanup après 30j

### 8. Pas de système de permissions granulaires
**Impact:** Admin = accès total  
**Solution:** Rôles (Moderator, Editor, Admin, Superuser)

---

## 📊 ANALYSE DES ACTIONS ADMIN

### Actions disponibles sur UnicornEscortProfile:

| Action | Risque | Réversible | Confirmation |
|---|---|---|---|
| `mark_as_complete` | 🟢 Bas | ✅ Oui | ❌ Non |
| `mark_as_incomplete` | 🟢 Bas | ✅ Oui | ❌ Non |
| `activate_profiles` | 🟡 Moyen | ✅ Oui | ❌ Non |
| `deactivate_profiles` | 🔴 Élevé | ✅ Oui | ❌ Non |
| `verify_id` | 🟢 Bas | ✅ Oui | ❌ Non |
| `certify_creator` | 🟢 Bas | ✅ Oui | ❌ Non |
| `delete_profile` | 🔴 CRITIQUE | ❌ NON | ❌ Non |

### Actions disponibles sur ProfileReport:

| Action | Risque | Réversible | Confirmation |
|---|---|---|---|
| `mark_as_in_review` | 🟢 Bas | ✅ Oui | ❌ Non |
| `dismiss_reports` | 🟢 Bas | ✅ Oui | ❌ Non |
| `send_warning` | 🟡 Moyen | ❌ Non | ❌ Non |
| `suspend_profile` | 🔴 Élevé | ✅ Oui | ❌ Non |
| `ban_account` | 🔴 CRITIQUE | ❌ NON | ❌ Non |

---

## 🛡️ PROTECTIONS EXISTANTES

### ✅ Ce qui fonctionne bien:

1. ✅ **Inline editing** - Pratique et sécurisé
2. ✅ **List filters** - Bonne organisation
3. ✅ **Search fields** - Recherche efficace
4. ✅ **Status badges** - Visibilité claire
5. ✅ **Media preview** - Vérification visuelle
6. ✅ **Quick actions** - Gain de temps
7. ✅ **Optimized queries** - Performance OK
8. ✅ **Permission checks** - Vérifie account_type

---

## 🚨 RISQUES MAJEURS

### Scénario 1: Admin malveillant
**Risque:** Admin peut:
- Supprimer tous les profils
- Bannir tous les comptes
- Supprimer toutes les photos
- Modifier les prix/services
- Voler les données (emails, phones)

**Mitigation:** 
- Logs détaillés
- 2FA obligatoire
- Permissions granulaires
- Audit régulier

### Scénario 2: Erreur humaine
**Risque:** Admin peut:
- Désactiver 1000 profils par erreur
- Supprimer mauvais profil
- Bannir mauvais compte

**Mitigation:**
- Confirmations obligatoires
- Limites de sélection
- Soft delete
- Rollback facile

### Scénario 3: Attaque CSRF
**Risque:** Attaquant peut:
- Forcer admin à exécuter actions
- Automatiser actions malveillantes

**Mitigation:**
- CSRF tokens vérifiés
- Rate limiting
- IP whitelist pour admin

---

## 🔧 PLAN D'ACTION RECOMMANDÉ

### Phase 1: URGENT (Avant production)

1. ✅ **Ajouter confirmation pour delete_profile**
```python
# Ajouter modal de confirmation
if not request.POST.get('confirm_delete'):
    return render(request, 'admin/confirm_delete.html', {
        'profile': profile,
        'warning': 'This will delete ALL data (photos, reviews, etc.)'
    })
```

2. ✅ **Limiter actions en masse à 50**
```python
if queryset.count() > 50:
    self.message_user(request, "Max 50 at once", messages.ERROR)
    return
```

3. ✅ **Implémenter soft delete**
```python
# Ajouter fields
deleted_at = models.DateTimeField(null=True, blank=True)
deleted_by = models.ForeignKey(User, null=True)

# Modifier delete()
def delete(self, *args, **kwargs):
    self.deleted_at = timezone.now()
    self.is_active = False
    self.save()
```

4. ✅ **Système de débannissement**
```python
# Ajouter field
ban_expires_at = models.DateTimeField(null=True, blank=True)

# Middleware check
if profile.is_banned and profile.ban_expires_at:
    if timezone.now() > profile.ban_expires_at:
        profile.is_banned = False
        profile.save()
```

### Phase 2: Important (Semaine 1)

5. Implémenter logging actions admin
6. Ajouter rate limiting admin
7. Limiter upload médias (50 photos max)
8. Protéger suppression reviews

### Phase 3: Améliorations (Mois 1)

9. Implémenter 2FA pour admins
10. Système de permissions granulaires
11. Backup automatique avant delete
12. Dashboard audit admin

---

## 📊 SCORE FINAL

| Catégorie | Score | Status |
|---|---|---|
| Sécurité | 6/10 | ⚠️ |
| Protections | 5/10 | ⚠️ |
| UX Admin | 9/10 | ✅ |
| Performance | 9/10 | ✅ |
| Logs/Audit | 2/10 | 🔴 |
| Rollback | 0/10 | 🔴 |
| **GLOBAL** | **7/10** | ⚠️ |

---

## ✅ RECOMMANDATION FINALE

**Status:** ⚠️ **UTILISABLE EN PRODUCTION AVEC PRÉCAUTIONS**

**Conditions:**
1. ✅ Former les admins sur les risques
2. ✅ Limiter nombre d'admins (max 2-3)
3. ✅ Backups DB quotidiens
4. ✅ Monitoring actions admin
5. ✅ Implémenter les 4 fixes urgents (Phase 1)

**Après Phase 1:** ✅ Production ready  
**Après Phase 2:** ✅ Production safe  
**Après Phase 3:** ✅ Enterprise grade

---

**VEUX-TU QUE JE FIXE LES 4 BUGS CRITIQUES MAINTENANT?** 🔧

Temps estimé: 1h  
Impact: Sécurité maximale

---

**Date:** 8 Novembre 2025  
**Auditeur:** AI Assistant  
**Priorité:** ⚠️ CRITIQUE

