# 🛡️ ADMIN DJANGO - SYSTÈME DE SIGNALEMENT - GUIDE COMPLET

## 📋 VUE D'ENSEMBLE

L'admin Django pour les **Profile Reports** est un système ultra-complet avec **6 actions admin** et des **statistiques en temps réel**.

---

## 🎯 ACCÈS À L'ADMIN

```bash
# URL Admin Reports
http://127.0.0.1:8091/admin/main/profilereport/

# Ou depuis l'admin principal
http://127.0.0.1:8091/admin/
→ Cliquer sur "Profile Reports"
```

---

## 📊 INTERFACE LISTE

### Colonnes Affichées

| Colonne | Description | Visual |
|---------|-------------|--------|
| **ID** | Numéro du report | `#42` |
| **Profile** | Lien vers le profil signalé | `[Sophia_Paris]` (cliquable) |
| **Reason** | Badge coloré de la raison | `📸 Fake Photos` (rouge) |
| **Priority** | Priorité calculée automatiquement | `🔴 CRITICAL` / `🟠 HIGH` / `🟡 MEDIUM` / `🟢 LOW` |
| **Status** | État du signalement | `⏳ Pending` / `🔍 In Review` / `✅ Resolved` / `❌ Dismissed` |
| **Reporter** | Qui a signalé | `👤 john_doe` (lien vers user) |
| **Total Reports** | Nombre total de reports pour ce profil | `🚨 10` (si ≥10) / `⚠️ 5` / `⚡ 2` / `✓ 1` |
| **Created** | Temps écoulé | `5m ago` / `2h ago` / `Yesterday` / `2024-11-07` |
| **Quick Actions** | Boutons rapides | `[🔍 Review]` `[❌ Dismiss]` |

### Exemple Visuel

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│  Profile Reports                                          [+ Add Profile Report]  │
├──────────────────────────────────────────────────────────────────────────────────┤
│  🔍 Search: ____________  [Search]                                               │
│                                                                                   │
│  Filters:                                                                         │
│  ☐ Status    ☐ Priority    ☐ Reason    ☐ Action Taken    ☐ Created At         │
├──────────────────────────────────────────────────────────────────────────────────┤
│ ☐ ID  Profile         Reason              Priority  Status      Reporter   Count│
├──────────────────────────────────────────────────────────────────────────────────┤
│ ☐ 15  [Sophia_Paris]  📸 Fake Photos      🔴 CRITICAL  ⏳ Pending  john_doe  🚨 12│
│       [🔍 Review] [❌ Dismiss]                                                    │
│                                                                                   │
│ ☐ 14  [Anna_Moscow]   💰 Scam/Fraud       🟠 HIGH      🔍 In Review admin_1  ⚠️ 6│
│       [🔍 Review] [❌ Dismiss]                                                    │
│                                                                                   │
│ ☐ 13  [Emma_London]   🔞 Underage         🟡 MEDIUM    ✅ Resolved  mary_j   ⚡ 3│
│                                                                                   │
└──────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔍 FILTRES DISPONIBLES

### 1. Filter par Status
- ⏳ **Pending** - En attente de traitement
- 🔍 **In Review** - En cours d'examen
- ✅ **Resolved** - Traité/résolu
- ❌ **Dismissed** - Rejeté (faux signalement)

### 2. Filter par Priority
- 🔴 **Critical** - 10+ reports pour ce profil
- 🟠 **High** - 5-9 reports
- 🟡 **Medium** - 2-4 reports
- 🟢 **Low** - 1 report

### 3. Filter par Reason
- 📸 Fake Photos
- 💰 Scam / Fraud
- 🔞 Underage
- 🎭 Stolen Content
- 📍 Fake Location
- 🚫 Inappropriate Content
- 📧 Spam
- ⚠️ Harassment
- ❓ Other

### 4. Filter par Action Taken
- ✅ None
- ⚠️ Warning
- 🔒 Profile Suspended
- 🚫 Account Banned
- 🗑️ Content Removed

### 5. Filter par Date
- Today
- Past 7 days
- This month
- This year

---

## 🔎 RECHERCHE

**Champs recherchables:**
- Nom de l'escort (`escort_name`)
- Username de l'escort
- Username du reporter
- Email du reporter
- Contenu de la description

**Exemple:**
```
Search: "fake photos paris"
→ Trouve tous les reports contenant ces mots
```

---

## 📝 DÉTAIL D'UN REPORT

Cliquer sur un report pour voir tous les détails:

