# 👨‍💼 GUIDE ADMIN - Comment Modérer les Profils

**Date:** 9 Novembre 2025  
**Système:** 100% Manuel - Pas d'auto-approve  
**Pour:** Toi et ton équipe admin

---

## 🎯 EN 3 ÉTAPES SIMPLES

### 1️⃣ ACCÉDER À LA LISTE
```
URL: http://127.0.0.1:8097/admin/main/unicornescortprofile/

Login avec ton compte admin
```

### 2️⃣ FILTRER LES PROFILS PENDING
```
1. Clic sur filtre "Moderation Status"
2. Sélectionner "PENDING_MODERATION"
3. Tu vois SEULEMENT les profils à vérifier
```

### 3️⃣ APPROUVER OU REJETER
```
Pour chaque profil:
- Clic sur nom → Review le profil
- Retour liste → Clic ✅ (approve) ou ❌ (reject)
- DONE!
```

---

## ✅ CE QUE TU DOIS VÉRIFIER

### 1. PHOTOS (10 secondes)
```
☐ Au moins 3 photos
☐ Photos claires (pas floues)
☐ Pas de nudité explicite (seins OK, parties génitales NON)
☐ Pas de photos volées/fausses
☐ Visage visible sur au moins 1 photo
```

**Rejeter si:**
- Moins de 3 photos
- Photos porno explicite
- Fausses photos (mannequins/célébrités)

### 2. DESCRIPTION (5 secondes)
```
☐ Description présente (min 50 caractères)
☐ Pas de spam ou liens externes
☐ Pas de langage vulgaire excessif
```

**Rejeter si:**
- Description vide
- Spam évident

### 3. TARIFS (5 secondes)
```
☐ Au moins 1 tarif défini
☐ Tarifs réalistes (50€ - 1000€)
```

**Rejeter si:**
- Tarifs absurdes (< 50€ ou > 5000€)

### 4. LOCALISATION (2 secondes)
```
☐ Pays sélectionné
☐ Ville sélectionnée
```

### 5. CONTACT (2 secondes)
```
☐ Au moins téléphone OU WhatsApp OU email
```

**TEMPS TOTAL: 30 secondes par profil** ⚡

---

## ⚡ WORKFLOW RAPIDE (10 profils en 5 minutes)

### Méthode 1: Un par un (Simple)
```
1. Liste PENDING
2. Clic sur un profil
3. Check rapide (30 sec)
4. Retour liste
5. Clic ✅ (OK) ou ❌ (problème)
6. Repeat
```

### Méthode 2: Multi-onglets (Plus rapide)
```
1. Liste PENDING
2. Ctrl+Click sur 10 profils → 10 onglets ouverts
3. Check chaque onglet (10 sec)
4. Ctrl+W ferme onglet
5. Retour liste
6. Clic ✅ sur tous les OK
7. Clic ❌ sur ceux avec problème
```

### Méthode 3: Bulk Approve (Le + rapide)
```
1. Liste PENDING
2. Review rapide 10-20 profils (20 sec chacun)
3. Cocher tous ceux qui sont OK
4. Action → "Approve Selected (PENDING only, max 50)"
5. Confirm → BOOM! Tous approuvés d'un coup + emails envoyés
```

---

## ✅ COMMENT APPROUVER

### Option A: Un par un (Bouton ✅ dans la liste)
```
1. Retour à la liste
2. Trouver le profil
3. Clic bouton ✅ VERT à droite
4. Confirmer dans popup
→ Profil approuvé + email "Your profile is LIVE!" envoyé
```

### Option B: Bulk (Plusieurs d'un coup)
```
1. Dans la liste, cocher 10-50 profils OK
2. Dropdown "Action" en haut
3. Sélectionner "Approve Selected"
4. Clic "Go"
5. Confirmer
→ Tous approuvés + emails envoyés
```

**Résultat:**
- `moderation_status` → ACTIVE
- `is_active` → True  
- Profil visible sur le site
- Email envoyé automatiquement

---

## ❌ COMMENT REJETER

### Un par un (Bouton ❌ dans la liste)
```
1. Clic bouton ❌ ROUGE
2. Popup demande la raison
3. Entrer raison CLAIRE pour l'escort:
   
   ✅ BONS EXEMPLES:
   "Photos floues, veuillez uploader 3 photos claires"
   "Minimum 3 photos requises"
   "Description trop courte, minimum 100 caractères"
   "Tarifs incohérents, vérifiez SVP"
   
   ❌ MAUVAIS EXEMPLES (trop vague):
   "Non"
   "Refusé"
   "Pas bon"

4. Confirmer
→ Profil rejeté + email avec raison envoyé
```

