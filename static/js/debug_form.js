// Script de diagnostic pour le formulaire add_escort_profile
// À ajouter dans le template pour déboguer le problème du bouton "Create Profile"

console.log('🔍 Démarrage du diagnostic du formulaire add_escort_profile...');

// Fonction de diagnostic complète
function diagnoseForm() {
    console.log('=== DIAGNOSTIC DU FORMULAIRE ===');
    
    // 1. Vérifier si le formulaire existe
    const form = document.getElementById('escortForm');
    if (!form) {
        console.error('❌ FORMULAIRE NON TROUVÉ: escortForm');
        return false;
    }
    console.log('✅ Formulaire trouvé:', form);
    
    // 2. Vérifier les boutons
    const submitBtn = document.getElementById('submitBtn');
    const nextBtn = document.getElementById('nextBtn');
    const prevBtn = document.getElementById('prevBtn');
    
    console.log('Boutons trouvés:');
    console.log('- Submit:', submitBtn);
    console.log('- Next:', nextBtn);
    console.log('- Prev:', prevBtn);
    
    // 3. Vérifier les sections
    const sections = ['basic', 'personal', 'media', 'services', 'verification', 'contact', 'location', 'pricing'];
    console.log('Sections à vérifier:', sections);
    
    sections.forEach(sectionName => {
        const section = document.getElementById(sectionName);
        if (section) {
            console.log(`✅ Section ${sectionName}:`, section);
        } else {
            console.error(`❌ Section ${sectionName} non trouvée`);
        }
    });
    
    // 4. Vérifier les champs requis
    const requiredFields = document.querySelectorAll('input[required], select[required], textarea[required]');
    console.log('Champs requis trouvés:', requiredFields.length);
    
    // 5. Vérifier les fichiers uploadés
    const fileInputs = document.querySelectorAll('input[type="file"]');
    console.log('Champs de fichiers trouvés:', fileInputs.length);
    
    return true;
}

// Fonction pour tester la soumission du formulaire
function testFormSubmission() {
    console.log('=== TEST DE SOUMISSION ===');
    
    const form = document.getElementById('escortForm');
    if (!form) {
        console.error('❌ Formulaire non trouvé');
        return;
    }
    
    // Simuler une soumission
    console.log('Tentative de soumission du formulaire...');
    
    // Créer un événement de soumission
    const submitEvent = new Event('submit', {
        bubbles: true,
        cancelable: true
    });
    
    // Ajouter un listener temporaire pour capturer l'événement
    form.addEventListener('submit', function(e) {
        console.log('🎯 Événement submit capturé!');
        console.log('Données du formulaire:', new FormData(form));
        
        // Empêcher la soumission réelle pour le test
        e.preventDefault();
        console.log('Soumission empêchée pour le test');
    }, { once: true });
    
    // Déclencher l'événement
    form.dispatchEvent(submitEvent);
}

// Fonction pour vérifier la validation
function testValidation() {
    console.log('=== TEST DE VALIDATION ===');
    
    const form = document.getElementById('escortForm');
    if (!form) return;
    
    // Vérifier si la fonction validateForm existe
    if (typeof validateForm === 'function') {
        console.log('✅ Fonction validateForm trouvée');
        const isValid = validateForm();
        console.log('Résultat de validation:', isValid);
    } else {
        console.error('❌ Fonction validateForm non trouvée');
    }
    
    // Vérifier les champs vides
    const emptyFields = [];
    const allInputs = form.querySelectorAll('input, select, textarea');
    
    allInputs.forEach(input => {
        if (input.hasAttribute('required') && !input.value.trim()) {
            emptyFields.push({
                name: input.name,
                type: input.type,
                id: input.id
            });
        }
    });
    
    console.log('Champs requis vides:', emptyFields);
}

// Fonction pour vérifier les photos
function checkPhotos() {
    console.log('=== VÉRIFICATION DES PHOTOS ===');
    
    const photoInputs = document.querySelectorAll('input[type="file"][accept*="image"]');
    console.log('Champs de photos trouvés:', photoInputs.length);
    
    let totalPhotos = 0;
    photoInputs.forEach(input => {
        if (input.files && input.files.length > 0) {
            totalPhotos += input.files.length;
            console.log(`Photos dans ${input.name}:`, input.files.length);
        }
    });
    
    console.log('Total des photos uploadées:', totalPhotos);
    
    if (totalPhotos < 3) {
        console.warn('⚠️ ATTENTION: Moins de 3 photos uploadées (minimum requis)');
    } else {
        console.log('✅ Nombre de photos suffisant');
    }
}

