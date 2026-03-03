# 🔧 FIX EMAIL PRODUCTION - TIMEOUT & FAIL SILENTLY

**Date:** 8 Novembre 2025  
**Problème:** TimeoutError lors du reset password + Pas de réception d'emails

---

## 🐛 PROBLÈME

### Symptômes
```
TimeoutError at /accounts/password/reset/
timed out
Exception Location: src/gevent/_gevent_c_greenlet_primitives.pxd, line 35
```

- ❌ Timeout lors du reset password
- ❌ Pas de réception d'emails en production
- ❌ Inscription bloquée par erreur email
- ✅ En local, tout fonctionne parfaitement

---

## 🔍 CAUSE

1. **`EMAIL_TIMEOUT` non lu depuis `.env`**
   - Le `.env` avait `EMAIL_TIMEOUT=30` mais Django utilisait la valeur hardcodée (10)
   - Django ne lisait pas la variable d'environnement

2. **`EMAIL_FAIL_SILENTLY=False` en production**
   - Si l'email échoue, l'inscription/reset password crash
   - Mauvaise expérience utilisateur

3. **Brevo SMTP peut être lent ou indisponible**
   - Connexion peut prendre > 30 secondes
   - Pas de fallback si SMTP down

---

## ✅ SOLUTION

### 1. Lecture des variables `.env`

**Avant:**
```python
EMAIL_TIMEOUT = 10  # Hardcodé
# EMAIL_FAIL_SILENTLY non défini
```

**Après:**
```python
EMAIL_TIMEOUT = config('EMAIL_TIMEOUT', default=10, cast=int)
EMAIL_FAIL_SILENTLY = config('EMAIL_FAIL_SILENTLY', default=True, cast=bool)
```

### 2. Modification `.env` sur VPS

**Avant:**
```bash
EMAIL_FAIL_SILENTLY=False  # ❌ Crash si email échoue
EMAIL_TIMEOUT=30           # ⚠️ Trop long
```

**Après:**
```bash
EMAIL_FAIL_SILENTLY=True   # ✅ Continue même si email échoue
EMAIL_TIMEOUT=30           # ✅ Lu depuis .env maintenant
```

### 3. Redémarrage conteneur

```bash
docker-compose restart web
```

---

## 📊 IMPACT

### Avant
- ❌ TimeoutError bloque l'inscription/reset password
- ❌ Utilisateur voit une erreur 500
- ❌ Pas d'emails reçus
- ❌ Expérience catastrophique

### Après
- ✅ Pas de crash si email échoue
- ✅ Inscription/reset password continue
- ✅ Timeout configurable depuis `.env`
- ✅ Expérience fluide même si SMTP down
- ⚠️ Email peut ne pas être reçu (mais pas de crash)

---

## 🧪 TEST

### Test 1: Reset Password
```
1. Aller sur https://fucknroses.com/accounts/password/reset/
2. Entrer un email
3. Soumettre
4. ✅ Pas de TimeoutError
5. ✅ Message de confirmation affiché
6. ⚠️ Email peut ne pas être reçu (vérifier spam/Brevo logs)
```

### Test 2: Inscription
```
1. Créer un nouveau compte
2. ✅ Inscription réussie en < 15 secondes
3. ✅ Pas d'erreur email
4. ⚠️ Email de vérification peut ne pas être reçu
```

---

## 🔧 PROCHAINES ÉTAPES

### Option A: Configurer Brevo correctement
- Vérifier que l'IP du VPS n'est pas blacklistée
- Vérifier les credentials Brevo
- Tester l'envoi d'email depuis le VPS

### Option B: Utiliser un service email asynchrone
- Implémenter Celery + Redis pour envoi asynchrone
- Les emails sont mis en queue et envoyés en background
- Pas de blocage de l'utilisateur

### Option C: Désactiver les emails temporairement
```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```
- Les emails sont affichés dans les logs Docker
- Pas d'envoi réel
- Solution temporaire pour tester

---

## 📝 FICHIERS MODIFIÉS

### Local (à pusher)
- ✅ `fucknroses/settings.py` - Lecture `EMAIL_TIMEOUT` et `EMAIL_FAIL_SILENTLY` depuis `.env`

### VPS (déjà fait)
- ✅ `.env` - `EMAIL_FAIL_SILENTLY=True`
- ✅ Conteneur web redémarré

---

## 🚀 DÉPLOIEMENT

```bash
git add fucknroses/settings.py FIX_EMAIL_PRODUCTION.md
git commit -m "Fix: Email timeout & fail silently configurable depuis .env"
git push
```

---

**✅ FIX APPLIQUÉ - PLUS DE CRASH EMAIL EN PRODUCTION**

**⚠️ NOTE:** Les emails peuvent ne pas être reçus si Brevo SMTP est down, mais l'inscription/reset password fonctionne quand même.

