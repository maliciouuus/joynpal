# 🛡️ SYSTÈMES DE MODÉRATION - GUIDE COMPLET

## 📚 DEUX SYSTÈMES COMPLÉMENTAIRES

Ton site possède maintenant **deux systèmes de modération** qui fonctionnent ensemble:

---

## 1️⃣ SYSTÈME DE MODÉRATION AUTOMATIQUE (Déjà installé)

### 🎯 C'est quoi ?
Un système qui **détecte automatiquement** les changements de profils d'escorts et décide s'ils doivent être approuvés automatiquement ou vérifiés manuellement.

### 🔄 Comment ça marche ?

```
Escort modifie son profil
         ↓
Signal Django détecte le changement
         ↓
    ┌────────────┐
    │ Changement │
    │  mineur ?  │
    └────┬───┬───┘
         │   │
    OUI  │   │  NON
         ↓   ↓
   ✅ Auto   ⏳ Review
   Approuvé  Manuelle
```

### ✅ Auto-Approuvé (instantané):
- Changement de "About Me"
- Mise à jour des disponibilités
- Changement de prix (si < 30% de baisse)
- Ajout de photos (si profil déjà vérifié)

### ⏳ Review Manuelle (admin doit vérifier):
- Photo de vérification
- Changement de localisation
- Photo principale
- Première photo (nouveau profil)
- Baisse de prix > 30%

### 📧 Notifications
Les escorts reçoivent des emails dans leur langue:
- 🔍 "Ton profil est en cours de vérification"
- ✅ "Ton profil a été approuvé"
- ❌ "Tes changements ont été rejetés"

### 📊 Pour l'admin:
```bash
# Accéder aux changements en attente
http://localhost:8090/admin/main/profilechangerequest/

# Actions disponibles:
✅ Approve (approuver)
❌ Reject (rejeter)
🔍 Approve selected changes (en masse)
```

---

## 2️⃣ SYSTÈME DE SIGNALEMENT (REPORT) - **NOUVEAU!**

### 🎯 C'est quoi ?
Un système qui permet à **n'importe qui** (membres ou visiteurs) de signaler des profils suspects avec un bouton "Report".

### 🔄 Comment ça marche ?

```
👤 Utilisateur voit un profil suspect
         ↓
🚨 Clique sur "Report" 
         ↓
📝 Remplit formulaire:
   - Raison (Fake Photos, Scam, etc.)
   - Description détaillée
   - Email (optionnel)
         ↓
💾 Report enregistré
   - IP enregistrée
   - Priorité calculée automatiquement
         ↓
👨‍💼 Admin reçoit notification
   - Voit tous les reports pour ce profil
   - Décide de l'action
         ↓
    ┌──────────────┐
    │ Action Admin │
    └───┬──────────┘
        │
   ┌────┴───┬──────┬──────┐
   ▼        ▼      ▼      ▼
 Dismiss  Warning Suspend Ban
```

### 🚨 Raisons de Signalement:
- 📸 Fake Photos / Not Real Person
- 💰 Scam / Fraud / Fake Prices
- 🔞 Appears to be Underage
- 🎭 Stolen Content / Identity Theft
- 📍 Fake Location / Not Available
- 🚫 Inappropriate Content
- 📧 Spam / Advertising
- ⚠️ Harassment / Threats
- ❓ Other Reason

### ⚡ Priorité Automatique:
- **1 report** → 🟢 LOW
- **2-4 reports** → 🟡 MEDIUM
- **5-9 reports** → 🟠 HIGH
- **10+ reports** → 🔴 CRITICAL

### 👨‍💼 Actions Admin:

#### 1. ❌ Dismiss (Ignorer)
- Faux signalement
- Aucune action prise

#### 2. ⚠️ Warning (Avertissement)
- Envoie un email à l'escort
- Profil reste actif
- Compte reste actif

#### 3. 🔒 Suspend Profile (Suspension Temporaire)
- `is_active` = False
- Profil **non visible** sur le site
- Profil ne s'affiche pas dans les recherches
- **Peut être réactivé** plus tard
- Compte utilisateur **reste actif**

