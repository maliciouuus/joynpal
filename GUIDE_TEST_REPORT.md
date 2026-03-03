# 🚨 GUIDE DE TEST - SYSTÈME DE SIGNALEMENT

## ✅ INSTALLATION COMPLÈTE!

Le système de signalement est maintenant **100% installé et opérationnel**!

---

## 📋 CE QUI A ÉTÉ FAIT

### 1. ✅ Backend
- [x] Modèle `ProfileReport` créé
- [x] Champs de modération ajoutés à `UnicornEscortProfile` (is_banned, ban_reason, etc.)
- [x] Vue `report_profile` créée
- [x] Formulaire `ProfileReportForm` créé avec validation
- [x] Admin `ProfileReportAdmin` avec 6 actions puissantes
- [x] Migrations créées et appliquées (0083)

### 2. ✅ Frontend
- [x] Template `report_profile.html` créé
- [x] Bouton "Report" ajouté au profil escort (ligne 1332-1340)
- [x] Styles inline pour le bouton (rouge avec hover)

### 3. ✅ URLs
- [x] URLs de report ajoutées dans `main/urls/escorts_urls.py`
  - `/escort/<slug>/report/` - Soumettre un signalement
  - `/my-reports/` - Voir mes signalements
  - `/report/<id>/status/` - Statut d'un signalement

### 4. ✅ Documentation
- [x] `EXPLICATION_SYSTEMES_MODERATION.md` (guide simple)
- [x] `SYSTEME_REPORT_COMPLET.md` (documentation technique)
- [x] `GUIDE_TEST_REPORT.md` (ce fichier)

---

## 🧪 TESTER LE SYSTÈME

### Test 1: Soumettre un Signalement

```bash
# 1. Lancer le serveur
cd /home/sacha/Public/test/fucknroses16
python3 manage.py runserver 8090

# 2. Ouvrir dans le navigateur
http://localhost:8090/

# 3. Aller sur n'importe quel profil d'escort
# Le bouton "🚨 Report" devrait être visible en haut à droite

# 4. Cliquer sur "Report"
# Vous serez redirigé vers: /escort/nom-escort/report/

# 5. Remplir le formulaire:
   - Raison: Choisir "Fake Photos / Not Real Person"
   - Description: "This profile uses stolen photos from Instagram..."
   - Email: (optionnel si anonyme)

# 6. Cliquer sur "Submit Report"
# Message de confirmation devrait s'afficher
```

### Test 2: Voir le Signalement dans l'Admin

```bash
# 1. Se connecter à l'admin
http://localhost:8090/admin/

# 2. Aller dans "Profile Reports"
http://localhost:8090/admin/main/profilereport/

# 3. Vous devriez voir:
   - Votre signalement avec status "⏳ PENDING"
   - Priority: "🟢 LOW" (car c'est le premier)
   - Raison: Badge rouge "Fake Photos"
   - Reporter: Votre nom ou "Anonymous"
   - Boutons "🔍 Review" et "❌ Dismiss"
```

### Test 3: Marquer comme "En cours de Review"

```bash
# Dans l'admin, sur votre signalement:
# 1. Cliquer sur "🔍 Review" dans la colonne "Quick Actions"
# 2. Le status devrait changer: "⏳ PENDING" → "🔍 IN REVIEW"
# 3. "Reviewed By" devrait afficher votre nom
```

### Test 4: Suspendre un Profil

```bash
# Dans l'admin:
# 1. Cocher la case de votre signalement
# 2. Dans le menu "Action" en haut, sélectionner:
#    "🔒 Suspend Profile"
# 3. Cliquer sur "Go"

# 4. Vérifier que le profil est suspendu:
#    - Aller sur le profil de l'escort
#    - Il ne devrait PLUS être visible
#    - Ou afficher un message "Profile suspended"

# 5. Vérifier dans l'admin du profil:
http://localhost:8090/admin/main/unicornescortprofile/
# Le profil devrait avoir:
   - is_active = False (❌)
   - suspension_reason = "Multiple reports: Fake Photos"
   - suspended_at = (date actuelle)
```

### Test 5: Bannir un Compte (PERMANENT)

```bash
# ⚠️ ATTENTION: C'est IRRÉVERSIBLE! Utiliser un profil de test!

# Dans l'admin:
# 1. Cocher la case d'un signalement
# 2. Action: "🚫 BAN Account (Permanent)"
# 3. Cliquer sur "Go"

# 4. Vérifier que le compte est banni:
#    - Le profil n'est PLUS visible
#    - L'escort ne peut PLUS se connecter
#    - user.is_active = False

# 5. Vérifier dans l'admin du profil:
# Le profil devrait avoir:
   - is_banned = True (🚫)
   - is_active = False (❌)
   - ban_reason = "Serious violation: Fake Photos"
   - banned_at = (date actuelle)

# 6. Essayer de se connecter avec ce compte:
#    - Aller sur /private-area/login/
#    - Essayer de se connecter
#    - Devrait afficher: "Account is inactive"
```

### Test 6: Signalements Multiples (Priorité Automatique)