```
┌─────────────────────────────────────────────────────────┐
│  📋 Report Information                                  │
├─────────────────────────────────────────────────────────┤
│  Reported Profile:  [Sophia_Paris] (lien cliquable)    │
│  Reason:           📸 Fake Photos / Not Real Person     │
│  Description:      "This girl uses photos from         │
│                     Instagram of @realmodel123.         │
│                     The photos are 5 years old..."      │
│  Priority:         🔴 CRITICAL                          │
├─────────────────────────────────────────────────────────┤
│  👤 Reporter                                            │
├─────────────────────────────────────────────────────────┤
│  Reported By:      [john_doe] (lien vers user)         │
│  Reporter Email:   (vide si membre)                     │
│  Reporter IP:      192.168.1.42                         │
├─────────────────────────────────────────────────────────┤
│  🔍 Moderation                                          │
├─────────────────────────────────────────────────────────┤
│  Status:           [Pending ▼]                          │
│  Action Taken:     [None ▼]                             │
│  Reviewed By:      (vide)                               │
│  Moderator Notes:  ___________________________          │
│                    ___________________________          │
├─────────────────────────────────────────────────────────┤
│  📊 Statistics                                          │
├─────────────────────────────────────────────────────────┤
│  ⏳ Pending:    3                                       │
│  🔍 In Review:  2                                       │
│  ✅ Resolved:   5                                       │
│  ──────────────────                                     │
│  📊 Total:      10                                      │
├─────────────────────────────────────────────────────────┤
│  🕐 Timestamps                                          │
├─────────────────────────────────────────────────────────┤
│  Created At:    2025-11-07 10:30:15                     │
│  Updated At:    2025-11-07 10:30:15                     │
│  Reviewed At:   (vide)                                  │
├─────────────────────────────────────────────────────────┤
│  [Save and continue editing]  [Save]  [Delete]         │
└─────────────────────────────────────────────────────────┘
```

---

## ⚡ ACTIONS ADMIN (En Masse)

### 1. 🔍 Mark as In Review

**Fonction:** Marquer comme "en cours d'examen"

**Utilisation:**
1. Cocher les reports à traiter
2. Action: `🔍 Mark as In Review`
3. Cliquer `Go`

**Effet:**
- Status → `IN_REVIEW`
- `reviewed_by` → Admin actuel
- Timestamp enregistré

### 2. ❌ Dismiss Reports

**Fonction:** Rejeter les signalements (faux positifs)

**Utilisation:**
1. Cocher les reports faux
2. Action: `❌ Dismiss Reports`
3. Cliquer `Go`

**Effet:**
- Status → `DISMISSED`
- Action → `NONE`
- Notes: "Dismissed by moderator"
- Message: `❌ X report(s) dismissed`

### 3. ⚠️ Send Warning

**Fonction:** Envoyer un avertissement à l'escort

**Utilisation:**
1. Cocher les reports
2. Action: `⚠️ Send Warning`
3. Cliquer `Go`

**Effet:**
- Status → `RESOLVED`
- Action → `WARNING`
- Email automatique envoyé à l'escort (TODO)
- Profil reste actif
- Message: `⚠️ Warning sent for X report(s)`

### 4. 🔒 Suspend Profile

**Fonction:** Suspendre temporairement le profil

**Utilisation:**
1. Cocher les reports
2. Action: `🔒 Suspend Profile`
3. Cliquer `Go`

**Effet sur le profil:**
```python
profile.is_active = False
profile.suspension_reason = "Multiple reports: Fake Photos"
profile.suspended_at = timezone.now()
```

**Résultat:**
- ❌ Profil **NON VISIBLE** sur le site
- ❌ N'apparaît **PAS** dans les recherches
- ✅ Compte utilisateur **RESTE ACTIF** (peut se connecter)
- ✅ Peut **CONTESTER** la suspension (TODO)
- ✅ **RÉVERSIBLE** (admin peut réactiver)

**Message:** `🔒 X profile(s) suspended`

### 5. 🚫 BAN Account (PERMANENT)

**Fonction:** Bannir définitivement le compte

**⚠️ ATTENTION: ACTION IRRÉVERSIBLE!**

**Utilisation:**
1. Cocher les reports **GRAVES**
2. Action: `🚫 BAN Account (Permanent)`
3. Cliquer `Go`

**Effet sur le profil:**
```python
profile.is_banned = True
profile.is_active = False
profile.ban_reason = "Serious violation: Fake Photos"
profile.banned_at = timezone.now()

# DÉSACTIVE LE COMPTE UTILISATEUR
profile.user.is_active = False
profile.user.save()
```

