# 🦄 Unicorn Modular System v3.0

**Le meilleur système de formulaires pour escort profiles au monde** 🏆

---

## 📁 Structure

```
unicorn/
├── core/                   # Fondation
│   ├── app.js             # Point d'entrée Vue.js
│   ├── state.js           # État initial
│   └── config.js          # Configuration globale
│
├── services/               # Services métier
│   ├── api.js             # Client API centralisé
│   ├── validation-rules.js # Règles de validation
│   └── helpers.js         # Fonctions utilitaires
│
├── composables/            # Logique réactive Vue.js
│   ├── useValidation.js   # Validation temps réel
│   ├── useLocation.js     # Pays/Villes/Districts
│   ├── useMedia.js        # Upload médias
│   ├── useSections.js     # Navigation sections
│   └── useSave.js         # Sauvegarde/Chargement
│
├── utils/                  # Utilitaires
│   ├── drag-and-drop.js   # Drag & drop manager
│   └── progress-tracker.js # Calcul progression
│
└── compat.js              # Couche de compatibilité
```

---

## 🚀 Utilisation

### Dans les Templates

Les templates utilisent automatiquement toutes les méthodes des composables :

```html
<!-- Validation -->
<input 
    v-model="formData.escort_name"
    :class="{
        'is-valid': isFieldValid('escort_name'),
        'is-invalid': hasFieldError('escort_name')
    }"
>
<div v-if="hasFieldError('escort_name')" class="field-error">
    <span v-text="getFieldError('escort_name')"></span>
</div>

<!-- Sauvegarde -->
<button @click="saveCurrentSection" :disabled="isSaving">
    Save
</button>

<!-- Navigation -->
<button @click="switchSection('pricing')">
    Go to Pricing
</button>

<!-- Location -->
<select v-model="formData.location.country" @change="onCountryChange">
    <option v-for="country in availableCountries" :value="country.id">
        {{ country.name }}
    </option>
</select>

<!-- Media -->
<button @click="triggerFileUpload('gallery')">
    Upload Photos
</button>
```

### Méthodes Disponibles

#### useValidation
- `validateSection(sectionName)` - Valider une section complète
- `validateField(fieldName, value)` - Valider un champ
- `hasFieldError(fieldName)` - Vérifier si erreur
- `getFieldError(fieldName)` - Obtenir message d'erreur
- `isFieldValid(fieldName)` - Vérifier si valide

#### useLocation
- `loadCountries()` - Charger les pays
- `onCountryChange()` - Gérer changement pays
- `onCityChange()` - Gérer changement ville
- `toggleDistrict(district)` - Sélectionner/désélectionner district
- `getDistrictName(code)` - Obtenir nom district

#### useMedia
- `triggerFileUpload(type)` - Ouvrir sélecteur fichier
- `handleFileUpload(event, type)` - Gérer upload
- `deleteMedia(media)` - Supprimer média
- `handleDragStart/Over/Drop/End` - Drag & drop photos

#### useSections
- `switchSection(sectionId)` - Changer de section
- `nextSection()` - Section suivante
- `previousSection()` - Section précédente
- `getSectionProgress(sectionId)` - Progression section
- `isSectionComplete(sectionId)` - Section complète ?

#### useSave
- `saveCurrentSection()` - Sauvegarder section actuelle
- `loadProfile()` - Charger profil existant
- `clearMessages()` - Effacer messages

---

## 🔧 Ajouter une Nouvelle Feature

### 1. Créer un Composable

```javascript
// composables/useMyFeature.js
export function useMyFeature() {
    return {
        myMethod() {
            console.log('My feature works!');
        },
        
        async myAsyncMethod() {
            const result = await fetch('/api/my-endpoint/');
            return result.json();
        }
    };
}
```

### 2. L'Importer dans app.js

```javascript
// core/app.js
import { useMyFeature } from '../composables/useMyFeature.js';

methods: {
    ...useMyFeature(),
    // ...autres composables
}
```

### 3. L'Utiliser dans les Templates

```html
<button @click="myMethod()">Test Feature</button>
```

---

## 📊 API Client

### Méthodes Disponibles

```javascript
import { api } from './services/api.js';

// Charger profil
const profile = await api.loadProfile();

// Sauvegarder section
const result = await api.saveSection('basic', formData);

// Upload média avec progress
const uploaded = await api.uploadMedia(
    file,
    'photo',
    'gallery',
    (percentage) => console.log(`${percentage}% uploaded`)
);

// Supprimer média
await api.deleteMedia(mediaId);

// Réordonner photos
await api.reorderPhotos([id1, id2, id3]);

// Charger pays/villes/districts
const countries = await api.loadCountries();
const cities = await api.loadCities(countryId);
const districts = await api.loadDistricts(cityId);
```

### Gestion d'Erreurs

Le client API gère automatiquement :
- ✅ Retry avec exponential backoff (3 tentatives)
- ✅ Timeout après 10 secondes
- ✅ CSRF token automatique
- ✅ Messages d'erreur clairs

```javascript
try {
    await api.saveSection('basic', formData);
} catch (error) {
    console.error('Save failed:', error.message);
    // error.message contient un message clair
}
```

---

## ✅ Validation

### Règles Disponibles

