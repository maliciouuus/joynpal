// Script de test pour la détection de completion de la section Services
// À exécuter dans la console du navigateur

console.log('🔍 Test de détection de completion - Section Services');

function testServicesCompletion() {
    console.log('=== TEST DE LA SECTION SERVICES ===');
    
    const servicesSection = document.getElementById('services');
    if (!servicesSection) {
        console.error('❌ Section services non trouvée');
        return;
    }
    
    console.log('✅ Section services trouvée');
    
    // 1. Compter tous les champs
    const allFields = servicesSection.querySelectorAll('input:not([type="hidden"]):not([type="file"]), select, textarea');
    console.log('📊 Total des champs:', allFields.length);
    
    // 2. Compter les checkboxes
    const checkboxes = servicesSection.querySelectorAll('input[type="checkbox"]');
    console.log('☑️ Total des checkboxes:', checkboxes.length);
    
    // 3. Compter les checkboxes cochées
    const checkedBoxes = servicesSection.querySelectorAll('input[type="checkbox"]:checked');
    console.log('✅ Checkboxes cochées:', checkedBoxes.length);
    
    // 4. Analyser chaque checkbox
    console.log('\n📋 Détail des checkboxes:');
    checkboxes.forEach((cb, index) => {
        console.log(`${index + 1}. ${cb.name || 'Sans nom'} - ${cb.checked ? '✅' : '❌'} - "${cb.value}"`);
    });
    
    // 5. Analyser les checkboxes cochées
    console.log('\n✅ Checkboxes cochées:');
    checkedBoxes.forEach((cb, index) => {
        console.log(`${index + 1}. ${cb.name || 'Sans nom'} - "${cb.value}"`);
    });
    
    // 6. Vérifier les services offerts
    const servicesOffered = servicesSection.querySelectorAll('input[name*="services_offered_for"]:checked');
    console.log('\n👥 Services offerts cochés:', servicesOffered.length);
    
    // 7. Vérifier les services fournis
    const providedServices = servicesSection.querySelectorAll('input[name*="provided_services"]:checked');
    console.log('💝 Services fournis cochés:', providedServices.length);
    
    // 8. Vérifier les langues
    const languagesSpoken = servicesSection.querySelectorAll('input[name*="languages_spoken"]:checked');
    console.log('🗣️ Langues cochées:', languagesSpoken.length);
    
    // 9. Vérifier le select fly_me_to_you
    const flyMeSelect = servicesSection.querySelector('select[name="fly_me_to_you"]');
    if (flyMeSelect) {
        console.log('✈️ Fly Me To You:', flyMeSelect.value);
    }
    
    // 10. Calculer le pourcentage selon notre logique
    const hasServices = checkedBoxes.length > 0;
    const hasLanguages = Array.from(checkedBoxes).some(cb => 
        cb.name && cb.name.includes('languages_spoken')
    );
    const hasOtherServices = Array.from(checkedBoxes).some(cb => 
        cb.name && (cb.name.includes('provided_services') || cb.name.includes('services_offered_for'))
    );
    
    const shouldBeComplete = (hasServices && (hasLanguages || hasOtherServices));
    
    console.log('\n📊 ANALYSE DE COMPLETION:');
    console.log('- Has services:', hasServices);
    console.log('- Has languages:', hasLanguages);
    console.log('- Has other services:', hasOtherServices);
    console.log('- Should be complete:', shouldBeComplete);
    
    // 11. Vérifier le statut actuel
    const statusElement = document.getElementById('services-status');
    const desktopNavItem = document.querySelector('[data-section="services"]');
    
    console.log('\n🎯 STATUT ACTUEL:');
    if (statusElement) {
        console.log('- Status mobile:', statusElement.textContent);
        console.log('- Status classes:', statusElement.className);
    }
    
    if (desktopNavItem) {
        console.log('- Desktop nav classes:', desktopNavItem.className);
        console.log('- Is completed:', desktopNavItem.classList.contains('completed'));
    }
    
    return {
        totalFields: allFields.length,
        totalCheckboxes: checkboxes.length,
        checkedCheckboxes: checkedBoxes.length,
        servicesOffered: servicesOffered.length,
        providedServices: providedServices.length,
        languagesSpoken: languagesSpoken.length,
        shouldBeComplete: shouldBeComplete,
        isActuallyComplete: statusElement ? statusElement.textContent.includes('FINI') : false
    };
}