**Résultat:**
- ❌ Profil **NON VISIBLE** sur le site
- ❌ Compte **DÉSACTIVÉ** complètement
- ❌ **NE PEUT PLUS SE CONNECTER**
- ❌ **IRRÉVERSIBLE** (sauf intervention manuelle DB)
- 🚫 Status: **BANNED DÉFINITIVEMENT**

**Message:** `🚫 X account(s) BANNED`

### 6. ✅ Resolve (No Action)

**Fonction:** Marquer comme résolu sans action

**Utilisation:**
1. Cocher les reports mineurs
2. Action: `✅ Resolve (No Action)`
3. Cliquer `Go`

**Effet:**
- Status → `RESOLVED`
- Action → `NONE`
- Notes: "Resolved in bulk"
- Message: `✅ X report(s) resolved`

---

## 📈 PRIORITÉ AUTOMATIQUE

Le système calcule automatiquement la priorité basée sur le **nombre de reports actifs** pour le même profil dans les **30 derniers jours**:

```python
def calculate_priority(self):
    recent_reports = ProfileReport.objects.filter(
        reported_profile=self.reported_profile,
        created_at__gte=timezone.now() - timedelta(days=30),
        status__in=['PENDING', 'IN_REVIEW']
    ).count()
    
    if recent_reports >= 10:
        self.priority = 'CRITICAL'   # 🔴
    elif recent_reports >= 5:
        self.priority = 'HIGH'       # 🟠
    elif recent_reports >= 2:
        self.priority = 'MEDIUM'     # 🟡
    else:
        self.priority = 'LOW'        # 🟢
```

**Exemple:**
- Profile "Sophia" reçoit son **1er report** → 🟢 LOW
- Profile "Sophia" reçoit son **2ème report** → 🟡 MEDIUM
- Profile "Sophia" reçoit son **6ème report** → 🟠 HIGH
- Profile "Sophia" reçoit son **12ème report** → 🔴 CRITICAL

---

## 🎨 BADGES ET COULEURS

### Badges Reason

| Raison | Badge | Couleur |
|--------|-------|---------|
| Fake Photos | 📸 Fake Photos / Not Real Person | Rouge (`danger`) |
| Scam | 💰 Scam / Fraud / Fake Prices | Rouge (`danger`) |
| Underage | 🔞 Appears to be Underage | Rouge (`danger`) |
| Stolen Content | 🎭 Stolen Content / Identity Theft | Orange (`warning`) |
| Fake Location | 📍 Fake Location / Not Available | Orange (`warning`) |
| Inappropriate | 🚫 Inappropriate Content | Orange (`warning`) |
| Spam | 📧 Spam / Advertising | Bleu (`info`) |
| Harassment | ⚠️ Harassment / Threats | Rouge (`danger`) |
| Other | ❓ Other Reason | Gris (`secondary`) |

### Badges Priority

| Priority | Badge | Couleur |
|----------|-------|---------|
| CRITICAL | 🔴 CRITICAL | Rouge vif |
| HIGH | 🟠 HIGH | Orange |
| MEDIUM | 🟡 MEDIUM | Jaune |
| LOW | 🟢 LOW | Vert |

### Badges Status

| Status | Badge | Couleur |
|--------|-------|---------|
| PENDING | ⏳ Pending | Jaune |
| IN_REVIEW | 🔍 In Review | Bleu |
| RESOLVED | ✅ Resolved | Vert |
| DISMISSED | ❌ Dismissed | Gris |

---

## 🚀 WORKFLOW RECOMMANDÉ

### Scénario 1: Premier Report (🟢 LOW)

1. **Recevoir le report**
   - Priority: 🟢 LOW (1 seul report)
   - Status: ⏳ PENDING

2. **Examiner rapidement**
   - Cliquer sur le report
   - Lire la description
   - Vérifier le profil signalé

3. **Décision:**
   - **Si faux:** Action `❌ Dismiss`
   - **Si douteux:** Action `🔍 Mark as In Review` → surveiller
   - **Si vrai mais mineur:** Action `⚠️ Send Warning`
   - **Si grave:** Action `🔒 Suspend` ou `🚫 Ban`

### Scénario 2: Reports Multiples (🟠 HIGH / 🔴 CRITICAL)

1. **Alerte automatique**
   - Priority passe à 🔴 CRITICAL (10+ reports)
   - Colonne "Total Reports" montre `🚨 12`

2. **Investigation approfondie**
   - Ouvrir tous les reports pour ce profil
   - Vérifier si les reports sont similaires
   - Examiner le profil en détail
   - Checker l'historique de l'escort

3. **Action forte recommandée:**
   - 🔒 **Suspend Profile** (temporaire, réversible)
   - 🚫 **Ban Account** (permanent, GRAVE)

