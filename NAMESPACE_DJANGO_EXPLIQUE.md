# 🔗 SYSTÈME DE NAMESPACE DJANGO - EXPLICATION COMPLÈTE

## 🎯 QU'EST-CE QU'UN NAMESPACE ?

Un **namespace** (espace de noms) permet d'organiser et d'éviter les conflits entre les URLs Django.

### Sans Namespace (❌ Problématique)

```python
# app1/urls.py
path('profile/', view1, name='profile')

# app2/urls.py  
path('account/', view2, name='profile')  # ❌ CONFLIT!

# Dans le template
{% url 'profile' %}  # 🤔 Laquelle utiliser ???
```

### Avec Namespace (✅ Solution)

```python
# project/urls.py
urlpatterns = [
    path('', include('app1.urls', namespace='app1')),
    path('', include('app2.urls', namespace='app2')),
]

# Dans le template
{% url 'app1:profile' %}  # ✅ Claire!
{% url 'app2:profile' %}  # ✅ Claire!
```

---

## 📁 CONFIGURATION DANS FUCKNROSES

### 1. Fichier Principal: `fucknroses/urls.py`

```python
from django.urls import path, include

urlpatterns += i18n_patterns(
    # Main app avec namespace 'main'
    path('', include('main.urls', namespace='main')),
    
    # Payments app avec namespace 'payments'  
    path('', include(('payments.urls', 'payments'), namespace='payments')),
)
```

**✅ Namespace principal: `main`**

### 2. App URLs: `main/urls/__init__.py`

```python
app_name = 'main'  # Définit le namespace

urlpatterns = [
    path("", include('main.urls.core_urls')),
    path("", include('main.urls.escorts_urls')),
    path("", include('main.urls.unicorn_urls')),
    path("", include('main.urls.user_urls')),
]
```

### 3. URLs Spécifiques: `main/urls/escorts_urls.py`

```python
# Pas de app_name ici, défini dans __init__.py

urlpatterns = [
    # Détail d'escort
    path('escort/<slug:slug>/', 
         unicorn_escort_detail, 
         name='unicorn_escort_detail'),  # ✅ Nom sans namespace
    
    # Report
    path('escort/<slug:profile_slug>/report/', 
         report_views.report_profile, 
         name='report_profile'),  # ✅ Nom sans namespace
]
```

---

## 🎨 UTILISATION DANS LES TEMPLATES

### ✅ Méthode Correcte

```django
{# Détail d'un profil #}
<a href="{% url 'main:unicorn_escort_detail' slug=profile.slug %}">
    Voir le profil
</a>

{# Signaler un profil #}
<a href="{% url 'main:report_profile' slug=profile.slug %}">
    🚨 Report
</a>

{# Mes signalements #}
<a href="{% url 'main:my_reports' %}">
    Mes reports
</a>
```

### ❌ Erreurs Communes

```django
{# ❌ ERREUR: Namespace 'escorts' n'existe pas #}
<a href="{% url 'escorts:report_profile' slug=profile.slug %}">

{# ❌ ERREUR: Nom d'URL incorrect #}
<a href="{% url 'main:escort_detail' slug=profile.slug %}">
                      ^^^^^^^^^^^^^
                      Devrait être 'unicorn_escort_detail'

{# ❌ ERREUR: Sans namespace #}
<a href="{% url 'report_profile' slug=profile.slug %}">
                ^^^^^^^^^^^^^
                Ambiguë si plusieurs apps ont cette URL
```

---

## 🐍 UTILISATION DANS LES VIEWS

### ✅ Méthode Correcte

```python
from django.shortcuts import redirect
from django.urls import reverse

def report_profile(request, profile_slug):
    # ...traitement...
    
    # Redirection avec namespace
    return redirect('main:unicorn_escort_detail', slug=profile_slug)
    
    # Ou avec reverse()
    url = reverse('main:unicorn_escort_detail', kwargs={'slug': profile_slug})
    return redirect(url)
```

### ❌ Erreurs Communes

```python
# ❌ ERREUR: Namespace incorrect
return redirect('escorts:escort_detail', slug=profile_slug)
# NoReverseMatch: 'escorts' is not a registered namespace

# ❌ ERREUR: Sans namespace (risqué)
return redirect('unicorn_escort_detail', slug=profile_slug)
# Peut fonctionner mais pas recommandé
```

---

## 🔍 DÉBOGAGE DES ERREURS DE NAMESPACE

### Erreur Typique

```
NoReverseMatch at /ru/escort/thomas45/report/
'escorts' is not a registered namespace
```

### Comment Déboguer

**1. Vérifier les namespaces disponibles:**

```bash
python3 manage.py shell
```

