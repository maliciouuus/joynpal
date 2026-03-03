# 🧪 DEMO - SYSTÈME D'AFFILIATION

## 🎯 Comment tester le système d'affiliation

### 1️⃣ Test Manuel (Browser)

```bash
# Démarrer le serveur
python manage.py runserver

# Dans ton navigateur:
```

#### Étape 1: Visiter avec un code ref
```
http://127.0.0.1:8000/?ref=TEST123
```

#### Étape 2: Ouvrir la console développeur (F12)
```javascript
// Vérifier le cookie
document.cookie

// Tu devrais voir:
// affiliate_ref=TEST123
```

#### Étape 3: Naviguer sur différentes pages (SANS ref dans l'URL)
```
http://127.0.0.1:8000/escorts/
http://127.0.0.1:8000/videos/
http://127.0.0.1:8000/reviews/
```

#### Étape 4: Vérifier que le code persiste
```javascript
// Dans la console
document.cookie
// → affiliate_ref=TEST123 (toujours là!)
```

#### Étape 5: S'inscrire
```
http://127.0.0.1:8000/accounts/signup/
```

**Résultat attendu:**
- Le code `TEST123` sera automatiquement récupéré
- Notification envoyée à EscortDollars
- Conversion créée en DB

---

### 2️⃣ Test avec Python Shell

```bash
python manage.py shell
```

```python
from django.test import Client
from django.contrib.auth.models import User
from main.models import AffiliateTracking, AffiliateConversion

# Créer un client
client = Client()

# 1. Visiter avec ref
response = client.get('/escorts/?ref=DEMO2025')

# 2. Vérifier la session
print("Session:", client.session.get('affiliate_code'))
# → DEMO2025

# 3. Vérifier le cookie
print("Cookie:", response.cookies.get('affiliate_ref').value)
# → DEMO2025

# 4. Naviguer sans ref
response2 = client.get('/videos/')

# 5. Vérifier que ça persiste
print("Session après navigation:", client.session.get('affiliate_code'))
# → DEMO2025 (toujours là!)

# 6. Créer un affiliate en DB
affiliate = AffiliateTracking.objects.create(
    referral_code="DEMO2025",
    ambassador_id="demo_ambassador",
    is_active=True
)

# 7. Créer un user et une conversion
user = User.objects.create_user(
    username="testuser",
    email="test@example.com",
    password="testpass123"
)

conversion = AffiliateConversion.objects.create(
    affiliate_tracking=affiliate,
    user=user,
    conversion_type="signup",
    api_notification_sent=True
)

print("✅ Conversion créée:", conversion)
```

---

### 3️⃣ Test avec cURL

```bash
# 1. Visiter avec ref (récupérer le cookie)
curl -v "http://127.0.0.1:8000/?ref=CURL_TEST" \
  -c cookies.txt

# 2. Vérifier le cookie
cat cookies.txt
# → affiliate_ref	CURL_TEST

# 3. Naviguer avec le cookie (sans ref dans l'URL)
curl "http://127.0.0.1:8000/escorts/" \
  -b cookies.txt

# Le code persiste grâce au cookie!
```

---

### 4️⃣ Test Debug Mode

```bash
# Visiter avec debug_affiliate
http://127.0.0.1:8000/escorts/?ref=DEBUG_TEST&debug_affiliate

# Dans les logs Django, tu verras:
# ============================================================
# 🔍 AFFILIATE DEBUG INFO
# URL: /escorts/
# ?ref= parameter: DEBUG_TEST
# Session affiliate_code: DEBUG_TEST
# Cookie affiliate_ref: DEBUG_TEST
# ============================================================
```

---

### 5️⃣ Test URLs Différentes

Tous ces URLs doivent capturer le code ref:

```bash
# Homepage
http://127.0.0.1:8000/?ref=HOME_TEST

# Escorts
http://127.0.0.1:8000/escorts/?ref=ESCORTS_TEST

# Profil spécifique
http://127.0.0.1:8000/escort/some-profile/?ref=PROFILE_TEST

# Vidéos
http://127.0.0.1:8000/videos/?ref=VIDEO_TEST

# Reviews
http://127.0.0.1:8000/reviews/?ref=REVIEW_TEST

# Avec filtres
http://127.0.0.1:8000/escorts/?city=tel-aviv&age=25&ref=FILTER_TEST

# En hébreu
http://127.0.0.1:8000/he/escorts/?ref=HEBREW_TEST

# En russe
http://127.0.0.1:8000/ru/escorts/?ref=RUSSIAN_TEST
```

---

### 6️⃣ Test Workflow Complet

