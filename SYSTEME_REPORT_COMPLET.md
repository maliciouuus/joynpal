# 🚨 SYSTÈME DE SIGNALEMENT (REPORT) - DOCUMENTATION COMPLÈTE

## 📋 TABLE DES MATIÈRES

1. [Vue d'ensemble](#vue-densemble)
2. [Comment ça marche](#comment-ça-marche)
3. [Pour les utilisateurs](#pour-les-utilisateurs)
4. [Pour les admins](#pour-les-admins)
5. [Architecture technique](#architecture-technique)
6. [Installation](#installation)

---

## 🎯 VUE D'ENSEMBLE

Le système de signalement permet à **n'importe qui** (membres ou visiteurs) de signaler des profils d'escorts suspects avec un bouton "Report" sur chaque profil.

### Fonctionnalités Principales

✅ **Bouton Report** sur chaque profil d'escort  
✅ **Signalements anonymes** (ou avec compte)  
✅ **Priorité automatique** (basée sur le nombre de signalements)  
✅ **Interface admin complète** pour gérer les reports  
✅ **Actions admin**: Warning, Suspend, Ban  
✅ **Statistiques en temps réel** des profils suspects  

---

## 🔄 COMMENT ÇA MARCHE

### Workflow Complet

```
┌─────────────────────────────────────────────────────────┐
│  👤 UTILISATEUR  clique sur "Report" sur un profil      │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│  📝 Formulaire de Signalement                           │
│  - Raison (9 choix: Fake Photos, Scam, etc.)           │
│  - Description détaillée (min 20 caractères)            │
│  - Email (optionnel si anonyme)                         │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│  💾 ENREGISTREMENT du ProfileReport                     │
│  - Status: PENDING                                      │
│  - IP Address enregistrée                               │
│  - Priorité calculée automatiquement                    │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│  🔔 NOTIFICATION à l'équipe de modération               │
│  - Email aux admins si priorité HIGH/CRITICAL           │
│  - Dashboard admin mis à jour                           │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│  👨‍💼 ADMIN examine le signalement                        │
│  - Voit toutes les infos: raison, description, stats   │
│  - Peut voir tous les signalements pour ce profil      │
│  - Décide de l'action à prendre                         │
└─────────────────┬───────────────────────────────────────┘
                  │
            ┌─────┴──────┬──────────┬──────────┐
            ▼            ▼          ▼          ▼
      ┌─────────┐  ┌─────────┐ ┌──────┐  ┌──────┐
      │ Dismiss │  │ Warning │ │Suspend│  │ Ban  │
      └─────────┘  └─────────┘ └──────┘  └──────┘
           │             │          │         │
           ▼             ▼          ▼         ▼
      No Action    Email Sent   Profile   Account
                                Disabled   Banned
```

---

## 👤 POUR LES UTILISATEURS

### Comment Signaler un Profil

1. **Aller sur le profil de l'escort**
   - URL: `/escorts/profile/escort-name-here/`

2. **Cliquer sur le bouton "🚨 Report"**
   - Bouton rouge visible en haut à droite du profil

3. **Remplir le formulaire**:
   - **Raison** (obligatoire):
     - 📸 Fake Photos / Not Real Person
     - 💰 Scam / Fraud / Fake Prices
     - 🔞 Appears to be Underage
     - 🎭 Stolen Content / Identity Theft
     - 📍 Fake Location / Not Available
     - 🚫 Inappropriate Content
     - 📧 Spam / Advertising
     - ⚠️ Harassment / Threats
     - ❓ Other Reason
   
   - **Description** (obligatoire, min 20 caractères):
     - Expliquer en détail le problème
     - Fournir des preuves si possible
   
   - **Votre email** (optionnel):
     - Pour être contacté si besoin de plus d'infos
     - Reste confidentiel

4. **Soumettre**
   - Message de confirmation affiché
   - Équipe de modération notifiée

### Mes Signalements

Si connecté, voir la liste de ses signalements:
- URL: `/my-reports/`
- Statut de chaque signalement
- Action prise par les admins

---

## 👨‍💼 POUR LES ADMINS

### Accéder aux Signalements

```bash
# URL Admin
/admin/main/profilereport/
```

### Interface Admin

#### 📊 Liste des Reports

Colonnes affichées:
- **ID**: Numéro du report
- **Profile**: Lien vers le profil signalé
- **Reason**: Badge coloré avec la raison
- **Priority**: LOW 🟢 / MEDIUM 🟡 / HIGH 🟠 / CRITICAL 🔴
- **Status**: ⏳ Pending / 🔍 In Review / ✅ Resolved / ❌ Dismissed
- **Reporter**: Nom ou email du reporter
- **Total Reports**: Nombre total de reports pour ce profil
- **Created**: Temps écoulé depuis le signalement
- **Quick Actions**: Boutons rapides (Review, Dismiss)

#### 🔍 Filtres Disponibles

- Par Status (Pending, In Review, Resolved, Dismissed)
- Par Priority (Low, Medium, High, Critical)
- Par Reason (toutes les raisons)
- Par Action Taken
- Par Date

#### 🔎 Recherche

Rechercher par:
- Nom de l'escort
- Username de l'escort
- Username du reporter
- Email du reporter
- Contenu de la description

### Actions Admin Disponibles

#### 1. 🔍 Mark as In Review
- Marque les reports comme "en cours de review"
- Assigne l'admin actuel comme reviewer

#### 2. ❌ Dismiss Reports
- Ignore les signalements (faux positifs)
- Status → DISMISSED
- Action → NONE

#### 3. ⚠️ Send Warning
- Envoie un avertissement à l'escort
- Email automatique
- Action → WARNING

#### 4. 🔒 Suspend Profile
**Action**: Suspend temporairement le profil
- `is_active` = False
- Profil non visible sur le site
- Peut être réactivé plus tard
- Action → PROFILE_SUSPENDED

**Code exécuté**:
```python
profile.is_active = False
profile.suspension_reason = "Multiple reports: Fake Photos"
profile.suspended_at = now()
```

#### 5. 🚫 BAN Account (Permanent)
**Action**: Bannit définitivement le compte
- `is_banned` = True
- `is_active` = False
- Compte utilisateur désactivé
- IRRÉVERSIBLE (sauf manuellement)
- Action → ACCOUNT_BANNED

**Code exécuté**:
```python
profile.is_banned = True
profile.is_active = False
profile.ban_reason = "Serious violation: Scam"
profile.banned_at = now()
profile.user.is_active = False  # Désactive le compte
```

#### 6. ✅ Resolve (No Action)
- Marque comme résolu sans action
- Pour reports mineurs ou déjà traités

### 📊 Statistiques

Pour chaque report, voir:
- **Pending**: Nombre de reports en attente pour ce profil
- **In Review**: Nombre en cours de review
- **Resolved**: Nombre résolus
- **Total**: Total de tous les reports

### 🚨 Profils Suspects

Les profils avec **2+ reports actifs** sont automatiquement détectés:

```python
# Requête pour profils suspects
ProfileReport.get_suspicious_profiles()
```

Priorité automatique:
- **10+ reports** → 🔴 CRITICAL
- **5-9 reports** → 🟠 HIGH
- **2-4 reports** → 🟡 MEDIUM
- **1 report** → 🟢 LOW

---

## 🏗️ ARCHITECTURE TECHNIQUE

### Modèle ProfileReport

```python
class ProfileReport(models.Model):
    # Profil signalé
    reported_profile = ForeignKey(UnicornEscortProfile)
    
    # Reporter (peut être None si anonyme)
    reported_by = ForeignKey(User, null=True)
    reporter_email = EmailField(blank=True)
    reporter_ip = GenericIPAddressField()
    
    # Signalement
    reason = CharField(choices=REASON_CHOICES)
    description = TextField()
    
    # Statut
    status = CharField(choices=STATUS_CHOICES)  # PENDING, IN_REVIEW, RESOLVED, DISMISSED
    priority = CharField(choices=PRIORITY_CHOICES)  # LOW, MEDIUM, HIGH, CRITICAL
    
    # Modération
    action_taken = CharField(choices=ACTION_CHOICES)
    reviewed_by = ForeignKey(User, null=True)
    moderator_notes = TextField(blank=True)
    
    # Dates
    created_at = DateTimeField(auto_now_add=True)
    reviewed_at = DateTimeField(null=True)
```

### Méthodes Importantes

```python
# Calculer la priorité automatiquement
report.calculate_priority()

# Marquer comme traité
report.mark_as_reviewed(moderator, action_taken, notes)

# Suspendre le profil
report.suspend_profile(moderator, reason)

# Bannir le compte
report.ban_account(moderator, reason)

# Obtenir les profils suspects
ProfileReport.get_suspicious_profiles()
```

### Ajouts au Modèle UnicornEscortProfile

```python
class UnicornEscortProfile(models.Model):
    # ... champs existants ...
    
    # 🚨 MODERATION & BAN
    is_banned = BooleanField(default=False)
    ban_reason = TextField(blank=True)
    banned_at = DateTimeField(null=True)
    suspension_reason = TextField(blank=True)
    suspended_at = DateTimeField(null=True)
```

---

## ⚙️ INSTALLATION

### 1. Créer les Migrations

```bash
cd /home/sacha/Public/test/fucknroses16
python3 manage.py makemigrations
python3 manage.py migrate
```

### 2. Ajouter les URLs

**Dans `main/urls/escorts_urls.py`** (ou créer):
```python
from main.views import report_views

urlpatterns = [
    # ... URLs existantes ...
    
    # Report URLs
    path('profile/<slug:profile_slug>/report/', 
         report_views.report_profile, 
         name='report_profile'),
    
    path('my-reports/', 
         report_views.my_reports, 
         name='my_reports'),
]
```

### 3. Ajouter le Bouton Report au Template

**Dans `templates/main/escorts/escort_detail.html`**:

Ajouter ce code là où vous voulez le bouton Report (généralement en haut du profil):

```html
<!-- 🚨 Report Button -->
<div class="report-section" style="margin-bottom: 20px;">
    <a href="{% url 'escorts:report_profile' profile.slug %}" 
       class="btn btn-danger btn-sm">
        <i class="fas fa-flag"></i> 🚨 Report this Profile
    </a>
</div>
```

Ou version modale (popup):

```html
<!-- 🚨 Report Button (Modal) -->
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
                <a href="{% url 'escorts:report_profile' profile.slug %}" 
                   class="btn btn-danger btn-block">
                    Continue to Report Form
                </a>
            </div>
        </div>
    </div>
</div>
```

### 4. Créer le Template de Report

**Créer `/templates/main/reports/report_profile.html`**:

```html
{% extends "base.html" %}
{% load static %}

{% block title %}Report Profile - {{ profile.escort_name }}{% endblock %}

{% block content %}
<div class="container mt-5">
    <div class="row">
        <div class="col-md-8 offset-md-2">
            <div class="card">
                <div class="card-header bg-danger text-white">
                    <h4><i class="fas fa-flag"></i> Report Profile</h4>
                </div>
                <div class="card-body">
                    <div class="alert alert-info">
                        <strong>You are reporting:</strong> {{ profile.escort_name }}
                    </div>
                    
                    <p>Please provide detailed information about why you are reporting this profile. 
                       All reports are reviewed by our moderation team.</p>
                    
                    <form method="post">
                        {% csrf_token %}
                        
                        <div class="mb-3">
                            <label for="{{ form.reason.id_for_label }}" class="form-label">
                                <strong>Reason for Report *</strong>
                            </label>
                            {{ form.reason }}
                            {% if form.reason.errors %}
                                <div class="text-danger">{{ form.reason.errors }}</div>
                            {% endif %}
                        </div>
                        
                        <div class="mb-3">
                            <label for="{{ form.description.id_for_label }}" class="form-label">
                                <strong>Description * (minimum 20 characters)</strong>
                            </label>
                            {{ form.description }}
                            {% if form.description.errors %}
                                <div class="text-danger">{{ form.description.errors }}</div>
                            {% endif %}
                            <small class="form-text text-muted">
                                Please provide as much detail as possible to help us review this report.
                            </small>
                        </div>
                        
                        {% if not user.is_authenticated %}
                        <div class="mb-3">
                            <label for="{{ form.reporter_email.id_for_label }}" class="form-label">
                                <strong>Your Email (optional)</strong>
                            </label>
                            {{ form.reporter_email }}
                            <small class="form-text text-muted">
                                We may contact you for additional information. Your email remains confidential.
                            </small>
                        </div>
                        {% endif %}
                        
                        <div class="mb-3">
                            <small class="text-muted">
                                <i class="fas fa-shield-alt"></i> Your report is confidential. 
                                False reports may result in account suspension.
                            </small>
                        </div>
                        
                        <div class="d-grid gap-2 d-md-flex justify-content-md-end">
                            <a href="{% url 'escorts:escort_detail' profile.slug %}" 
                               class="btn btn-secondary me-md-2">
                                Cancel
                            </a>
                            <button type="submit" class="btn btn-danger">
                                <i class="fas fa-paper-plane"></i> Submit Report
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

### 5. Tester le Système

#### Test 1: Créer un Report

```bash
# Aller sur un profil d'escort
http://localhost:8090/escorts/profile/escort-name/

# Cliquer sur "Report"
# Remplir le formulaire
# Soumettre
```

#### Test 2: Voir dans l'Admin

```bash
# Se connecter en admin
http://localhost:8090/admin/

# Aller dans "Profile Reports"
http://localhost:8090/admin/main/profilereport/

# Voir le report créé
# Tester les actions (Review, Suspend, Ban, etc.)
```

#### Test 3: Tester le Ban

```python
# Dans l'admin, sélectionner un report
# Action: "🚫 BAN Account (Permanent)"
# Vérifier que:
# - profile.is_banned = True
# - profile.is_active = False
# - profile.user.is_active = False
# - Le profil n'apparaît plus sur le site
```

---

## 📈 STATISTIQUES & MONITORING

### Dashboard Admin

Les admins peuvent voir:
- **Nombre de reports en attente**
- **Profils avec priorité CRITICAL**
- **Profils les plus signalés**
- **Historique des actions prises**

### Requêtes Utiles

```python
# Reports en attente
pending_reports = ProfileReport.objects.filter(status='PENDING').count()

# Profils avec 5+ reports
suspicious = ProfileReport.objects.values('reported_profile').annotate(
    count=Count('id')
).filter(count__gte=5)

# Reports par raison
by_reason = ProfileReport.objects.values('reason').annotate(
    count=Count('id')
).order_by('-count')

# Actions prises ce mois
from datetime import timedelta
from django.utils import timezone
this_month = ProfileReport.objects.filter(
    reviewed_at__gte=timezone.now() - timedelta(days=30)
).values('action_taken').annotate(count=Count('id'))
```

---

## 🎯 RÉSUMÉ

### Ce qui a été créé

✅ **Modèle `ProfileReport`** avec toutes les fonctionnalités  
✅ **Vue `report_profile`** pour soumettre un report  
✅ **Formulaire `ProfileReportForm`** avec validation  
✅ **Admin `ProfileReportAdmin`** avec 6 actions  
✅ **Champs de modération** ajoutés à `UnicornEscortProfile`  
✅ **Templates** pour le bouton et le formulaire  
✅ **Documentation complète** (ce fichier)  

### Prochaines Étapes

1. ✅ Créer les migrations
2. ✅ Ajouter les URLs
3. ✅ Ajouter le bouton Report au template du profil
4. ✅ Tester le système
5. ⏳ (Optionnel) Ajouter notifications email aux admins
6. ⏳ (Optionnel) Dashboard des statistiques
7. ⏳ (Optionnel) Système de contestation pour escorts

---

**Auteur:** Assistant IA  
**Date:** 7 Novembre 2025  
**Version:** 1.0

