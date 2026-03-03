/**
 * Script de debug pour le système de sections
 */

// Vérifier l'état du système
function debugSectionSystem() {
    console.log('🔍 Debug du système de sections');
    
    // Vérifier si le système est initialisé
    if (!window.sectionSaveSystem) {
        console.error('❌ SectionSaveSystem non initialisé');
        return;
    }
    
    console.log('✅ SectionSaveSystem initialisé');
    console.log('📊 Sections:', window.sectionSaveSystem.sections);
    console.log('📍 Section actuelle:', window.sectionSaveSystem.currentSection);
    console.log('📈 Statut des sections:', window.sectionSaveSystem.sectionStatus);
    
    // Vérifier les éléments DOM
    const indicators = document.querySelectorAll('.section-indicator');
    console.log('🎯 Indicateurs trouvés:', indicators.length);
    
    const progressBar = document.querySelector('.progress-bar');
    console.log('📊 Barre de progression trouvée:', !!progressBar);
    
    // Vérifier les boutons de navigation
    const nextButtons = document.querySelectorAll('.next-section');
    const prevButtons = document.querySelectorAll('.prev-section');
    console.log('➡️ Boutons "Suivant" trouvés:', nextButtons.length);
    console.log('⬅️ Boutons "Précédent" trouvés:', prevButtons.length);
}

// Forcer l'activation d'une section pour test
function forceCompleteSection(sectionName) {
    if (!window.sectionSaveSystem) {
        console.error('❌ SectionSaveSystem non disponible');
        return;
    }
    
    console.log(`🔧 Forcer la complétion de la section: ${sectionName}`);
    window.sectionSaveSystem.sectionStatus[sectionName] = true;
    window.sectionSaveSystem.updateSectionIndicators();
    window.sectionSaveSystem.updateNavigationButtons();
    window.sectionSaveSystem.updateProgressBar();
    
    console.log('✅ Section marquée comme complétée');
}

// Simuler des données de test
function simulateTestData() {
    console.log('🧪 Simulation de données de test');
    
    if (!window.sectionSaveSystem) {
        console.error('❌ SectionSaveSystem non disponible');
        return;
    }
    
    // Remplir les champs de base
    const testData = {
        'escort_name': 'Test Escort',
        'age': '25',
        'height': '170',
        'weight': '60',
        'phone': '+33123456789',
        'city': 'Paris',
        'country': 'France'
    };
    
    Object.keys(testData).forEach(field => {
        const element = document.querySelector(`[name="${field}"]`);
        if (element) {
            element.value = testData[field];
            console.log(`✅ Champ ${field} rempli avec: ${testData[field]}`);
        } else {
            console.log(`❌ Champ ${field} non trouvé`);
        }
    });
}

// Vérifier les endpoints AJAX
async function testAjaxEndpoints() {
    console.log('🌐 Test des endpoints AJAX');
    
    const endpoints = [
        '/ajax/get-draft-status/',
        '/ajax/load-draft-data/',
        '/api/unicorn/sections/basic-info/'  // ⚠️ Endpoint migré vers Unicorn
    ];
    
    for (const endpoint of endpoints) {
        try {
            const response = await fetch(endpoint, {
                method: 'GET',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                }
            });
            
            if (response.ok) {
                console.log(`✅ ${endpoint} - OK`);
            } else {
                console.log(`❌ ${endpoint} - Erreur ${response.status}`);
            }
        } catch (error) {
            console.log(`❌ ${endpoint} - Erreur: ${error.message}`);
        }
    }
}

// Réinitialiser le système
function resetSectionSystem() {
    console.log('🔄 Réinitialisation du système de sections');
    
    if (!window.sectionSaveSystem) {
        console.error('❌ SectionSaveSystem non disponible');
        return;
    }
    
    window.sectionSaveSystem.sectionStatus = {};
    window.sectionSaveSystem.currentSection = 1;
    window.sectionSaveSystem.updateSectionIndicators();
    window.sectionSaveSystem.updateNavigationButtons();
    window.sectionSaveSystem.updateProgressBar();
    
    console.log('✅ Système réinitialisé');
}

// Exposer les fonctions globalement
window.debugSectionSystem = debugSectionSystem;
window.forceCompleteSection = forceCompleteSection;
window.simulateTestData = simulateTestData;
window.testAjaxEndpoints = testAjaxEndpoints;
window.resetSectionSystem = resetSectionSystem;

console.log('🔧 Script de debug Section System chargé');
console.log('📝 Commandes disponibles:');
console.log('  - debugSectionSystem()');
console.log('  - forceCompleteSection("basic-info")');
console.log('  - simulateTestData()');
console.log('  - testAjaxEndpoints()');
console.log('  - resetSectionSystem()'); 