**Résultat:**
- `moderation_status` → REJECTED
- Profil reste invisible
- Email avec raison envoyé
- Escort peut corriger et re-soumettre

---

## 🎯 RAISONS DE REJET STANDARDS (Copy-Paste)

```
PHOTOS:
"Photos de mauvaise qualité. Veuillez uploader au moins 3 photos claires et récentes."

DESCRIPTION:
"Description trop courte. Minimum 100 caractères requis."

TARIFS:
"Tarifs manquants. Veuillez définir vos tarifs."

LOCALISATION:
"Localisation incomplète. Veuillez sélectionner votre pays et ville."

SPAM:
"Profil non conforme. Pas de liens externes ou spam autorisé."

FAUX:
"Photos non authentiques détectées. Veuillez utiliser vos vraies photos."
```

---

## 📊 TES OBJECTIFS

### Débutant (Jour 1-7)
```
- 20 profils/jour
- 2 minutes par profil  
- 40 minutes de travail
```

### Confirmé (Semaine 2-4)
```
- 50 profils/jour
- 1 minute par profil
- 50 minutes de travail
```

### Expert (Mois 2+)
```
- 100+ profils/jour
- 30 secondes par profil
- 50 minutes de travail
```

---

## 💡 ASTUCES PRO

### Astuce #1: Pattern Recognition
```
Après 100 profils, tu reconnais instantanément:
- Fausses photos (trop parfaites)
- Spam (même description copiée)
- Profils sérieux (photos naturelles)

Tu deviens 3x plus rapide avec l'expérience
```

### Astuce #2: Priorités
```
SI queue > 100 profils:
1. D'abord: Nouveaux profils (is_first_approval = Yes)
2. Ensuite: Re-modérations (profils déjà vérifiés avant)

Nouveaux profils = plus urgent (attendent pour aller live)
```

### Astuce #3: Raccourcis clavier
```
Ctrl+T: Nouvel onglet
Ctrl+W: Fermer onglet  
Ctrl+Click: Ouvrir dans nouvel onglet
Ctrl+Tab: Onglet suivant

→ Ouvre 10 profils d'un coup, review rapide, ferme au fur et à mesure
```

---

## ⚠️ ERREURS À ÉVITER

### ❌ ERREUR #1: Trop permissif
```
Si tu approuves 95%+ des profils:
→ Site aura des profils de mauvaise qualité
→ Réputation endommagée

Solution: Sois plus strict sur qualité photos
```

### ❌ ERREUR #2: Trop strict  
```
Si tu rejettes 40%+ des profils:
→ Escorts frustrés, abandonnent le site
→ Moins de profils sur le site

Solution: Sois plus flexible sur petits détails
```

### ❌ ERREUR #3: Raisons vagues
```
Mauvais: "Refusé" ← Escort ne sait pas quoi corriger
Bon: "Photos floues, veuillez uploader 3 photos claires"

L'escort DOIT comprendre exactement quoi changer
```

---

## 📈 GESTION DE MASSE

### Si tu as 10 profils pending
```
✅ Review 1 par 1, prends ton temps
⏱️ 30 minutes total
```

### Si tu as 50 profils pending  
```
✅ Bulk approve après review rapide
⏱️ 1 heure total
```

### Si tu as 100+ profils pending
```
1. Filtre "Is first approval = Yes" (nouveaux)
2. Review ces nouveaux en priorité
3. Bulk approve ceux qui sont OK
4. Re-modérations plus tard (moins urgent)

⏱️ 2-3 heures total
```

### Si tu as 500+ profils pending
```
⚠️ CRITIQUE - Besoin d'aide

Options:
1. Call backup admin
2. Prévenir sur le site: "Délai 48-72h"
3. Embaucher temp moderator
4. Reviewer seulement nouveaux profils (priority)
```

---

## 🆘 CAS PARTICULIERS

### Profil suspect (fausses photos, scam)
```
SI tu vois:
- Photos de célébrité
- Tarifs à 1€
- Email bizarre (test@test.com)
- Description "Test test"

ACTION:
1. ❌ REJECT immédiatement
2. Raison: "Profil frauduleux détecté"
3. Optionnel: Note admin: "Possible scammer"
```

