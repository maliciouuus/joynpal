// Test pour vérifier que la vidéo est optionnelle
console.log('🎥 Test de validation vidéo optionnelle');

function testVideoOptional() {
    console.log('=== TEST VIDÉO OPTIONNELLE ===');
    
    const form = document.getElementById('escortForm');
    if (!form) {
        console.error('❌ Formulaire non trouvé');
        return;
    }
    
    // 1. Vérifier les champs vidéo
    const videoFields = form.querySelectorAll('input[name*="video"]');
    console.log(`Champs vidéo trouvés: ${videoFields.length}`);
    
    videoFields.forEach(field => {
        console.log(`- ${field.name}: ${field.value || 'Vide'} (required: ${field.hasAttribute('required')})`);
    });
    
    // 2. Simuler une validation sans vidéo
    console.log('\n🔍 Test de validation sans vidéo...');
    
    // Créer des données de test minimales
    const testData = {
        'escort_name': 'Test Escort',
        'age': '25',
        'gender': 'female',
        'phone_number': '123456789',
        'indicatif': '+33'
    };
    
    // Simuler la validation
    let isValid = true;
    const errors = [];
    
    // Validation des champs requis (excluant la vidéo)
    const requiredFields = form.querySelectorAll('input[required], select[required], textarea[required]');
    requiredFields.forEach(field => {
        // Exclure la vidéo de la validation obligatoire
        if (field.name && field.name.includes('video')) {
            console.log(`⏭️ Vidéo ignorée: ${field.name}`);
            return;
        }
        
        if (!field.value.trim()) {
            errors.push(`${field.name || field.id} est requis`);
            isValid = false;
        }
    });
    
    // Validation des photos (minimum 3)
    const photoInputs = form.querySelectorAll('input[type="file"][accept*="image"]');
    let totalPhotos = 0;
    photoInputs.forEach(input => {
        if (input.files && input.files.length > 0) {
            totalPhotos += input.files.length;
        }
    });
    
    if (totalPhotos < 3) {
        errors.push(`Au moins 3 photos sont requises (actuellement: ${totalPhotos})`);
        isValid = false;
    }
    
    // Validation des services
    const servicesSection = document.getElementById('services');
    if (servicesSection) {
        const checkedServices = servicesSection.querySelectorAll('input[type="checkbox"]:checked');
        if (checkedServices.length === 0) {
            errors.push('Veuillez sélectionner au moins un service ou une langue');
            isValid = false;
        }
    }
    
    // Validation du contact
    const contactSection = document.getElementById('contact');
    if (contactSection) {
        const phoneNumber = contactSection.querySelector('input[name="phone_number"]');
        const indicatif = contactSection.querySelector('select[name="indicatif"]');
        const messengerCheckboxes = contactSection.querySelectorAll('input[type="checkbox"]:checked');
        
        let hasPhone = phoneNumber && phoneNumber.value.trim() !== '';
        let hasIndicatif = indicatif && indicatif.value.trim() !== '';
        let hasMessenger = messengerCheckboxes.length > 0;
        
        const hasPhoneComplete = hasPhone && hasIndicatif;
        
        if (!hasPhoneComplete && !hasMessenger) {
            errors.push('Veuillez remplir soit le téléphone, soit un messager avec son ID');
            isValid = false;
        }
    }
    
    console.log('\n📊 RÉSULTAT DE VALIDATION:');
    console.log(`Valid: ${isValid ? '✅' : '❌'}`);
    console.log(`Erreurs: ${errors.length}`);
    
    if (errors.length > 0) {
        console.log('Erreurs détectées:');
        errors.forEach((error, index) => {
            console.log(`${index + 1}. ${error}`);
        });
    } else {
        console.log('✅ Aucune erreur - formulaire valide sans vidéo');
    }
    
    return { isValid, errors };
}

function simulateFormWithoutVideo() {
    console.log('🎭 Simulation de formulaire sans vidéo...');
    
    const form = document.getElementById('escortForm');
    if (!form) return;
    
    // Remplir les champs essentiels
    const essentialFields = {
        'escort_name': 'Test Escort',
        'age': '25',
        'gender': 'female',
        'phone_number': '123456789'
    };
    
    Object.entries(essentialFields).forEach(([name, value]) => {
        const field = form.querySelector(`[name="${name}"]`);
        if (field) {
            field.value = value;
            console.log(`✅ ${name} rempli: ${value}`);
        }
    });
    
    // Cocher au moins un service
    const servicesSection = document.getElementById('services');
    if (servicesSection) {
        const firstService = servicesSection.querySelector('input[type="checkbox"]');
        if (firstService) {
            firstService.checked = true;
            console.log('✅ Service coché');
        }
    }
    
    // Sélectionner un indicatif
    const indicatif = form.querySelector('select[name="indicatif"]');
    if (indicatif) {
        indicatif.value = '+33';
        console.log('✅ Indicatif sélectionné: +33');
    }
    
    console.log('🎯 Formulaire simulé, test de validation...');
    testVideoOptional();
}

// Exposer les fonctions
window.testVideoOptional = testVideoOptional;
window.simulateFormWithoutVideo = simulateFormWithoutVideo;

console.log('✅ Test vidéo optionnelle chargé');
console.log('💡 Utilisez testVideoOptional() pour tester');
console.log('💡 Utilisez simulateFormWithoutVideo() pour simuler un formulaire complet sans vidéo'); 