```python
from django.test import Client
from django.contrib.auth.models import User
from main.models import AffiliateTracking, AffiliateConversion, UserProfile
from main.affiliate_service import AffiliateService

# Setup
client = Client()

# 1. Créer un affiliate
affiliate = AffiliateTracking.objects.create(
    referral_code="WORKFLOW_TEST",
    ambassador_id="workflow_ambassador",
    is_active=True
)

# 2. User visite avec ref
response = client.get('/?ref=WORKFLOW_TEST')
print("✅ Step 1: Visited with ref")

# 3. User navigue (sans ref)
client.get('/escorts/')
client.get('/videos/')
client.get('/reviews/')
print("✅ Step 2: Navigated (ref persists)")

# 4. User s'inscrit (simulation simplifiée)
user = User.objects.create_user(
    username="workflow_user",
    email="workflow@example.com",
    password="testpass123"
)

# Créer le profil
UserProfile.objects.create(
    user=user,
    account_type="member"
)

# Récupérer le code ref de la session
ref_code = client.session.get('affiliate_code')
print(f"✅ Step 3: User signed up (ref: {ref_code})")

# 5. Notifier EscortDollars (simulation)
if ref_code:
    AffiliateService.store_affiliate_data(user, ref_code)
    print("✅ Step 4: Affiliate data stored")

# 6. Vérifier la conversion
conversion = AffiliateConversion.objects.filter(
    user=user,
    affiliate_tracking=affiliate
).first()

if conversion:
    print(f"✅ Step 5: Conversion created!")
    print(f"   - User: {conversion.user.username}")
    print(f"   - Ref Code: {conversion.affiliate_tracking.referral_code}")
    print(f"   - Type: {conversion.conversion_type}")
else:
    print("❌ No conversion found")
```

---

### 7️⃣ Test Cas Limites

```python
from django.test import Client

client = Client()

# Test 1: Code vide
response = client.get('/?ref=')
assert client.session.get('affiliate_code') is None
print("✅ Test 1: Empty ref rejected")

# Test 2: Code avec espaces
response = client.get('/?ref=  SPACES  ')
assert client.session.get('affiliate_code') == 'SPACES'
print("✅ Test 2: Spaces trimmed")

# Test 3: Code invalide (caractères spéciaux)
response = client.get('/?ref=TEST@123')
assert client.session.get('affiliate_code') is None
print("✅ Test 3: Invalid chars rejected")

# Test 4: Code valide (avec underscore)
response = client.get('/?ref=TEST_123')
assert client.session.get('affiliate_code') == 'TEST_123'
print("✅ Test 4: Underscore accepted")

# Test 5: Code valide (avec tiret)
response = client.get('/?ref=TEST-123')
assert client.session.get('affiliate_code') == 'TEST-123'
print("✅ Test 5: Dash accepted")

# Test 6: Nouveau code écrase l'ancien
response = client.get('/?ref=OLD_CODE')
assert client.session.get('affiliate_code') == 'OLD_CODE'
response = client.get('/?ref=NEW_CODE')
assert client.session.get('affiliate_code') == 'NEW_CODE'
print("✅ Test 6: New code overwrites old")
```

---

### 8️⃣ Vérifier en Django Admin

```bash
# 1. Accéder au Django Admin
http://127.0.0.1:8000/admin/

# 2. Voir les Affiliate Trackings
http://127.0.0.1:8000/admin/main/affiliatetracking/

# 3. Voir les Conversions
http://127.0.0.1:8000/admin/main/affiliateconversion/

# 4. Filtrer par code ref
http://127.0.0.1:8000/admin/main/affiliateconversion/?affiliate_tracking__referral_code=TEST123
```

---

### 9️⃣ Test avec Postman/Insomnia

```
GET http://127.0.0.1:8000/?ref=POSTMAN_TEST

Headers:
  Cookie: (laisser vide la première fois)

Response Headers:
  Set-Cookie: affiliate_ref=POSTMAN_TEST; Max-Age=7776000; ...

Ensuite, faire une 2e requête SANS ref:
GET http://127.0.0.1:8000/escorts/

Headers:
  Cookie: affiliate_ref=POSTMAN_TEST

→ Le code persiste!
```

---

### 🔟 Test Production

```bash
# Sur ton serveur de production
curl -v "https://fucknroses.com/?ref=PROD_TEST" -c cookies.txt

# Vérifier le cookie
cat cookies.txt

# Naviguer avec le cookie
curl "https://fucknroses.com/escorts/" -b cookies.txt
```

---

## ✅ RÉSULTATS ATTENDUS

### Tous les tests doivent montrer:

1. ✅ Le code ref est capturé depuis l'URL
2. ✅ Le code est stocké en session Django
3. ✅ Le code est stocké en cookie (90 jours)
4. ✅ Le code persiste lors de la navigation
5. ✅ Le code est utilisé lors de l'inscription
6. ✅ Une conversion est créée en DB
7. ✅ EscortDollars est notifié (logs)

---

## 🐛 TROUBLESHOOTING

### Le code n'est pas capturé?

```python
# Vérifier que le middleware est activé
from django.conf import settings
print(settings.MIDDLEWARE)
# → Doit contenir 'main.middleware_affiliate.AffiliateTrackingMiddleware'
```

### Le cookie n'est pas défini?

```python
# Vérifier les settings du cookie
from django.conf import settings
print(f"DEBUG: {settings.DEBUG}")
print(f"SECURE: {not settings.DEBUG}")
# → En dev, secure=False; en prod, secure=True
```

### Le code ne persiste pas?

```python
# Vérifier la session
from django.test import Client
client = Client()
client.get('/?ref=TEST')
print(client.session.items())
# → Doit contenir 'affiliate_code': 'TEST'
```

---

**Bon test!** 🚀

