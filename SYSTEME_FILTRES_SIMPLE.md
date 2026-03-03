# 🎯 SYSTÈME DE FILTRES SIMPLE & EFFICACE

## 🎯 PRINCIPE

Le système de filtres utilise **directement les modèles Unicorn** pour générer les choix disponibles, et les **traductions JSON** pour les labels.

**Avantage** : 
- ✅ Cohérence garantie (les filtres correspondent toujours aux champs des modèles)
- ✅ Traductions automatiques via JSON
- ✅ Simple et maintenable

---

## 📋 COMMENT ÇA MARCHE

### 1. **Génération des choix depuis les modèles**

La méthode `get_filter_choices_from_models()` lit directement les champs des modèles Unicorn :

```python
# Exemple : Gender
gender_choices = [
    choice for choice in UnicornEscortProfile._meta.get_field('gender').choices
    if choice[0]  # Exclure le choix vide
]
# Résultat : [('female', 'Female'), ('male', 'Male'), ('transsexual', 'Transsexual')]
```

### 2. **Utilisation des traductions JSON**

Les labels sont traduits via le système JSON existant :
- Clé JSON : `"female"` → Valeur : `"Female"` (EN), `"Femme"` (FR), etc.
- Fichier : `translations/components/filters/en.json`, `fr.json`, etc.

### 3. **Mapping services vers champs**

Les services sont mappés depuis `UnicornServices` vers les clés JSON :

```python
service_json_map = {
    'service_oral_with_condom': ('oral_with_condom', 'blowjob_with_condom'),
    'service_girlfriend_experience': ('gfe', 'gfe'),
    # etc.
}
```

---

## 🎯 FILTRES DISPONIBLES

### 🎯 BASICS (UnicornEscortProfile)

| Filtre | Champ Modèle | Clé JSON | Exemple |
|--------|-------------|----------|---------|
| Gender | `gender` | `female`, `male`, `transsexual` | `?gender=female` |
| Age | `age` | `age_min`, `age_max` | `?age_min=25&age_max=35` |
| Ethnicity | `ethnicity` | `caucasian`, `asian`, `black`, etc. | `?ethnicity=caucasian` |
| Hair Color | `hair_color` | `blonde`, `brunette`, `black`, etc. | `?hair_color=blonde` |
| Hair Length | `hair_length` | `short`, `medium`, `long` | `?hair_length=long` |
| Eye Color | `eye_color` | `blue`, `brown`, `green`, etc. | `?eye_color=blue` |
| Height | `height` | `height_min`, `height_max` | `?height_min=160&height_max=180` |
| Bust Type | `bust_type` | `natural`, `silicone` | `?bust_type=natural` |
| Cup Size | `breast_size` | `A`, `B`, `C`, `D`, `E`, `F`, `G+` | `?cup_size=C` |

### 🌍 LOCATION (UnicornLocation)

| Filtre | Champ Modèle | Clé JSON | Exemple |
|--------|-------------|----------|---------|
| Country | `location__country_id` | `country` | `?country=1` |
| City | `location__city_id` | `city` | `?city=5` |
| District | `location__district_1_id` ou `district_2_id` | `district` | `?district=10` |

### 📍 AVAILABILITY (UnicornAvailability)

| Filtre | Champ Modèle | Clé JSON | Exemple |
|--------|-------------|----------|---------|
| Incall | `availability__incall` | `incall` | `?incall=1` |
| Outcall | `availability__outcall` | `outcall` | `?outcall=1` |
| Travel | `location__travel_available` | `travel` | `?travel=1` |

### 🗣️ LANGUAGES (UnicornAvailability)

| Filtre | Champ Modèle | Clé JSON | Exemple |
|--------|-------------|----------|---------|
| Languages | `availability__language_1/2/3` | `languages` | `?languages=english&languages=french` |

### 💰 SERVICES (UnicornServices)

Tous les champs `service_*` (booléens) sont disponibles :

| Filtre | Champ Modèle | Clé JSON | Exemple |
|--------|-------------|----------|---------|
| Oral with Condom | `services__service_oral_with_condom` | `oral_with_condom` | `?services=oral_with_condom` |
| Oral without Condom | `services__service_oral_without_condom` | `oral_without_condom` | `?services=oral_without_condom` |
| GFE | `services__service_girlfriend_experience` | `gfe` | `?services=gfe` |
| PSE | `services__service_pornstar_experience` | `pse` | `?services=pse` |
| Roleplay | `services__service_roleplay` | `roleplay` | `?services=roleplay` |
| Anal | `services__service_anal_with_condom` | `anal_with_condom` | `?services=anal_with_condom` |
| Striptease | `services__service_striptease` | `striptease` | `?services=striptease` |
| Erotic Massage | `services__service_erotic_massage` | `erotic_massage` | `?services=erotic_massage` |
| etc. | ... | ... | ... |

