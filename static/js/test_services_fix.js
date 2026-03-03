// Script de test pour vérifier la correction de la section services
console.log('🧪 Test de la correction de la section services');

function testServicesFix() {
    console.log('=== TEST DE LA CORRECTION SERVICES ===');
    
    const servicesSection = document.getElementById('services');
    if (!servicesSection) {
        console.error('❌ Section services non trouvée');
        return;
    }
    
    console.log('✅ Section services trouvée');
    
    // 1. Tester avec seulement des langues
    console.log('\n📝 Test 1: Seulement des langues');
    clearAllServices();
    const languageCheckboxes = servicesSection.querySelectorAll('input[name*="languages_spoken"]');
    if (languageCheckboxes.length > 0) {
        languageCheckboxes[0].checked = true;
        languageCheckboxes[0].dispatchEvent(new Event('change', { bubbles: true }));
        
        setTimeout(() => {
            const statusElement = document.getElementById('services-status');
            const desktopNavItem = document.querySelector('[data-section="services"]');
            
            console.log('- Status mobile:', statusElement ? statusElement.textContent : 'Non trouvé');
            console.log('- Desktop completed:', desktopNavItem ? desktopNavItem.classList.contains('completed') : 'Non trouvé');
            
            const isComplete = statusElement && statusElement.textContent.includes('FINI');
            console.log('- ✅ Test 1 réussi:', isComplete ? 'OUI' : 'NON');
        }, 100);
    }
    
    // 2. Tester avec seulement des services
    setTimeout(() => {
        console.log('\n📝 Test 2: Seulement des services');
        clearAllServices();
        const serviceCheckboxes = servicesSection.querySelectorAll('input[name*="provided_services"]');
        if (serviceCheckboxes.length > 0) {
            serviceCheckboxes[0].checked = true;
            serviceCheckboxes[0].dispatchEvent(new Event('change', { bubbles: true }));
            
            setTimeout(() => {
                const statusElement = document.getElementById('services-status');
                const desktopNavItem = document.querySelector('[data-section="services"]');
                
                console.log('- Status mobile:', statusElement ? statusElement.textContent : 'Non trouvé');
                console.log('- Desktop completed:', desktopNavItem ? desktopNavItem.classList.contains('completed') : 'Non trouvé');
                
                const isComplete = statusElement && statusElement.textContent.includes('FINI');
                console.log('- ✅ Test 2 réussi:', isComplete ? 'OUI' : 'NON');
            }, 100);
        }
    }, 200);
    
    // 3. Tester avec les deux
    setTimeout(() => {
        console.log('\n📝 Test 3: Langues + Services');
        clearAllServices();
        const languageCheckboxes = servicesSection.querySelectorAll('input[name*="languages_spoken"]');
        const serviceCheckboxes = servicesSection.querySelectorAll('input[name*="provided_services"]');
        
        if (languageCheckboxes.length > 0 && serviceCheckboxes.length > 0) {
            languageCheckboxes[0].checked = true;
            serviceCheckboxes[0].checked = true;
            languageCheckboxes[0].dispatchEvent(new Event('change', { bubbles: true }));
            serviceCheckboxes[0].dispatchEvent(new Event('change', { bubbles: true }));
            
            setTimeout(() => {
                const statusElement = document.getElementById('services-status');
                const desktopNavItem = document.querySelector('[data-section="services"]');
                
                console.log('- Status mobile:', statusElement ? statusElement.textContent : 'Non trouvé');
                console.log('- Desktop completed:', desktopNavItem ? desktopNavItem.classList.contains('completed') : 'Non trouvé');
                
                const isComplete = statusElement && statusElement.textContent.includes('FINI');
                console.log('- ✅ Test 3 réussi:', isComplete ? 'OUI' : 'NON');
            }, 100);
        }
    }, 400);
    
    // 4. Tester avec rien
    setTimeout(() => {
        console.log('\n📝 Test 4: Aucune sélection');
        clearAllServices();
        
        setTimeout(() => {
            const statusElement = document.getElementById('services-status');
            const desktopNavItem = document.querySelector('[data-section="services"]');
            
            console.log('- Status mobile:', statusElement ? statusElement.textContent : 'Non trouvé');
            console.log('- Desktop completed:', desktopNavItem ? desktopNavItem.classList.contains('completed') : 'Non trouvé');
            
            const isIncomplete = statusElement && !statusElement.textContent.includes('FINI');
            console.log('- ✅ Test 4 réussi:', isIncomplete ? 'OUI' : 'NON');
        }, 100);
    }, 600);
}

function clearAllServices() {
    const servicesSection = document.getElementById('services');
    if (!servicesSection) return;
    
    const allCheckboxes = servicesSection.querySelectorAll('input[type="checkbox"]');
    allCheckboxes.forEach(cb => {
        cb.checked = false;
    });
}

// Exposer la fonction globalement
window.testServicesFix = testServicesFix;
window.clearAllServices = clearAllServices;

console.log('✅ Script de test de correction chargé');
console.log('💡 Utilisez testServicesFix() pour lancer les tests'); 