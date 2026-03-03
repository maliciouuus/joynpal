# 🎯 FILTRES SIMPLES CÔTÉ TEMPLATE

## ✅ CE QUI A ÉTÉ CRÉÉ

Deux templates de filtres simples qui utilisent les **modèles Unicorn** et les **traductions JSON** :

1. **`templates/includes/simple_filters.html`** - Template simple avec filtres essentiels
2. **`templates/includes/simple_filters_auto.html`** - Template automatique qui génère depuis `filter_form`

---

## 🎯 COMMENT UTILISER

### **Option 1 : Template Simple (Filtres essentiels)**

```django
{% include 'includes/simple_filters.html' %}
```

**Avantages** :
- ✅ Filtres essentiels hardcodés
- ✅ Utilise les traductions JSON (`tm` tag)
- ✅ Simple et rapide

### **Option 2 : Template Automatique (Généré depuis les modèles)**

```django
{% include 'includes/simple_filters_auto.html' %}
```

**Avantages** :
- ✅ Génère automatiquement depuis `filter_form`
- ✅ Utilise les choix des modèles Unicorn
- ✅ Traductions JSON automatiques via `tm` tag
- ✅ S'adapte automatiquement si on ajoute des champs

---

## 📋 PRINCIPE

### **1. Les modèles Unicorn définissent les choix**

```python
# Dans UnicornEscortProfile
gender = models.CharField(choices=[
    ('female', 'Female'),
    ('male', 'Male'),
    ('transsexual', 'Transsexual'),
])
```

### **2. Le formulaire Django lit les modèles**

```python
# Dans escort_filter_form.py
# Les choix sont générés depuis les modèles dans __init__()
choices = filter_service.get_filter_choices_from_models()
self.fields['gender'].choices = choices['gender']
```

### **3. Le template utilise les choix + traductions JSON**

```django
{% for choice in filter_form.gender.field.choices %}
    {% if choice.0 %}
    <option value="{{ choice.0 }}" {% if request.GET.gender == choice.0 %}selected{% endif %}>
        {% tm choice.0 "components/filters" choice.1 %}
    </option>
    {% endif %}
{% endfor %}
```

**Le tag `tm`** :
- Cherche la clé `choice.0` (ex: `"female"`) dans `translations/components/filters/en.json`
- Si trouvé → utilise la traduction
- Sinon → utilise le fallback `choice.1` (ex: `"Female"`)

---

## 🎨 FILTRES DISPONIBLES

### **Filtres Rapides (Checkboxes)**
- ✅ Verified (`verified`)
- ✅ Creator Certified (`creator_certified`)
- ✅ With Videos (`with_videos`)
- ✅ With Reviews (`with_reviews`)

### **Filtres Principaux (Selects)**
- 🎯 Gender (`gender`) - Depuis `UnicornEscortProfile.gender`
- 🎂 Age Range (`age_range`) - 18-25, 26-30, 31-35, 36-40, 41-50, 50+
- 🌍 Ethnicity (`ethnicity`) - Depuis `UnicornEscortProfile.ethnicity`
- 💇 Hair Color (`hair_color`) - Depuis `UnicornEscortProfile.hair_color`
- 👁️ Eye Color (`eye_color`) - Depuis `UnicornEscortProfile.eye_color`
- 🗣️ Languages (`languages`) - Depuis `UnicornAvailability.language_1/2/3`
- 💰 Services (`services`) - Depuis `UnicornServices` (tous les champs `service_*`)
- 💵 Price Range (`price_range`) - 0-200, 201-400, 401-600, 601+

---

## 📊 EXEMPLE D'UTILISATION

### **Dans une vue Django :**