#### 4. 🚫 BAN Account (Bannissement Définitif)
- `is_banned` = True
- `is_active` = False
- Profil **non visible** sur le site
- Compte utilisateur **désactivé** (`user.is_active` = False)
- **Ne peut plus se connecter**
- **IRRÉVERSIBLE** (sauf manuellement)

### 📊 Pour l'admin:
```bash
# Accéder aux signalements
http://localhost:8090/admin/main/profilereport/

# Actions disponibles:
🔍 Mark as In Review (en cours de vérification)
❌ Dismiss Reports (ignorer)
⚠️ Send Warning (avertissement)
🔒 Suspend Profile (suspension)
🚫 BAN Account (bannissement permanent)
✅ Resolve (résoudre sans action)
```

---

## 🎨 AJOUTER LE BOUTON REPORT SUR LES PROFILS

### Option 1: Bouton Simple

Trouve le template du profil d'escort:
```bash
/templates/main/escorts/escort_detail.html
```

Ajoute ce code là où tu veux le bouton (généralement en haut):

```html
<!-- 🚨 Report Button -->
<div class="report-section" style="margin-bottom: 20px;">
    <a href="/escorts/profile/{{ profile.slug }}/report/" 
       class="btn btn-danger btn-sm">
        <i class="fas fa-flag"></i> 🚨 Report this Profile
    </a>
</div>
```

### Option 2: Bouton avec Modal (Popup)

```html
<!-- 🚨 Report Button -->
<button type="button" class="btn btn-outline-danger btn-sm" 
        data-bs-toggle="modal" data-bs-target="#reportModal">
    <i class="fas fa-flag"></i> Report
</button>

<!-- Modal -->
<div class="modal fade" id="reportModal" tabindex="-1">
    <div class="modal-dialog">
        <div class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title">🚨 Report Profile</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <p>Report {{ profile.escort_name }}'s profile if you notice:</p>
                <ul>
                    <li>Fake photos or identity</li>
                    <li>Scam or fraud</li>
                    <li>Inappropriate content</li>
                    <li>Other violations</li>
                </ul>
                <a href="/escorts/profile/{{ profile.slug }}/report/" 
                   class="btn btn-danger btn-block">
                    Continue to Report Form
                </a>
            </div>
        </div>
    </div>
</div>
```

---

## 🔗 AJOUTER LES URLs

### 1. Créer le fichier d'URLs si nécessaire

```bash
# Chercher ton fichier d'URLs des escorts
# Probablement dans main/urls/ ou main/urls.py
```

### 2. Ajouter ces URLs:

```python
from main.views import report_views

urlpatterns = [
    # ... URLs existantes ...
    
    # Report URLs
    path('profile/<slug:profile_slug>/report/', 
         report_views.report_profile, 
         name='report_profile'),
]
```

---

## 📊 COMMENT UTILISER (ADMIN)

### Scénario 1: Un profil reçoit 1 report

1. Va dans l'admin: `/admin/main/profilereport/`
2. Tu vois le report avec priorité 🟢 **LOW**
3. Tu cliques dessus et lis la description
4. **Options**:
   - Si c'est faux → **❌ Dismiss**
   - Si c'est mineur → **⚠️ Send Warning**
   - Si c'est grave → **🔒 Suspend** ou **🚫 Ban**

### Scénario 2: Un profil reçoit 10+ reports

1. Le profil apparaît avec priorité 🔴 **CRITICAL**
2. Tu vois "Total Reports: 🚨 10"
3. Tu cliques sur le profil signalé
4. Tu vois tous les signalements
5. **Action recommandée**: 
   - **🔒 Suspend Profile** (temporaire)
   - Ou **🚫 BAN Account** (permanent)

### Scénario 3: Suspend un profil

```python
# Sélectionner le(s) report(s)
# Action: "🔒 Suspend Profile"
# Résultat:
profile.is_active = False  # Profil invisible
profile.suspension_reason = "Multiple reports: Fake Photos"
profile.suspended_at = maintenant
# Le profil ne s'affiche PLUS sur le site
# Mais le compte utilisateur reste actif
```

### Scénario 4: Bannir un compte

