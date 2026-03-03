// Script de test pour la détection de completion - Section Contact
// À exécuter dans la console du navigateur

console.log('🔍 Test de détection de completion - Section Contact');

function testContactCompletion() {
    console.log('=== TEST DE LA SECTION CONTACT ===');
    
    const contactSection = document.getElementById('contact');
    if (!contactSection) {
        console.error('❌ Section contact non trouvée');
        return;
    }
    
    console.log('✅ Section contact trouvée');
    
    // 1. Vérifier le téléphone
    const phoneNumber = contactSection.querySelector('input[name="phone_number"]');
    const indicatif = contactSection.querySelector('select[name="indicatif"]');
    
    console.log('📞 Téléphone:');
    console.log('- Phone number:', phoneNumber?.value || 'Non trouvé');
    console.log('- Indicatif:', indicatif?.value || 'Non trouvé');
    
    // 2. Vérifier les messagers
    const messengerCheckboxes = contactSection.querySelectorAll('input[type="checkbox"]');
    const checkedMessengers = contactSection.querySelectorAll('input[type="checkbox"]:checked');
    
    console.log('\n💬 Messagers:');
    console.log('- Total checkboxes:', messengerCheckboxes.length);
    console.log('- Checkboxes cochées:', checkedMessengers.length);
    
    // 3. Analyser chaque messager
    console.log('\n📋 Détail des messagers:');
    messengerCheckboxes.forEach((cb, index) => {
        console.log(`${index + 1}. ${cb.name || cb.id} - ${cb.checked ? '✅' : '❌'}`);
    });
    
    // 4. Vérifier les IDs de messagers
    const messengerIdFields = contactSection.querySelectorAll('input[id$="_id"]');
    console.log('\n🆔 Champs ID de messagers:', messengerIdFields.length);
    
    messengerIdFields.forEach((field, index) => {
        console.log(`${index + 1}. ${field.id} - "${field.value}" - Visible: ${field.style.display !== 'none'}`);
    });
    
    // 5. Calculer la completion selon notre logique
    let hasPhone = phoneNumber && phoneNumber.value.trim() !== '';
    let hasIndicatif = indicatif && indicatif.value.trim() !== '';
    let hasMessenger = Array.from(messengerCheckboxes).some(cb => cb.checked);
    let hasMessengerId = false;
    
    // Vérifier si au moins un ID de messager est rempli
    messengerIdFields.forEach(field => {
        if (field.value.trim() !== '') {
            hasMessengerId = true;
        }
    });
    
    const hasPhoneComplete = hasPhone && hasIndicatif;
    const hasMessengerComplete = hasMessenger && hasMessengerId;
    const shouldBeComplete = (hasPhoneComplete || hasMessengerComplete);
    
    console.log('\n📊 ANALYSE DE COMPLETION:');
    console.log('- Has phone:', hasPhone);
    console.log('- Has indicatif:', hasIndicatif);
    console.log('- Has messenger:', hasMessenger);
    console.log('- Has messenger ID:', hasMessengerId);
    console.log('- Phone complete:', hasPhoneComplete);
    console.log('- Messenger complete:', hasMessengerComplete);
    console.log('- Should be complete:', shouldBeComplete);
    
    // 6. Vérifier le statut actuel
    const statusElement = document.getElementById('contact-status');
    const desktopNavItem = document.querySelector('[data-section="contact"]');
    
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
        hasPhone: hasPhone,
        hasIndicatif: hasIndicatif,
        hasMessenger: hasMessenger,
        hasMessengerId: hasMessengerId,
        hasPhoneComplete: hasPhoneComplete,
        hasMessengerComplete: hasMessengerComplete,
        shouldBeComplete: shouldBeComplete,
        isActuallyComplete: statusElement ? statusElement.textContent.includes('FINI') : false
    };
}

function forceUpdateContactCompletion() {
    console.log('🔄 Forçage de la mise à jour de completion Contact...');
    
    // Déclencher manuellement la mise à jour
    updateCompletionStatus();
    
    // Attendre un peu et vérifier
    setTimeout(() => {
        console.log('⏰ Vérification après mise à jour...');
        testContactCompletion();
    }, 100);
}