// Fonction pour vérifier la navigation
function checkNavigation() {
    console.log('=== VÉRIFICATION DE LA NAVIGATION ===');
    
    console.log('Section actuelle:', currentSection);
    console.log('Total des sections:', totalSections);
    
    const submitBtn = document.getElementById('submitBtn');
    if (submitBtn) {
        console.log('Visibilité du bouton submit:', submitBtn.style.display);
        console.log('Classes du bouton submit:', submitBtn.className);
    }
}

// Fonction pour forcer l'affichage du bouton submit
function forceShowSubmitButton() {
    console.log('=== FORCER L\'AFFICHAGE DU BOUTON SUBMIT ===');
    
    const submitBtn = document.getElementById('submitBtn');
    if (submitBtn) {
        submitBtn.style.display = 'inline-flex';
        submitBtn.style.visibility = 'visible';
        submitBtn.style.opacity = '1';
        console.log('✅ Bouton submit forcé à s\'afficher');
    } else {
        console.error('❌ Bouton submit non trouvé');
    }
}

// Fonction pour simuler une soumission manuelle
function manualSubmit() {
    console.log('=== SOUMISSION MANUELLE ===');
    
    const form = document.getElementById('escortForm');
    if (!form) {
        console.error('❌ Formulaire non trouvé');
        return;
    }
    
    // Vérifier les données avant soumission
    const formData = new FormData(form);
    console.log('Données du formulaire:');
    
    for (let [key, value] of formData.entries()) {
        console.log(`${key}:`, value);
    }
    
    // Soumettre le formulaire
    console.log('Soumission du formulaire...');
    form.submit();
}

// Fonction pour ajouter des listeners de debug
function addDebugListeners() {
    console.log('=== AJOUT DES LISTENERS DE DEBUG ===');
    
    const form = document.getElementById('escortForm');
    if (!form) return;
    
    // Listener sur le formulaire
    form.addEventListener('submit', function(e) {
        console.log('🎯 Événement submit détecté sur le formulaire');
        console.log('Données:', new FormData(form));
    });
    
    // Listener sur le bouton submit
    const submitBtn = document.getElementById('submitBtn');
    if (submitBtn) {
        submitBtn.addEventListener('click', function(e) {
            console.log('🎯 Clic sur le bouton submit détecté');
            console.log('Événement:', e);
        });
    }
    
    // Listener sur tous les boutons
    const allButtons = form.querySelectorAll('button');
    allButtons.forEach((btn, index) => {
        btn.addEventListener('click', function(e) {
            console.log(`🎯 Clic sur bouton ${index}:`, btn.textContent, btn.type);
        });
    });
}

// Fonction principale de diagnostic
function runFullDiagnostic() {
    console.log('🔍 DIAGNOSTIC COMPLET DU FORMULAIRE');
    console.log('=====================================');
    
    // Diagnostic de base
    diagnoseForm();
    
    // Vérifications spécifiques
    checkPhotos();
    checkNavigation();
    testValidation();
    
    // Ajouter les listeners de debug
    addDebugListeners();
    
    // Forcer l'affichage du bouton submit
    forceShowSubmitButton();
    
    console.log('✅ Diagnostic terminé');
    console.log('💡 Utilisez manualSubmit() pour forcer la soumission');
    console.log('💡 Utilisez testFormSubmission() pour tester la soumission');
}

// Exposer les fonctions globalement pour le debug
window.diagnoseForm = diagnoseForm;
window.testFormSubmission = testFormSubmission;
window.testValidation = testValidation;
window.checkPhotos = checkPhotos;
window.checkNavigation = checkNavigation;
window.forceShowSubmitButton = forceShowSubmitButton;
window.manualSubmit = manualSubmit;
window.runFullDiagnostic = runFullDiagnostic;

// Lancer le diagnostic automatiquement
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 DOM chargé, lancement du diagnostic...');
    setTimeout(runFullDiagnostic, 1000);
});

console.log('✅ Script de diagnostic chargé');
console.log('💡 Tapez runFullDiagnostic() dans la console pour relancer le diagnostic'); 