```javascript
import { validateField, validateSection } from './services/validation-rules.js';

// Valider un champ
const result = validateField('escort_name', 'Maria');
// { valid: true, error: null }

const result2 = validateField('age', 15);
// { valid: false, error: 'Age must be between 18 and 99' }

// Valider une section
const errors = validateSection('basic', formData);
// ['Escort Name (min 2 characters)', 'Gender']

// Valider un fichier
const fileCheck = validateFile(file, 'photo');
// { valid: false, error: 'File too large. Maximum 10MB allowed' }

// Valider dimensions image
const dimCheck = await validateImageDimensions(file, 800, 600);
// { valid: true, width: 1920, height: 1080 }
```

---

## 🎨 Helpers Utilitaires

```javascript
import { 
    getNestedValue,
    formatDate,
    formatCurrency,
    slugify,
    debounce,
    getCSRFToken
} from './services/helpers.js';

// Accéder valeur nested
const phone = getNestedValue(formData, 'contact_info.phone');

// Formater date
const dateStr = formatDate(new Date()); // "Oct 19, 2025, 07:05 PM"

// Formater monnaie
const price = formatCurrency(500, 'Roses'); // "🌹500"

// Créer slug
const slug = slugify('Maria From Tel Aviv'); // "maria-from-tel-aviv"

// Debounce function
const debouncedSave = debounce(() => save(), 500);

// CSRF token
const token = getCSRFToken();
```

---

## 🧪 Testing

### Test Manuel Rapide

1. Aller sur `/private-area/unicorn/`
2. Ouvrir la console (F12)
3. Taper :

```javascript
// Vérifier que Vue est monté
document.querySelector('#unicorn-builder-container').__vueParentComponent

// Vérifier window.UnicornSections existe (compatibilité)
window.UnicornSections

// Tester une méthode
// (depuis la console Vue Devtools)
$vm.switchSection('pricing')
$vm.saveCurrentSection()
```

### Tests à Faire

- [ ] **Basic Info**: Validation nom, âge, gender
- [ ] **Contact**: Validation phone, website
- [ ] **Location**: Sélection pays → villes → districts
- [ ] **Services**: Sélection orientation
- [ ] **Pricing**: Au moins 1 prix incall/outcall
- [ ] **Languages**: Langue + niveau
- [ ] **Media**: Upload photos, drag & drop
- [ ] **Video**: Upload + preview
- [ ] **Verification**: Upload photo ID
- [ ] **Creator**: URLs platforms

---

## 🐛 Debugging

### Console Logs

Le système log automatiquement :
- ✅ Changements de section
- ✅ Chargements de données (pays, villes)
- ✅ Uploads de fichiers
- ✅ Sauvegardes
- ✅ Erreurs

```javascript
// Dans la console
🦄 Unicorn app mounted!
🌍 Loading countries...
✅ Loaded 195 countries
👀 City changed from null to Tel Aviv
✅ Loaded 50 districts
💾 Saving section: basic
✅ Section saved successfully!
```

### Erreurs Communes

#### "Cannot read property 'xxx' of undefined"
→ Vérifier que le composable est bien importé dans `app.js`

#### "saveCurrentSection is not defined"
→ Vérifier que `useSave()` est dans les methods de `app.js`

#### "CSRF token not found"
→ Vérifier que le template a `{% csrf_token %}`

#### "Module not found"
→ Vérifier que tous les imports utilisent les bons chemins relatifs

---

## 📈 Performance

### Optimisations Actuelles

- ✅ ES Modules natifs (pas de bundler)
- ✅ Code splitting par composable
- ✅ Lazy loading possible
- ✅ Debouncing sur validation
- ✅ Cache busting avec `?v=3.0`

### Optimisations Futures

- [ ] Minification avec terser
- [ ] Bundling avec Vite (optionnel)
- [ ] Service Worker pour offline
- [ ] IndexedDB pour cache avancé

---

## 🔄 Migration depuis v2.x

### Changements Breaking

1. **`window.UnicornSections` deprecated** (mais toujours disponible via compat.js)
2. **Fichiers sections individuels obsolètes** (basic-info-handler.js, etc.)
3. **Auto-save retiré** (maintenant manuel uniquement)

### Guide Migration

**Ancien code**:
```javascript
window.UnicornSections.saveSection('basic_info', formData);
```

**Nouveau code**:
```javascript
this.saveCurrentSection(); // dans le contexte Vue
// ou
import { api } from './services/api.js';
await api.saveSection('basic', formData);
```

---

## 📝 Changelog

### v3.0 (19 Oct 2025) - Modular Edition
- ✅ Architecture modulaire complète
- ✅ 13 fichiers vs 1 monolithique
- ✅ Composables Vue.js
- ✅ Services centralisés
- ✅ Validation robuste
- ✅ API client moderne
- ✅ Documentation complète

### v2.5 (18 Oct 2025)
- ❌ Fichier monolithique 1764 lignes
- ❌ Code spaghetti
- ❌ Difficile à maintenir

---

## 🤝 Contribution

Pour ajouter une feature :

1. Créer un composable dans `composables/`
2. L'importer dans `core/app.js`
3. Documenter dans ce README
4. Tester manuellement
5. Commit !

---

## 📞 Support

- **Bugs** : Ouvrir une issue
- **Questions** : Lire ce README
- **Features** : Proposer dans les issues

---

**Made with ❤️ by Sacha + Claude**  
**Version**: 3.0  
**Date**: 19 Octobre 2025  

🦄 **Le meilleur système de forms au monde !** 🦄
