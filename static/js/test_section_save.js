/**
 * Test script pour le système de sauvegarde des sections
 */

// Test de base du système
function testSectionSaveSystem() {
    console.log('🧪 Test du système de sauvegarde des sections');
    
    if (!window.sectionSaveSystem) {
        console.error('❌ SectionSaveSystem non initialisé');
        return false;
    }
    
    console.log('✅ SectionSaveSystem initialisé');
    console.log('📊 Sections:', window.sectionSaveSystem.sections);
    console.log('📍 Section actuelle:', window.sectionSaveSystem.currentSection);
    console.log('📈 Statut des sections:', window.sectionSaveSystem.sectionStatus);
    
    return true;
}

// Test de sauvegarde d'une section
async function testSaveSection(sectionName) {
    console.log(`🧪 Test de sauvegarde de la section: ${sectionName}`);
    
    if (!window.sectionSaveSystem) {
        console.error('❌ SectionSaveSystem non disponible');
        return false;
    }
    
    try {
        const result = await window.sectionSaveSystem.saveSection(sectionName);
        console.log(`✅ Sauvegarde ${sectionName}:`, result);
        return result;
    } catch (error) {
        console.error(`❌ Erreur lors de la sauvegarde ${sectionName}:`, error);
        return false;
    }
}

// Test de navigation
function testNavigation() {
    console.log('🧪 Test de navigation');
    
    if (!window.sectionSaveSystem) {
        console.error('❌ SectionSaveSystem non disponible');
        return false;
    }
    
    const currentSection = window.sectionSaveSystem.currentSection;
    console.log(`📍 Section actuelle: ${currentSection}`);
    
    // Test navigation vers la section suivante
    if (currentSection < window.sectionSaveSystem.sections.length) {
        console.log(`🔄 Tentative de navigation vers la section ${currentSection + 1}`);
        window.sectionSaveSystem.navigateToSection(currentSection + 1);
    }
    
    return true;
}

// Test de chargement des données
async function testLoadDraftData() {
    console.log('🧪 Test de chargement des données de draft');
    
    if (!window.sectionSaveSystem) {
        console.error('❌ SectionSaveSystem non disponible');
        return false;
    }
    
    try {
        await window.sectionSaveSystem.loadDraftData();
        console.log('✅ Données de draft chargées');
        console.log('📊 Données:', window.sectionSaveSystem.draftData);
        return true;
    } catch (error) {
        console.error('❌ Erreur lors du chargement des données:', error);
        return false;
    }
}

// Test de remplissage automatique des champs
function testPopulateFields() {
    console.log('🧪 Test de remplissage automatique des champs');
    
    if (!window.sectionSaveSystem) {
        console.error('❌ SectionSaveSystem non disponible');
        return false;
    }
    
    // Simuler des données de draft
    window.sectionSaveSystem.draftData = {
        basic_info: {
            escort_name: 'Test Escort',
            age: '25',
            height: '170',
            weight: '60'
        },
        contact: {
            phone: '+33123456789',
            city: 'Paris',
            country: 'France'
        },
        services: {
            services_offered_for: ['men'],
            provided_services: ['massage'],
            languages_spoken: ['french']
        },
        appearance: {
            description: 'Description de test'
        }
    };
    
    window.sectionSaveSystem.populateFormFields();
    console.log('✅ Champs remplis automatiquement');
    
    return true;
}

// Test complet du système
async function runFullTest() {
    console.log('🚀 Démarrage du test complet du système de sauvegarde');
    
    // Test 1: Vérification de l'initialisation
    if (!testSectionSaveSystem()) {
        return false;
    }
    
    // Test 2: Chargement des données
    await testLoadDraftData();
    
    // Test 3: Remplissage des champs
    testPopulateFields();
    
    // Test 4: Sauvegarde de chaque section
    for (const section of window.sectionSaveSystem.sections) {
        await testSaveSection(section);
    }
    
    // Test 5: Navigation
    testNavigation();
    
    console.log('✅ Test complet terminé');
    return true;
}

// Test de simulation d'utilisation
function simulateUserFlow() {
    console.log('👤 Simulation du flux utilisateur');
    
    // Simuler la saisie dans Basic Info
    const basicFields = ['escort_name', 'age', 'height', 'weight'];
    basicFields.forEach(field => {
        const element = document.querySelector(`[name="${field}"]`);
        if (element) {
            element.value = 'Test Value';
            element.dispatchEvent(new Event('change'));
        }
    });
    
    console.log('✅ Flux utilisateur simulé');
}

// Fonctions utilitaires
function showSectionStatus() {
    if (window.sectionSaveSystem) {
        console.log('📊 Statut des sections:');
        Object.keys(window.sectionSaveSystem.sectionStatus).forEach(section => {
            const status = window.sectionSaveSystem.sectionStatus[section] ? '✅' : '❌';
            console.log(`${status} ${section}: ${window.sectionSaveSystem.sectionStatus[section]}`);
        });
    }
}

function resetSectionStatus() {
    if (window.sectionSaveSystem) {
        window.sectionSaveSystem.sectionStatus = {};
        window.sectionSaveSystem.updateSectionIndicators();
        console.log('🔄 Statut des sections réinitialisé');
    }
}

// Exposer les fonctions globalement
window.testSectionSaveSystem = testSectionSaveSystem;
window.testSaveSection = testSaveSection;
window.testNavigation = testNavigation;
window.testLoadDraftData = testLoadDraftData;
window.testPopulateFields = testPopulateFields;
window.runFullTest = runFullTest;
window.simulateUserFlow = simulateUserFlow;
window.showSectionStatus = showSectionStatus;
window.resetSectionStatus = resetSectionStatus;

console.log('🧪 Script de test Section Save chargé');
console.log('📝 Commandes disponibles:');
console.log('  - testSectionSaveSystem()');
console.log('  - testSaveSection("basic-info")');
console.log('  - testNavigation()');
console.log('  - testLoadDraftData()');
console.log('  - testPopulateFields()');
console.log('  - runFullTest()');
console.log('  - simulateUserFlow()');
console.log('  - showSectionStatus()');
console.log('  - resetSectionStatus()'); 