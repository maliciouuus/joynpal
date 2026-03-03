// Test de la persistance des services
console.log('🧪 Test persistance services chargé');

function testServicesPersistence() {
    console.log('=== TEST PERSISTANCE SERVICES ===');
    
    if (!window.servicesPersistence) {
        console.error('❌ Système de persistance non initialisé');
        return;
    }
    
    console.log('✅ Système de persistance trouvé');
    
    // 1. Vérifier l'état actuel
    const currentSummary = getServicesSummary();
    console.log('📊 État actuel:', currentSummary);
    
    // 2. Simuler la sélection de services
    simulateServiceSelection();
}

function simulateServiceSelection() {
    console.log('🎭 Simulation de sélection de services...');
    
    const servicesSection = document.getElementById('services');
    if (!servicesSection) {
        console.error('❌ Section services non trouvée');
        return;
    }
    
    const checkboxes = servicesSection.querySelectorAll('input[type="checkbox"]');
    console.log(`📋 ${checkboxes.length} checkboxes trouvés`);
    
    // Sélectionner quelques services de test
    const testServices = [
        'languages_spoken_0', // French
        'languages_spoken_1', // English
        'provided_services_0', // Massage
        'services_offered_for_0' // Men
    ];
    
    let selectedCount = 0;
    checkboxes.forEach(checkbox => {
        if (testServices.includes(checkbox.name)) {
            checkbox.checked = true;
            selectedCount++;
            
            // Déclencher l'événement change
            const event = new Event('change', { bubbles: true });
            checkbox.dispatchEvent(event);
            
            console.log(`✅ Service sélectionné: ${checkbox.name}`);
        }
    });
    
    console.log(`📊 ${selectedCount} services sélectionnés`);
    
    // Vérifier que la sauvegarde automatique fonctionne
    setTimeout(() => {
        const savedSummary = getServicesSummary();
        console.log('💾 Services sauvegardés:', savedSummary);
        
        if (savedSummary && savedSummary.totalChecked > 0) {
            console.log('✅ Sauvegarde automatique fonctionne !');
            testRestoration();
        } else {
            console.log('❌ Sauvegarde automatique échouée');
        }
    }, 1000);
}

function testRestoration() {
    console.log('🔄 Test de restauration...');
    
    // Décocher tous les services
    const servicesSection = document.getElementById('services');
    const checkboxes = servicesSection.querySelectorAll('input[type="checkbox"]');
    
    checkboxes.forEach(checkbox => {
        checkbox.checked = false;
        const event = new Event('change', { bubbles: true });
        checkbox.dispatchEvent(event);
    });
    
    console.log('🗑️ Tous les services décochés');
    
    // Restaurer les services
    setTimeout(() => {
        restoreServices();
        
        setTimeout(() => {
            const restoredSummary = getServicesSummary();
            console.log('📋 Services restaurés:', restoredSummary);
            
            if (restoredSummary && restoredSummary.totalChecked > 0) {
                console.log('✅ Restauration réussie !');
            } else {
                console.log('❌ Restauration échouée');
            }
        }, 500);
    }, 1000);
}

function testPersistenceAfterReload() {
    console.log('🔄 Test de persistance après rechargement...');
    
    // Sauvegarder l'état actuel
    saveServices();
    
    const currentSummary = getServicesSummary();
    console.log('💾 État sauvegardé:', currentSummary);
    
    // Simuler un rechargement en décochant tout
    const servicesSection = document.getElementById('services');
    const checkboxes = servicesSection.querySelectorAll('input[type="checkbox"]');
    
    checkboxes.forEach(checkbox => {
        checkbox.checked = false;
    });
    
    console.log('🗑️ Services décochés (simulation rechargement)');
    
    // Restaurer automatiquement
    setTimeout(() => {
        restoreServices();
        
        setTimeout(() => {
            const finalSummary = getServicesSummary();
            console.log('📋 État final après "rechargement":', finalSummary);
            
            if (finalSummary && finalSummary.totalChecked > 0) {
                console.log('✅ Persistance après rechargement réussie !');
                console.log('🎉 Les services sont maintenant persistants !');
            } else {
                console.log('❌ Persistance après rechargement échouée');
            }
        }, 500);
    }, 1000);
}

function clearTestData() {
    console.log('🧹 Nettoyage des données de test...');
    
    // Décocher tous les services
    const servicesSection = document.getElementById('services');
    const checkboxes = servicesSection.querySelectorAll('input[type="checkbox"]');
    
    checkboxes.forEach(checkbox => {
        checkbox.checked = false;
        const event = new Event('change', { bubbles: true });
        checkbox.dispatchEvent(event);
    });
    
    // Supprimer les données sauvegardées
    clearSavedServices();
    
    console.log('✅ Données de test nettoyées');
}

function showPersistenceStatus() {
    console.log('📊 Statut de la persistance des services...');
    
    const summary = getServicesSummary();
    console.log('Résumé:', summary);
    
    const servicesSection = document.getElementById('services');
    const checkboxes = servicesSection.querySelectorAll('input[type="checkbox"]');
    const checkedCount = servicesSection.querySelectorAll('input[type="checkbox"]:checked').length;
    
    console.log(`📋 ${checkboxes.length} checkboxes total`);
    console.log(`✅ ${checkedCount} services cochés actuellement`);
    
    return {
        summary,
        totalCheckboxes: checkboxes.length,
        checkedCount: checkedCount
    };
}

// Exposer les fonctions globalement
window.testServicesPersistence = testServicesPersistence;
window.testPersistenceAfterReload = testPersistenceAfterReload;
window.clearTestData = clearTestData;
window.showPersistenceStatus = showPersistenceStatus;

console.log('✅ Script de test persistance services chargé');
console.log('💡 Utilisez testServicesPersistence() pour tester la persistance');
console.log('💡 Utilisez testPersistenceAfterReload() pour tester après rechargement');
console.log('💡 Utilisez clearTestData() pour nettoyer les données de test');
console.log('💡 Utilisez showPersistenceStatus() pour voir le statut'); 