4. **Documentation:**
   - Remplir "Moderator Notes"
   - Indiquer la raison détaillée
   - Noter les preuves

### Scénario 3: Faux Reports

1. **Identifier le pattern**
   - Même reporter signale plusieurs profils
   - Descriptions vagues
   - Pas de preuves

2. **Action:**
   - Action `❌ Dismiss Reports` sur tous les reports
   - Ouvrir le profil du reporter
   - Envisager de **suspendre le compte du reporter** (TODO)

---

## 📊 STATISTIQUES EN TEMPS RÉEL

Dans la vue détail d'un report, section **Statistics**:

```
📊 Statistics
─────────────────────
⏳ Pending:    3     ← Reports en attente pour CE profil
🔍 In Review:  2     ← Reports en cours d'examen
✅ Resolved:   5     ← Reports déjà traités
──────────────────
📊 Total:      10    ← Total de tous les reports
```

**Utilité:**
- Voir rapidement si un profil est récurrent
- Identifier les "repeat offenders"
- Prioriser les investigations

---

## 🔗 LIENS RAPIDES DANS L'ADMIN

### 1. Lien vers le Profil Signalé
```
Reported Profile: [Sophia_Paris] ← cliquable
→ Ouvre l'admin du profil UnicornEscortProfile
```

### 2. Lien vers le Reporter
```
Reported By: [john_doe] ← cliquable
→ Ouvre l'admin du User
```

### 3. Quick Actions (dans la liste)
```
[🔍 Review]  ← Marquer comme In Review
[❌ Dismiss] ← Rejeter immédiatement
```

---

## 💡 TIPS ADMIN

### 1. Traiter en Priorité
```sql
-- Filtrer par:
Priority: CRITICAL
Status: PENDING

-- Résultat: Voir d'abord les plus urgents
```

### 2. Identifier les Profils à Problèmes
```sql
-- Filtrer par:
"Total Reports": ≥ 5

-- Résultat: Profils avec multiples signalements
```

### 3. Voir l'Activité Récente
```sql
-- Filtrer par:
Created At: Past 7 days

-- Résultat: Nouveaux signalements cette semaine
```

### 4. Surveiller les Actions Prises
```sql
-- Filtrer par:
Action Taken: Profile Suspended
Status: Resolved

-- Résultat: Profils suspendus récemment
```

---

## 🛠️ PERSONNALISATION ADMIN

Le fichier `main/admin/report_admin.py` peut être personnalisé:

### Ajouter une Action Custom

```python
def custom_action(self, request, queryset):
    """Votre action personnalisée"""
    for report in queryset:
        # Votre logique ici
        pass
    
    self.message_user(
        request,
        f'Action effectuée sur {queryset.count()} reports',
        messages.SUCCESS
    )

custom_action.short_description = "✨ Ma Action Custom"

# Ajouter à la liste des actions
actions = [
    # ... actions existantes ...
    'custom_action',
]
```

---

## 📞 BESOIN D'AIDE ?

### Vérifier les Reports en Base

```bash
python3 manage.py shell
```

```python
from main.models import ProfileReport

# Tous les reports pending
pending = ProfileReport.objects.filter(status='PENDING')
print(f"Reports en attente: {pending.count()}")

# Profils avec le plus de reports
from django.db.models import Count
top_reported = ProfileReport.objects.values(
    'reported_profile__escort_name'
).annotate(
    count=Count('id')
).order_by('-count')[:10]

for item in top_reported:
    print(f"{item['reported_profile__escort_name']}: {item['count']} reports")
```

---

## ✅ RÉSUMÉ

### Fonctionnalités Admin

✅ **Liste avec 8 colonnes** d'information  
✅ **5 filtres** puissants  
✅ **Recherche** sur 5 champs  
✅ **6 actions en masse**  
✅ **Statistiques** en temps réel  
✅ **Badges colorés** visuels  
✅ **Liens rapides** vers profils  
✅ **Priorité automatique**  
✅ **Quick Actions** (Review, Dismiss)  

### Actions Disponibles

| Action | Effet | Réversible |
|--------|-------|------------|
| Mark as In Review | Change status | ✅ Oui |
| Dismiss | Rejette le report | ✅ Oui |
| Send Warning | Email escort | ✅ Oui |
| Suspend Profile | Désactive profil | ✅ Oui |
| Ban Account | Bannit compte | ❌ Non |
| Resolve | Marque résolu | ✅ Oui |

---

**Admin URL:** http://127.0.0.1:8091/admin/main/profilereport/

**Créé le:** 7 Novembre 2025  
**Version:** 1.0  
**Status:** ✅ Opérationnel