function forceUpdateServicesCompletion() {
    console.log('🔄 Forçage de la mise à jour de completion...');
    
    // Déclencher manuellement la mise à jour
    updateCompletionStatus();
    
    // Attendre un peu et vérifier
    setTimeout(() => {
        console.log('⏰ Vérification après mise à jour...');
        testServicesCompletion();
    }, 100);
}

function simulateServicesCompletion() {
    console.log('🎭 Simulation de completion de la section services...');
    
    const servicesSection = document.getElementById('services');
    if (!servicesSection) return;
    
    // Cocher au moins une langue
    const languageCheckboxes = servicesSection.querySelectorAll('input[name*="languages_spoken"]');
    if (languageCheckboxes.length > 0) {
        languageCheckboxes[0].checked = true;
        console.log('✅ Première langue cochée');
    }
    
    // Cocher au moins un service
    const serviceCheckboxes = servicesSection.querySelectorAll('input[name*="provided_services"]');
    if (serviceCheckboxes.length > 0) {
        serviceCheckboxes[0].checked = true;
        console.log('✅ Premier service coché');
    }
    
    // Déclencher les événements
    languageCheckboxes[0]?.dispatchEvent(new Event('change', { bubbles: true }));
    serviceCheckboxes[0]?.dispatchEvent(new Event('change', { bubbles: true }));
    
    console.log('🎯 Événements déclenchés, vérification...');
    setTimeout(testServicesCompletion, 100);
}

function debugCheckboxEvents() {
    console.log('🔍 Debug des événements de checkbox...');
    
    const servicesSection = document.getElementById('services');
    if (!servicesSection) return;
    
    const checkboxes = servicesSection.querySelectorAll('input[type="checkbox"]');
    
    checkboxes.forEach((cb, index) => {
        // Ajouter des listeners de debug
        cb.addEventListener('change', function(e) {
            console.log(`🎯 Checkbox ${index + 1} (${this.name}) changed:`, this.checked);
            console.log('Event:', e);
            
            // Déclencher la mise à jour
            setTimeout(updateCompletionStatus, 50);
        });
        
        cb.addEventListener('click', function(e) {
            console.log(`🎯 Checkbox ${index + 1} (${this.name}) clicked:`, this.checked);
        });
    });
    
    console.log(`✅ ${checkboxes.length} listeners de debug ajoutés`);
}

// Fonctions utilitaires
function showAllCheckboxNames() {
    const servicesSection = document.getElementById('services');
    if (!servicesSection) return;
    
    const checkboxes = servicesSection.querySelectorAll('input[type="checkbox"]');
    console.log('📋 Noms de toutes les checkboxes:');
    
    checkboxes.forEach((cb, index) => {
        console.log(`${index + 1}. name="${cb.name}" value="${cb.value}" checked=${cb.checked}`);
    });
}

function checkSpecificCheckboxes() {
    const servicesSection = document.getElementById('services');
    if (!servicesSection) return;
    
    // Vérifier les checkboxes spécifiques
    const specificNames = [
        'services_offered_for',
        'provided_services', 
        'languages_spoken',
        'is_pornstar'
    ];
    
    specificNames.forEach(namePattern => {
        const checkboxes = servicesSection.querySelectorAll(`input[name*="${namePattern}"]`);
        console.log(`\n🔍 Checkboxes avec "${namePattern}":`, checkboxes.length);
        
        checkboxes.forEach((cb, index) => {
            console.log(`  ${index + 1}. ${cb.name} - ${cb.checked ? '✅' : '❌'} - "${cb.value}"`);
        });
    });
}

// Exposer les fonctions globalement
window.testServicesCompletion = testServicesCompletion;
window.forceUpdateServicesCompletion = forceUpdateServicesCompletion;
window.simulateServicesCompletion = simulateServicesCompletion;
window.debugCheckboxEvents = debugCheckboxEvents;
window.showAllCheckboxNames = showAllCheckboxNames;
window.checkSpecificCheckboxes = checkSpecificCheckboxes;

// Lancer le test automatiquement
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 DOM chargé, lancement du test services...');
    setTimeout(testServicesCompletion, 1000);
});

console.log('✅ Script de test services chargé');
console.log('💡 Utilisez testServicesCompletion() pour relancer le test');
console.log('💡 Utilisez simulateServicesCompletion() pour simuler une completion');
console.log('💡 Utilisez debugCheckboxEvents() pour debugger les événements'); 