```bash
# Créer plusieurs signalements pour le MÊME profil:

# 1. Signalement 1: Priority = 🟢 LOW (1 report)
# 2. Signalement 2: Priority = 🟡 MEDIUM (2 reports)
# 3. Signalement 3-4: Priority = 🟡 MEDIUM (3-4 reports)
# 4. Signalement 5-9: Priority = 🟠 HIGH (5-9 reports)
# 5. Signalement 10+: Priority = 🔴 CRITICAL (10+ reports)

# La priorité se calcule automatiquement!
```

### Test 7: Statistiques Admin

```bash
# Dans l'admin, sur un profil avec plusieurs signalements:

# 1. Ouvrir un signalement
# 2. Scroller vers le bas
# 3. Voir la section "Report Statistics":
   ⏳ Pending: 3
   🔍 In Review: 1
   ✅ Resolved: 2
   📊 Total: 6

# 4. Dans la liste, la colonne "Total Reports" affiche:
   🚨 10 (si ≥10 reports - CRITICAL)
   ⚠️ 5 (si ≥5 reports - HIGH)
   ⚡ 2 (si ≥2 reports - MEDIUM)
   ✓ 1 (si 1 report - LOW)
```

---

## 🎨 APPARENCE DU BOUTON REPORT

Le bouton "Report" apparaît sur chaque profil d'escort:

```
┌────────────────────────────────────────────┐
│  [Profile Name]                            │
│  ✅ VERIFIED  🎥 CREATOR  ❤️ Favorite  🚨 Report │
└────────────────────────────────────────────┘
```

**Style:**
- Couleur: Rouge (#dc3545)
- Icône: 🚨 (drapeau)
- Position: À droite des badges
- Hover: Fond rouge + bordure rouge
- Responsive: S'adapte mobile

---

## 🔍 VÉRIFICATIONS RAPIDES

### ✅ Checklist Installation

```bash
# 1. Migrations appliquées?
python3 manage.py showmigrations main | grep 0083
# Devrait montrer: [X] 0083_unicornescortprofile_ban_reason_and_more

# 2. Admin disponible?
# Ouvrir: http://localhost:8090/admin/main/profilereport/
# Devrait afficher l'interface admin

# 3. URLs fonctionnelles?
python3 manage.py show_urls | grep report
# Devrait montrer:
#   /escort/<slug:profile_slug>/report/
#   /my-reports/
#   /report/<int:report_id>/status/

# 4. Template existe?
ls -la templates/main/reports/report_profile.html
# Devrait afficher le fichier

# 5. Bouton visible?
# Aller sur un profil et vérifier le bouton "🚨 Report"
```

---

## 🐛 DÉPANNAGE

### Problème 1: "NoReverseMatch at /escort/..."

**Cause:** URLs mal configurées

**Solution:**
```bash
# Vérifier que les URLs sont bien dans escorts_urls.py
grep "report_profile" main/urls/escorts_urls.py

# Si rien, ajouter:
path('escort/<slug:profile_slug>/report/', report_views.report_profile, name='report_profile'),
```

### Problème 2: "TemplateDoesNotExist: main/reports/report_profile.html"

**Cause:** Template manquant

**Solution:**
```bash
# Créer le dossier si nécessaire
mkdir -p templates/main/reports

# Vérifier le template existe
ls templates/main/reports/report_profile.html
```

### Problème 3: Bouton Report invisible

**Cause:** Template pas à jour

**Solution:**
```bash
# Vérifier que le bouton est dans le template
grep "🚨 Report Button" templates/unicorn/escort_detail.html

# Si rien, ouvrir le template et ajouter le bouton (ligne ~1332)
```

### Problème 4: "relation 'main_profilereport' does not exist"

**Cause:** Migrations pas appliquées

**Solution:**
```bash
python3 manage.py migrate main
```

### Problème 5: Admin actions ne fonctionnent pas

**Cause:** Admin pas enregistré

**Solution:**
```bash
# Vérifier que l'admin est importé
grep "ProfileReport" main/admin/__init__.py

# Si rien, ajouter:
from .report_admin import ProfileReportAdmin
```

---

## 📊 RÉSUMÉ DES ACTIONS ADMIN

| Action | Effet sur Profil | Effet sur Compte | Réversible? |
|--------|------------------|------------------|-------------|
| **Dismiss** | Aucun | Aucun | Oui |
| **Warning** | Aucun | Email envoyé | Oui |
| **Suspend** | `is_active=False` | Compte actif | Oui (réactiver manuellement) |
| **Ban** | `is_banned=True`, `is_active=False` | `user.is_active=False` | Non (sauf manuellement) |

---

## 🎯 PROCHAINES ÉTAPES (Optionnelles)

### 1. Notifications Email aux Admins
Envoyer un email aux admins quand un signalement CRITICAL est créé

### 2. Dashboard Stats
Page admin avec graphiques des signalements

### 3. Système de Contestation
Permettre aux escorts de contester un ban

### 4. Rate Limiting
Limiter les signalements (max 5 par jour par IP)

### 5. Modération IA
Utiliser l'IA pour détecter les faux signalements

---

## ✅ C'EST PRÊT!

Le système de signalement est **100% fonctionnel** et prêt à l'emploi!

**Commencer à tester:**
```bash
python3 manage.py runserver 8090
```

Puis aller sur n'importe quel profil d'escort et cliquer sur "🚨 Report"!

---

**Créé le:** 7 Novembre 2025  
**Version:** 1.0  
**Status:** ✅ Prêt à utiliser