function simulateContactCompletion() {
    console.log('🎭 Simulation de completion de la section contact...');
    
    const contactSection = document.getElementById('contact');
    if (!contactSection) return;
    
    // Option 1: Remplir le téléphone
    const phoneNumber = contactSection.querySelector('input[name="phone_number"]');
    const indicatif = contactSection.querySelector('select[name="indicatif"]');
    
    if (phoneNumber && indicatif) {
        phoneNumber.value = '123456789';
        indicatif.value = '+33';
        console.log('✅ Téléphone rempli');
        
        // Déclencher les événements
        phoneNumber.dispatchEvent(new Event('input', { bubbles: true }));
        indicatif.dispatchEvent(new Event('change', { bubbles: true }));
    }
    
    // Option 2: Cocher un messager et remplir son ID
    const telegramCheckbox = contactSection.querySelector('input[name="telegram"]');
    const telegramId = contactSection.querySelector('input[id="telegram_id"]');
    
    if (telegramCheckbox && telegramId) {
        telegramCheckbox.checked = true;
        telegramId.value = '@testuser';
        
        // Afficher le champ ID
        const telegramField = document.getElementById('telegram_id_field');
        if (telegramField) {
            telegramField.style.display = 'block';
        }
        
        console.log('✅ Telegram configuré');
        
        // Déclencher les événements
        telegramCheckbox.dispatchEvent(new Event('change', { bubbles: true }));
        telegramId.dispatchEvent(new Event('input', { bubbles: true }));
    }
    
    console.log('🎯 Événements déclenchés, vérification...');
    setTimeout(testContactCompletion, 100);
}

function debugContactEvents() {
    console.log('🔍 Debug des événements de contact...');
    
    const contactSection = document.getElementById('contact');
    if (!contactSection) return;
    
    // Debug du téléphone
    const phoneNumber = contactSection.querySelector('input[name="phone_number"]');
    const indicatif = contactSection.querySelector('select[name="indicatif"]');
    
    if (phoneNumber) {
        phoneNumber.addEventListener('input', function(e) {
            console.log(`🎯 Phone number changed: "${this.value}"`);
            setTimeout(updateCompletionStatus, 50);
        });
    }
    
    if (indicatif) {
        indicatif.addEventListener('change', function(e) {
            console.log(`🎯 Indicatif changed: "${this.value}"`);
            setTimeout(updateCompletionStatus, 50);
        });
    }
    
    // Debug des messagers
    const messengerCheckboxes = contactSection.querySelectorAll('input[type="checkbox"]');
    messengerCheckboxes.forEach((cb, index) => {
        cb.addEventListener('change', function(e) {
            console.log(`🎯 Messenger ${index + 1} (${this.name}) changed:`, this.checked);
            setTimeout(updateCompletionStatus, 50);
        });
    });
    
    // Debug des IDs de messagers
    const messengerIdFields = contactSection.querySelectorAll('input[id$="_id"]');
    messengerIdFields.forEach((field, index) => {
        field.addEventListener('input', function(e) {
            console.log(`🎯 Messenger ID ${index + 1} (${this.id}) changed: "${this.value}"`);
            setTimeout(updateCompletionStatus, 50);
        });
    });
    
    console.log(`✅ ${messengerCheckboxes.length + messengerIdFields.length + 2} listeners de debug ajoutés`);
}

function showContactFieldNames() {
    const contactSection = document.getElementById('contact');
    if (!contactSection) return;
    
    console.log('📋 Noms de tous les champs Contact:');
    
    // Téléphone
    const phoneNumber = contactSection.querySelector('input[name="phone_number"]');
    const indicatif = contactSection.querySelector('select[name="indicatif"]');
    
    console.log('📞 Téléphone:');
    console.log(`- Phone number: name="${phoneNumber?.name}" value="${phoneNumber?.value}"`);
    console.log(`- Indicatif: name="${indicatif?.name}" value="${indicatif?.value}"`);
    
    // Messagers
    const messengerCheckboxes = contactSection.querySelectorAll('input[type="checkbox"]');
    console.log('\n💬 Messagers:');
    messengerCheckboxes.forEach((cb, index) => {
        console.log(`${index + 1}. name="${cb.name}" id="${cb.id}" checked=${cb.checked}`);
    });
    
    // IDs de messagers
    const messengerIdFields = contactSection.querySelectorAll('input[id$="_id"]');
    console.log('\n🆔 IDs de messagers:');
    messengerIdFields.forEach((field, index) => {
        console.log(`${index + 1}. id="${field.id}" name="${field.name}" value="${field.value}" visible=${field.style.display !== 'none'}`);
    });
}

// Exposer les fonctions globalement
window.testContactCompletion = testContactCompletion;
window.forceUpdateContactCompletion = forceUpdateContactCompletion;
window.simulateContactCompletion = simulateContactCompletion;
window.debugContactEvents = debugContactEvents;
window.showContactFieldNames = showContactFieldNames;

// Lancer le test automatiquement
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 DOM chargé, lancement du test contact...');
    setTimeout(testContactCompletion, 1000);
});

console.log('✅ Script de test contact chargé');
console.log('💡 Utilisez testContactCompletion() pour relancer le test');
console.log('💡 Utilisez simulateContactCompletion() pour simuler une completion');
console.log('💡 Utilisez debugContactEvents() pour debugger les événements'); 