```python
from django.urls import get_resolver
resolver = get_resolver()

# Afficher tous les namespaces
print("Namespaces disponibles:")
for namespace in resolver.namespace_dict.keys():
    print(f"  - {namespace}")

# Résultat attendu:
# Namespaces disponibles:
#   - main
#   - payments
```

**2. Lister toutes les URLs avec leur namespace:**

```python
from django.urls import get_resolver

def show_urls(urllist, depth=0):
    for entry in urllist:
        if hasattr(entry, 'url_patterns'):
            show_urls(entry.url_patterns, depth + 1)
        else:
            print(f"{'  ' * depth}{entry.name} → {entry.pattern}")

resolver = get_resolver()
show_urls(resolver.url_patterns)
```

**3. Command Django personnalisée:**

```bash
python3 manage.py show_urls | grep report
```

Résultat:
```
main:report_profile        /escort/<slug:profile_slug>/report/
main:my_reports            /my-reports/
main:report_status         /report/<int:report_id>/status/
```

---

## 📊 STRUCTURE DES NAMESPACES DANS FUCKNROSES

```
fucknroses/
├── main (namespace: 'main')
│   ├── core_urls.py
│   │   ├── index              → main:index
│   │   ├── age_verification   → main:age_verification
│   │   └── video_gallery      → main:video_gallery
│   │
│   ├── escorts_urls.py
│   │   ├── unicorn_escort_detail  → main:unicorn_escort_detail
│   │   ├── list_escorts           → main:list_escorts
│   │   ├── report_profile         → main:report_profile ✅
│   │   └── my_reports             → main:my_reports ✅
│   │
│   ├── unicorn_urls.py
│   │   ├── toggle_unicorn_favorite → main:toggle_unicorn_favorite
│   │   └── submit_unicorn_review   → main:submit_unicorn_review
│   │
│   └── user_urls.py
│       ├── private_area       → main:private_area
│       └── settings           → main:settings
│
└── payments (namespace: 'payments')
    ├── create_payment         → payments:create_payment
    └── payment_success        → payments:payment_success
```

---

## ✅ CHECKLIST DE VÉRIFICATION

Quand tu ajoutes une nouvelle URL:

- [ ] **1. Définis le nom de l'URL (sans namespace)**
  ```python
  path('new-url/', view, name='my_url')  # ✅
  ```

- [ ] **2. Utilises le namespace 'main:' dans les templates**
  ```django
  {% url 'main:my_url' %}  # ✅
  ```

- [ ] **3. Utilises le namespace 'main:' dans les views**
  ```python
  return redirect('main:my_url')  # ✅
  ```

- [ ] **4. Testes l'URL**
  ```bash
  python3 manage.py shell
  >>> from django.urls import reverse
  >>> reverse('main:my_url')
  '/new-url/'  # ✅ Succès!
  ```

---

## 🎯 RÉSUMÉ POUR FUCKNROSES

| Ce que tu vois | Ce que ça signifie | Exemple |
|----------------|-------------------|---------|
| `'main:...'` | URL dans l'app principale | `'main:index'` |
| `'payments:...'` | URL dans l'app payments | `'payments:create_payment'` |
| `'admin:...'` | URL de l'admin Django | `'admin:index'` |
| Sans namespace | ❌ À éviter | `'index'` (ambigu) |

### URLs du Système de Report

| URL Template | Namespace Complet | Description |
|--------------|-------------------|-------------|
| `report_profile` | `main:report_profile` | Formulaire de signalement |
| `my_reports` | `main:my_reports` | Liste des signalements |
| `report_status` | `main:report_status` | Statut d'un signalement |
| `unicorn_escort_detail` | `main:unicorn_escort_detail` | Détail du profil |

---

## 🐛 ERREUR CORRIGÉE

### Avant (❌)

```python
# main/views/report_views.py ligne 78
return redirect('escorts:escort_detail', slug=profile.slug)
```

**Erreur:** `NoReverseMatch: 'escorts' is not a registered namespace`

### Après (✅)

```python
# main/views/report_views.py ligne 78
return redirect('main:unicorn_escort_detail', slug=profile.slug)
```

**Résultat:** ✅ Fonctionne!

---

## 📝 BONNES PRATIQUES

1. **Toujours utiliser le namespace** dans les templates et views
2. **Nommer les URLs de façon descriptive** (`unicorn_escort_detail` pas juste `detail`)
3. **Utiliser `reverse()` dans les tests** pour vérifier les URLs
4. **Documenter les URLs** dans un fichier README
5. **Tester après chaque ajout d'URL**

---

**Créé le:** 7 Novembre 2025  
**Version:** 1.0  
**Status:** ✅ Corrigé et documenté

