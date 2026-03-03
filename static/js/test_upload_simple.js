// Script de test simple pour l'upload d'images
console.log('🧪 Test simple d\'upload d\'images');

function testUploadSimple() {
    console.log('=== TEST UPLOAD SIMPLE ===');
    
    // 1. Vérifier les éléments DOM
    const photoInput = document.getElementById('photoInput');
    const photoUploadZone = document.getElementById('photoUploadZone');
    const photoPreviewGrid = document.getElementById('photoPreviewGrid');
    const photoCount = document.getElementById('photoCount');
    
    console.log('📋 Éléments DOM:');
    console.log('- photoInput:', photoInput ? '✅ Trouvé' : '❌ Non trouvé');
    console.log('- photoUploadZone:', photoUploadZone ? '✅ Trouvé' : '❌ Non trouvé');
    console.log('- photoPreviewGrid:', photoPreviewGrid ? '✅ Trouvé' : '❌ Non trouvé');
    console.log('- photoCount:', photoCount ? '✅ Trouvé' : '❌ Non trouvé');
    
    if (!photoInput) {
        console.error('❌ Input photo non trouvé');
        return;
    }
    
    // 2. Tester le clic sur l'input
    console.log('\n🎯 Test du clic sur l\'input...');
    try {
        photoInput.click();
        console.log('✅ Clic sur l\'input réussi');
    } catch (error) {
        console.error('❌ Erreur lors du clic:', error);
    }
    
    // 3. Tester le clic sur la zone d'upload
    if (photoUploadZone) {
        console.log('\n🎯 Test du clic sur la zone d\'upload...');
        try {
            photoUploadZone.click();
            console.log('✅ Clic sur la zone d\'upload réussi');
        } catch (error) {
            console.error('❌ Erreur lors du clic sur la zone:', error);
        }
    }
    
    // 4. Vérifier les event listeners
    console.log('\n🔍 Vérification des event listeners...');
    const events = getEventListeners ? getEventListeners(photoInput) : 'Non disponible';
    console.log('- Event listeners sur photoInput:', events);
    
    // 5. Tester la création d'un fichier de test
    console.log('\n📁 Test de création d\'un fichier de test...');
    try {
        // Créer un fichier de test
        const testFile = new File(['test'], 'test.jpg', { type: 'image/jpeg' });
        console.log('✅ Fichier de test créé:', testFile);
        
        // Simuler un changement d'input
        const event = new Event('change', { bubbles: true });
        photoInput.files = [testFile];
        photoInput.dispatchEvent(event);
        console.log('✅ Événement change déclenché');
        
    } catch (error) {
        console.error('❌ Erreur lors du test de fichier:', error);
    }
}

function testUploadZone() {
    console.log('\n=== TEST ZONE D\'UPLOAD ===');
    
    const photoUploadZone = document.getElementById('photoUploadZone');
    if (!photoUploadZone) {
        console.error('❌ Zone d\'upload non trouvée');
        return;
    }
    
    // Vérifier les styles
    const styles = window.getComputedStyle(photoUploadZone);
    console.log('📋 Styles de la zone d\'upload:');
    console.log('- display:', styles.display);
    console.log('- visibility:', styles.visibility);
    console.log('- pointer-events:', styles.pointerEvents);
    console.log('- cursor:', styles.cursor);
    
    // Vérifier les event listeners
    console.log('\n🔍 Event listeners sur la zone d\'upload:');
    const events = getEventListeners ? getEventListeners(photoUploadZone) : 'Non disponible';
    console.log('- Event listeners:', events);
}

function forceUpload() {
    console.log('\n=== FORCE UPLOAD ===');
    
    const photoInput = document.getElementById('photoInput');
    if (!photoInput) {
        console.error('❌ Input photo non trouvé');
        return;
    }
    
    // Créer un fichier de test
    const canvas = document.createElement('canvas');
    canvas.width = 100;
    canvas.height = 100;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#FE94D3';
    ctx.fillRect(0, 0, 100, 100);
    ctx.fillStyle = '#fff';
    ctx.font = '20px Arial';
    ctx.fillText('TEST', 20, 50);
    
    canvas.toBlob((blob) => {
        const testFile = new File([blob], 'test-image.jpg', { type: 'image/jpeg' });
        console.log('✅ Fichier de test créé:', testFile);
        
        // Simuler l'upload
        const dataTransfer = new DataTransfer();
        dataTransfer.items.add(testFile);
        photoInput.files = dataTransfer.files;
        
        // Déclencher l'événement
        const event = new Event('change', { bubbles: true });
        photoInput.dispatchEvent(event);
        
        console.log('✅ Upload forcé déclenché');
    }, 'image/jpeg');
}

function checkMediaUploadSystem() {
    console.log('\n=== VÉRIFICATION DU SYSTÈME MÉDIA ===');
    
    // Vérifier si la classe MediaUploadSystem existe
    if (typeof MediaUploadSystem !== 'undefined') {
        console.log('✅ Classe MediaUploadSystem trouvée');
        
        // Vérifier si une instance existe
        if (window.mediaUploadSystem) {
            console.log('✅ Instance MediaUploadSystem trouvée');
            console.log('- photoCount:', window.mediaUploadSystem.photoCount);
            console.log('- maxPhotos:', window.mediaUploadSystem.maxPhotos);
        } else {
            console.log('❌ Aucune instance MediaUploadSystem trouvée');
        }
    } else {
        console.log('❌ Classe MediaUploadSystem non trouvée');
    }
}

// Exposer les fonctions globalement
window.testUploadSimple = testUploadSimple;
window.testUploadZone = testUploadZone;
window.forceUpload = forceUpload;
window.checkMediaUploadSystem = checkMediaUploadSystem;

console.log('✅ Script de test upload chargé');
console.log('💡 Utilisez testUploadSimple() pour tester l\'upload');
console.log('💡 Utilisez testUploadZone() pour tester la zone d\'upload');
console.log('💡 Utilisez forceUpload() pour forcer un upload de test');
console.log('💡 Utilisez checkMediaUploadSystem() pour vérifier le système'); 