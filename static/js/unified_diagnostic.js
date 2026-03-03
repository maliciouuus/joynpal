// Diagnostic du système d'upload unifié
console.log('🔍 Diagnostic système unifié chargé');

function diagnoseUnifiedSystem() {
    console.log('=== DIAGNOSTIC SYSTÈME UNIFIÉ ===');
    
    // 1. Vérifier le système
    if (!window.unifiedMediaUpload) {
        console.error('❌ Système unifié non initialisé');
        return { error: 'Système non initialisé' };
    }
    
    console.log('✅ Système unifié trouvé');
    
    // 2. Vérifier les éléments DOM
    const elements = {
        photoInput: document.getElementById('photoInput'),
        videoInput: document.getElementById('videoInput'),
        photoUploadZone: document.getElementById('photoUploadZone'),
        videoUploadZone: document.getElementById('videoUploadZone'),
        photoPreviewGrid: document.getElementById('photoPreviewGrid'),
        videoPreview: document.getElementById('videoPreview'),
        videoPlayer: document.getElementById('videoPlayer'),
        photoCount: document.getElementById('photoCount'),
        photoFormsetContainer: document.getElementById('photoFormsetContainer'),
        videoFormContainer: document.getElementById('videoFormContainer')
    };
    
    console.log('📋 Éléments DOM:');
    let domOk = true;
    Object.keys(elements).forEach(key => {
        if (!elements[key]) {
            console.log(`- ${key}: ❌ MANQUANT`);
            domOk = false;
        } else {
            console.log(`- ${key}: ✅`);
        }
    });
    
    // 3. Vérifier les inputs Django
    const djangoInputs = {
        photoInputs: elements.photoFormsetContainer ? 
            elements.photoFormsetContainer.querySelectorAll('input[type="file"]').length : 0,
        videoInput: elements.videoFormContainer ? 
            elements.videoFormContainer.querySelector('input[type="file"]') : null
    };
    
    console.log('🎯 Inputs Django:');
    console.log(`- Photos: ${djangoInputs.photoInputs} inputs`);
    console.log(`- Vidéo: ${djangoInputs.videoInput ? '✅' : '❌'}`);
    
    // 4. Obtenir le statut actuel
    const status = unifiedMediaUpload.getStatus();
    console.log('📊 Statut actuel:', status);
    
    // 5. Résumé
    const issues = [];
    if (!domOk) issues.push('Éléments DOM manquants');
    if (djangoInputs.photoInputs === 0) issues.push('Aucun input Django pour les photos');
    if (!djangoInputs.videoInput) issues.push('Input Django vidéo manquant');
    
    if (issues.length === 0) {
        console.log('✅ Système prêt à l\'utilisation !');
        console.log('💡 Utilisez testUnifiedUpload() pour tester');
    } else {
        console.log('❌ Problèmes détectés:');
        issues.forEach(issue => console.log(`- ${issue}`));
    }
    
    return {
        elements,
        djangoInputs,
        status,
        issues
    };
}

function quickTest() {
    console.log('⚡ Test rapide du système...');
    
    const diagnosis = diagnoseUnifiedSystem();
    
    if (diagnosis.error) {
        console.error('❌ Impossible de tester:', diagnosis.error);
        return;
    }
    
    if (diagnosis.issues.length > 0) {
        console.log('❌ Problèmes détectés, test annulé');
        return;
    }
    
    // Test simple avec une image
    const canvas = document.createElement('canvas');
    canvas.width = 100;
    canvas.height = 100;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#FE94D3';
    ctx.fillRect(0, 0, 100, 100);
    
    canvas.toBlob((blob) => {
        const testFile = new File([blob], 'test.jpg', { type: 'image/jpeg' });
        
        console.log('📸 Test upload d\'une image...');
        unifiedMediaUpload.handlePhotoSelection([testFile]);
        
        setTimeout(() => {
            const status = unifiedMediaUpload.getStatus();
            console.log('📊 Résultat du test:', status);
            
            if (status.photos.count > 0) {
                console.log('✅ Test réussi !');
                
                // Nettoyer
                setTimeout(() => {
                    unifiedMediaUpload.removePhoto(0);
                    console.log('🧹 Test nettoyé');
                }, 1000);
            } else {
                console.log('❌ Test échoué');
            }
        }, 1000);
    }, 'image/jpeg');
}

// Exposer les fonctions globalement
window.diagnoseUnifiedSystem = diagnoseUnifiedSystem;
window.quickTest = quickTest;

console.log('✅ Diagnostic système unifié chargé');
console.log('💡 Utilisez diagnoseUnifiedSystem() pour diagnostiquer');
console.log('💡 Utilisez quickTest() pour un test rapide'); 