### Profil borderline (pas sûr)
```
SI tu hésites:
- Photos moyennes (pas top mais pas fausses)
- Description courte mais OK
- Quelques détails manquants

RÈGLE:
Si tu hésites → REJETTE avec raison constructive
Mieux rejeter 1 bon profil (il corrigera)
Que d'approuver 1 mauvais (damage réputation)
```

### Profil parfait
```
SI:
- 5+ photos haute qualité
- Description complète et pro
- Tarifs cohérents
- Tout parfait

ACTION:
✅ APPROVE direct (10 secondes)
Pas besoin de review détaillée
```

---

## 📋 CHECKLIST QUOTIDIENNE

### MATIN (5 minutes)
```
☐ Login admin
☐ Check combien de profils PENDING
☐ Si > 100: Priorité sur nouveaux profils
☐ Si < 50: Relax, review normal
```

### PENDANT LE TRAVAIL (30-60 min)
```
☐ Review par batch de 10 profils
☐ Pause 2 min entre chaque batch
☐ Focus, pas de distraction
```

### FIN DE SESSION
```
☐ Check pending count
☐ Target: Au moins 50 profils de moins qu'au début
☐ Note profils suspects dans admin_notes
```

---

## 🎓 FORMATION NOUVEL ADMIN

### Jour 1 (30 minutes)
```
1. Tour du système (10 min)
   - Où est la liste
   - Comment filtrer
   - Boutons approve/reject

2. Review guidée (15 min)
   - Vérifier 5 profils ENSEMBLE
   - Expliquer chaque critère
   - Montrer bons vs mauvais exemples

3. Practice (5 min)
   - Laisser review 5 profils seul
   - Superviser
```

### Jour 2-3: Autonomie
```
- Review 20 profils/jour supervisé
- Feedback sur décisions
```

### Jour 4-5: Solo
```
- Review 50 profils/jour seul
- Spot check 10% des décisions
```

---

## 📊 MÉTRIQUES

### Combien de profils par jour?
```
1 admin, 4h de travail/jour:
- 30 sec/profil = 480 profils/jour ✅

3 admins, 4h chacun:  
- 30 sec/profil = 1,440 profils/jour ✅
```

### Rejection rate normale
```
✅ 10-20%: Normal
⚠️ > 30%: Tu es trop strict
⚠️ < 5%: Tu es trop permissif
```

### Temps d'attente target
```
✅ < 24h: Excellent
✅ < 48h: Acceptable  
⚠️ > 72h: Trop long (escorts partent)
```

---

## ⚡ RÉSUMÉ ULTRA-RAPIDE

```
1. URL: /admin/main/unicornescortprofile/
2. Filtre: PENDING_MODERATION
3. Pour chaque profil:
   - Photos OK? ✅
   - Description OK? ✅  
   - Tarifs OK? ✅
   - Localisation OK? ✅
   - Contact OK? ✅
4. SI tout OK:
   → Clic ✅ (approve)
5. SI problème:
   → Clic ❌ (reject) + raison claire
6. Repeat!
```

**OBJECTIF: 30 secondes par profil maximum** ⚡

---

## 🔥 TU ES PRÊT!

**COMMENCE MAINTENANT:**

```
1. Ouvre /admin/
2. Login
3. Unicorn Escort Profiles  
4. Filtre PENDING
5. Review ton premier profil
6. Approve ou reject
7. Next!
```

**Après 10 profils, tu seras déjà 2x plus rapide !**

**Après 100 profils, tu seras un expert ! 🚀**

---

## 📞 QUESTIONS FRÉQUENTES

### Q: Profil stuck en PENDING depuis 1 semaine?
```
A: Review et décide (approve ou reject)
   Si oublié, pas grave, review maintenant
```

### Q: Escort demande pourquoi rejeté?
```
A: Check l'email envoyé (contient la raison)
   Si raison pas claire, explique mieux
   Encourage à corriger et re-soumettre
```

### Q: Queue trop longue, je galère?
```
A: 
1. Focus sur nouveaux profils (is_first_approval = Yes)
2. Use bulk approve pour gagner temps
3. Demande backup admin si vraiment trop
```

### Q: Comment voir historique décisions?
```
A: 
- Dans profil, check "Moderation history" (JSON)
- Voir "Last approved by" et "Last approved at"
- "Admin notes" pour tes notes internes
```

---

**🎯 SYSTÈME SIMPLE ET EFFICACE ! De 0 à 10,000 profils sans galère !**

*Guide créé le 9 Novembre 2025*