```python
# Sélectionner le(s) report(s)
# Action: "🚫 BAN Account (Permanent)"
# Résultat:
profile.is_banned = True  # Compte banni
profile.is_active = False  # Profil invisible
profile.user.is_active = False  # Ne peut plus se connecter
# L'escort ne peut PLUS se connecter
# Le profil ne s'affiche PLUS sur le site
# IRRÉVERSIBLE (sauf manuellement)
```

---

## 🔍 VÉRIFIER QUE ÇA MARCHE

### Test 1: Créer un signalement

```bash
# 1. Lance ton serveur
python3 manage.py runserver

# 2. Va sur un profil d'escort
http://localhost:8090/escorts/profile/nom-escort/

# 3. Clique sur "Report" (si bouton ajouté)
# Ou va directement sur:
http://localhost:8090/escorts/profile/nom-escort/report/

# 4. Remplis le formulaire et soumets
```

### Test 2: Voir le signalement dans l'admin

```bash
# 1. Connecte-toi en admin
http://localhost:8090/admin/

# 2. Va dans "Profile Reports"
http://localhost:8090/admin/main/profilereport/

# 3. Tu devrais voir ton signalement
```

### Test 3: Suspendre un profil

```python
# 1. Dans l'admin, sélectionne un report
# 2. Action: "🔒 Suspend Profile"
# 3. Vérifie que le profil n'apparaît plus sur le site
```

### Test 4: Bannir un compte

```python
# 1. Dans l'admin, sélectionne un report
# 2. Action: "🚫 BAN Account (Permanent)"
# 3. Vérifie que:
#    - Le profil n'apparaît plus
#    - L'escort ne peut plus se connecter
```

---

## 📈 STATISTIQUES ADMIN

### Voir les profils suspects:

```python
# Dans la console Python
python3 manage.py shell

>>> from main.models import ProfileReport
>>> 
>>> # Profils avec 2+ reports
>>> suspicious = ProfileReport.get_suspicious_profiles()
>>> for profile in suspicious:
...     print(f"Profile: {profile['reported_profile']} - Reports: {profile['report_count']}")
>>>
>>> # Reports en attente
>>> pending = ProfileReport.objects.filter(status='PENDING').count()
>>> print(f"Reports en attente: {pending}")
>>>
>>> # Reports par raison
>>> by_reason = ProfileReport.objects.values('reason').annotate(count=Count('id'))
>>> for r in by_reason:
...     print(f"{r['reason']}: {r['count']}")
```

---

## 🎯 RÉSUMÉ DES DIFFÉRENCES

| Fonctionnalité | Système de Modération | Système de Signalement |
|----------------|----------------------|------------------------|
| **Objectif** | Vérifier les changements | Signaler les profils suspects |
| **Déclenché par** | Changements de profil | Utilisateurs/Visiteurs |
| **Automatique ?** | Oui (auto-approval) | Non (manuel) |
| **Action Admin** | Approve/Reject | Warning/Suspend/Ban |
| **Email Escort ?** | Oui | Non (sauf warning) |
| **Bannissement ?** | Non | Oui (🚫 Ban) |

---

## ✅ TODO LIST

- [x] Modèle ProfileReport créé
- [x] Admin ProfileReport configuré
- [x] Vue report_profile créée
- [x] Formulaire ProfileReportForm créé
- [x] Template report_profile.html créé
- [x] Migrations créées et appliquées
- [x] Champs ban/suspension ajoutés au profil
- [ ] **Ajouter bouton Report au template du profil**
- [ ] **Ajouter URLs de report**
- [ ] Tester le système
- [ ] (Optionnel) Notifications email aux admins

---

## 📞 BESOIN D'AIDE ?

Si tu as des questions ou des problèmes:
1. Lis le fichier `SYSTEME_REPORT_COMPLET.md` pour plus de détails
2. Vérifie les logs Django
3. Teste avec un profil de test

**Note**: Le système est **déjà fonctionnel** côté backend. Il ne te reste plus qu'à:
1. Ajouter le bouton "Report" au template du profil
2. Ajouter les URLs
3. Tester!

---

**Créé le:** 7 Novembre 2025  
**Version:** 1.0  
**Status:** ✅ Prêt à utiliser