### 💰 PRICING (UnicornPricing)

| Filtre | Champ Modèle | Clé JSON | Exemple |
|--------|-------------|----------|---------|
| Price Min | `pricing__incall_1hour` ou `outcall_1hour` | `price_min` | `?price_min=200` |
| Price Max | `pricing__incall_1hour` ou `outcall_1hour` | `price_max` | `?price_max=500` |

### ✅ STATUTS (UnicornEscortProfile)

| Filtre | Champ Modèle | Clé JSON | Exemple |
|--------|-------------|----------|---------|
| Verified | `verified_id` | `verified` | `?verified=1` |
| Creator Certified | `creator_certified` | `creator_certified` | `?creator_certified=1` |
| With Reviews | `reviews` (count) | `with_reviews` | `?with_reviews=1` |
| With Videos | `media_files` (count) | `with_videos` | `?with_videos=1` |

---

## 🔧 UTILISATION

### Dans une vue Django :

```python
from main.services.filter_service import filter_service

# 1. Récupérer le queryset de base
queryset = filter_service.get_base_queryset()

# 2. Appliquer les filtres
queryset = filter_service.apply_filters(queryset, request.GET)

# 3. Paginer
escorts_page = filter_service.paginate(queryset, request.GET.get('page', 1), per_page=24)

# 4. Récupérer les stats
filter_stats = filter_service.get_filter_stats(queryset)
```

### Générer les choix de filtres :

```python
from main.services.filter_service import filter_service

# Récupérer tous les choix depuis les modèles
choices = filter_service.get_filter_choices_from_models()

# Utiliser dans un formulaire ou template
gender_choices = choices['gender']
# Résultat : [('female', 'Female'), ('male', 'Male'), ('transsexual', 'Transsexual')]
```

---

## 📊 EXEMPLE CONCRET

### URL avec filtres multiples :

```
/escorts/girls/israel/?gender=female&age_min=25&age_max=35&hair_color=blonde&services=gfe&verified=1
```

**Décomposition** :
- `gender=female` → Filtre sur `UnicornEscortProfile.gender = 'female'`
- `age_min=25&age_max=35` → Filtre sur `age >= 25 AND age <= 35`
- `hair_color=blonde` → Filtre sur `hair_color = 'blonde'`
- `services=gfe` → Filtre sur `services.service_girlfriend_experience = True`
- `verified=1` → Filtre sur `verified_id = True`

---

## 🎨 TRADUCTIONS JSON

Les labels sont traduits automatiquement via `translations/components/filters/` :

**Exemple** : `"female"` dans `en.json` :
```json
{
  "female": "Female",
  "male": "Male",
  "transsexual": "Transsexual"
}
```

**Dans le template** :
```html
{% tm "female" "components/filters" "Female" %}
```

---

## ✅ AVANTAGES

1. **Cohérence** : Les filtres correspondent toujours aux champs des modèles
2. **Maintenabilité** : Ajouter un champ au modèle = automatiquement disponible comme filtre
3. **Traductions** : Utilise les JSON existants
4. **Simplicité** : Pas de duplication de code
5. **Performance** : Queries optimisées avec `select_related` et `prefetch_related`

---

## 🚀 COMMENT AJOUTER UN NOUVEAU FILTRE

### 1. Ajouter le champ au modèle (si nécessaire)

```python
# Dans UnicornEscortProfile ou UnicornServices
new_field = models.CharField(...)
```

### 2. Ajouter le filtre dans `apply_filters()`

```python
# Dans filter_service.py
new_filter = filters.get('new_filter')
if new_filter:
    queryset = queryset.filter(new_field=new_filter)
```

### 3. Ajouter la traduction JSON

```json
// Dans translations/components/filters/en.json
{
  "new_filter": "New Filter Label"
}
```

**C'est tout !** Le filtre est maintenant disponible. 🎉

---

## 📝 RÉSUMÉ

Le système de filtres est **simple, efficace et maintenable** :

1. ✅ **Lit les modèles Unicorn** pour générer les choix
2. ✅ **Utilise les traductions JSON** pour les labels
3. ✅ **Applique les filtres** de manière optimisée
4. ✅ **Paginate** les résultats
5. ✅ **Statistiques** de filtrage

**Tout fonctionne automatiquement avec les modèles et les JSON !** 🚀