```python
from main.forms.escort_filter_form import UnicornEscortFilterForm
from main.services.filter_service import filter_service

def my_view(request):
    # Créer le formulaire avec les choix depuis les modèles
    filter_form = UnicornEscortFilterForm(request.GET)
    
    # Appliquer les filtres
    queryset = filter_service.get_base_queryset()
    queryset = filter_service.apply_filters(queryset, request.GET)
    
    context = {
        'filter_form': filter_form,
        'escorts': queryset,
    }
    return render(request, 'my_template.html', context)
```

### **Dans le template :**

```django
{% extends "base.html" %}
{% load modular_json_translation %}

{% block content %}
    <!-- Filtres simples -->
    {% include 'includes/simple_filters_auto.html' %}
    
    <!-- Résultats -->
    <div class="escorts-grid">
        {% for escort in escorts %}
            <!-- Afficher l'escort -->
        {% endfor %}
    </div>
{% endblock %}
```

---

## 🌍 TRADUCTIONS JSON

Les traductions sont dans `translations/components/filters/` :

- `en.json` - English
- `fr.json` - Français
- `es.json` - Español
- `de.json` - Deutsch
- `it.json` - Italiano
- `pt.json` - Português
- `ru.json` - Русский
- `ar.json` - العربية
- `he.json` - עברית

**Exemple** (`en.json`) :
```json
{
  "female": "Female",
  "male": "Male",
  "transsexual": "Transsexual",
  "ethnicity": "Ethnicity",
  "caucasian": "Caucasian",
  "black": "Black",
  "asian": "Asian",
  "hair_color": "Hair Color",
  "blonde": "Blonde",
  "brunette": "Brunette",
  "services": "Services",
  "gfe": "Girlfriend Experience",
  "pse": "Pornstar Experience"
}
```

**Le template utilise automatiquement la bonne langue** via le tag `tm` !

---

## ✅ AVANTAGES

1. **Simple** : Juste `{% include %}` dans le template
2. **Automatique** : Génère depuis les modèles Unicorn
3. **Traduit** : Utilise les JSON automatiquement
4. **Cohérent** : Les filtres correspondent toujours aux modèles
5. **Maintenable** : Ajouter un champ au modèle = filtre disponible automatiquement

---

## 🚀 COMMENT AJOUTER UN NOUVEAU FILTRE

### **1. Ajouter le champ au modèle** (si nécessaire)

```python
# Dans UnicornEscortProfile
new_field = models.CharField(choices=[...])
```

### **2. Ajouter au formulaire**

```python
# Dans escort_filter_form.py
# Dans __init__()
if 'new_field' in choices:
    self.fields['new_field'].choices = choices['new_field']
```

### **3. Ajouter la traduction JSON**

```json
// Dans translations/components/filters/en.json
{
  "new_field": "New Field Label",
  "option1": "Option 1",
  "option2": "Option 2"
}
```

### **4. Ajouter dans le template**

```django
<!-- Dans simple_filters_auto.html -->
{% if filter_form.new_field %}
<div class="filter-group">
    <label class="filter-title">{% tm "new_field" "components/filters" "New Field" %}</label>
    <select name="new_field" class="filter-select">
        <option value="">{% tm "all" "components/filters" "All" %}</option>
        {% for choice in filter_form.new_field.field.choices %}
            {% if choice.0 %}
            <option value="{{ choice.0 }}" {% if request.GET.new_field == choice.0 %}selected{% endif %}>
                {% tm choice.0 "components/filters" choice.1 %}
            </option>
            {% endif %}
        {% endfor %}
    </select>
</div>
{% endif %}
```

**C'est tout !** Le filtre est maintenant disponible. 🎉

---

## 📝 RÉSUMÉ

Le système de filtres côté template est **simple, efficace et automatique** :

1. ✅ **Les modèles Unicorn** définissent les choix
2. ✅ **Le formulaire Django** lit les modèles
3. ✅ **Le template** génère les filtres + traductions JSON
4. ✅ **Tout fonctionne automatiquement** !

**Pour utiliser :** `{% include 'includes/simple_filters_auto.html' %}`

**C'est tout !** 🚀

