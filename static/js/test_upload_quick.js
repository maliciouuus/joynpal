// Test rapide pour l'upload
console.log('🚀 Test rapide upload');

function quickUploadTest() {
    console.log('=== TEST RAPIDE UPLOAD ===');
    
    // 1. Vérifier les éléments
    const elements = {
        photoInput: document.getElementById('photoInput'),
        photoUploadZone: document.getElementById('photoUploadZone'),
        photoPreviewGrid: document.getElementById('photoPreviewGrid'),
        photoCount: document.getElementById('photoCount'),
        formsetContainer: document.getElementById('photoFormsetContainer')
    };
    
    console.log('📋 Éléments trouvés:');
    Object.entries(elements).forEach(([name, element]) => {
        console.log(`- ${name}:`, element ? '✅' : '❌');
    });
    
    // 2. Tester le clic sur la zone d'upload
    if (elements.photoUploadZone) {
        console.log('\n🎯 Test clic zone d\'upload...');
        elements.photoUploadZone.click();
        console.log('✅ Clic effectué');
    }
    
    // 3. Créer un fichier de test et l'uploader
    if (elements.photoInput) {
        console.log('\n📁 Test création fichier...');
        
        // Créer un canvas avec une image de test
        const canvas = document.createElement('canvas');
        canvas.width = 200;
        canvas.height = 200;
        const ctx = canvas.getContext('2d');
        
        // Dessiner un fond coloré
        ctx.fillStyle = '#FE94D3';
        ctx.fillRect(0, 0, 200, 200);
        
        // Ajouter du texte
        ctx.fillStyle = '#fff';
        ctx.font = 'bold 24px Arial';
        ctx.textAlign = 'center';
        ctx.fillText('TEST IMAGE', 100, 100);
        ctx.fillText('UPLOAD', 100, 130);
        
        // Convertir en blob
        canvas.toBlob((blob) => {
            const testFile = new File([blob], 'test-upload.jpg', { type: 'image/jpeg' });
            console.log('✅ Fichier de test créé:', testFile.name, testFile.size, 'bytes');
            
            // Assigner au input
            const dataTransfer = new DataTransfer();
            dataTransfer.items.add(testFile);
            elements.photoInput.files = dataTransfer.files;
            
            // Déclencher l'événement change
            const event = new Event('change', { bubbles: true });
            elements.photoInput.dispatchEvent(event);
            
            console.log('✅ Événement change déclenché');
            
            // Vérifier après un délai
            setTimeout(() => {
                console.log('\n📊 Vérification après upload:');
                console.log('- Compteur:', elements.photoCount ? elements.photoCount.textContent : 'N/A');
                console.log('- Prévisualisations:', elements.photoPreviewGrid ? elements.photoPreviewGrid.children.length : 0);
                console.log('- Formset items:', elements.formsetContainer ? elements.formsetContainer.querySelectorAll('.photo-form-item').length : 0);
            }, 1000);
            
        }, 'image/jpeg', 0.8);
    }
}

// Exposer la fonction
window.quickUploadTest = quickUploadTest;

console.log('✅ Test rapide upload chargé');
console.log('💡 Utilisez quickUploadTest() pour tester l\'upload'); 