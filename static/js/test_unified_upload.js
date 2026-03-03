// Test du système d'upload unifié
console.log('🧪 Test système unifié chargé');

function testUnifiedUpload() {
    console.log('=== TEST SYSTÈME UNIFIÉ ===');
    
    if (!window.unifiedMediaUpload) {
        console.error('❌ Système unifié non initialisé');
        return;
    }
    
    console.log('✅ Système unifié trouvé');
    
    // Afficher le statut actuel
    const status = unifiedMediaUpload.getStatus();
    console.log('📊 Statut actuel:', status);
    
    // Test des photos
    testPhotoUpload();
}

function testPhotoUpload() {
    console.log('📸 Test upload photos...');
    
    // Créer 3 images de test
    const testImages = [];
    for (let i = 0; i < 3; i++) {
        const canvas = document.createElement('canvas');
        canvas.width = 200;
        canvas.height = 200;
        const ctx = canvas.getContext('2d');
        
        // Couleurs différentes
        const colors = ['#FE94D3', '#8C1ED6', '#FF6B6B'];
        ctx.fillStyle = colors[i];
        ctx.fillRect(0, 0, 200, 200);
        
        ctx.fillStyle = '#fff';
        ctx.font = 'bold 20px Arial';
        ctx.textAlign = 'center';
        ctx.fillText(`PHOTO ${i + 1}`, 100, 100);
        
        canvas.toBlob((blob) => {
            const testFile = new File([blob], `test-photo-${i + 1}.jpg`, { type: 'image/jpeg' });
            testImages.push(testFile);
            
            if (testImages.length === 3) {
                uploadTestPhotos(testImages);
            }
        }, 'image/jpeg', 0.8);
    }
}

function uploadTestPhotos(files) {
    console.log(`📤 Upload de ${files.length} photos de test...`);
    
    // Utiliser le système unifié
    unifiedMediaUpload.handlePhotoSelection(files);
    
    // Vérifier après un délai
    setTimeout(() => {
        const status = unifiedMediaUpload.getStatus();
        console.log('📊 Statut après upload photos:', status);
        
        if (status.photos.count === 3) {
            console.log('✅ Upload photos réussi !');
            testVideoUpload();
        } else {
            console.log('❌ Upload photos échoué');
        }
    }, 2000);
}

function testVideoUpload() {
    console.log('🎥 Test upload vidéo...');
    
    // Créer une vidéo de test simple
    const canvas = document.createElement('canvas');
    canvas.width = 320;
    canvas.height = 240;
    const ctx = canvas.getContext('2d');
    
    // Animation simple
    let frame = 0;
    const stream = canvas.captureStream(10);
    
    const animation = setInterval(() => {
        ctx.fillStyle = '#8C1ED6';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        ctx.fillStyle = '#FE94D3';
        ctx.beginPath();
        ctx.arc(
            160 + Math.sin(frame * 0.1) * 50,
            120 + Math.cos(frame * 0.1) * 30,
            20,
            0,
            2 * Math.PI
        );
        ctx.fill();
        
        ctx.fillStyle = '#fff';
        ctx.font = 'bold 20px Arial';
        ctx.textAlign = 'center';
        ctx.fillText(`VIDEO TEST ${frame}`, 160, 200);
        
        frame++;
        
        if (frame > 30) {
            clearInterval(animation);
            stream.getTracks().forEach(track => track.stop());
            
            // Convertir en fichier
            const mediaRecorder = new MediaRecorder(stream, {
                mimeType: 'video/webm;codecs=vp8'
            });
            
            const chunks = [];
            mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    chunks.push(event.data);
                }
            };
            
            mediaRecorder.onstop = () => {
                const blob = new Blob(chunks, { type: 'video/webm' });
                const testFile = new File([blob], 'test-video.webm', { type: 'video/webm' });
                
                console.log(`📹 Vidéo de test créée: ${testFile.name}`);
                
                // Upload de la vidéo
                unifiedMediaUpload.handleVideoSelection([testFile]);
                
                // Vérifier après un délai
                setTimeout(() => {
                    const finalStatus = unifiedMediaUpload.getStatus();
                    console.log('📊 Statut final:', finalStatus);
                    
                    if (finalStatus.photos.count >= 3 && finalStatus.video.hasVideo) {
                        console.log('✅ Test complet réussi !');
                        console.log('🎉 Section media devrait être marquée comme FINI');
                    } else {
                        console.log('❌ Test incomplet');
                    }
                }, 2000);
            };
            
            mediaRecorder.start();
            setTimeout(() => mediaRecorder.stop(), 3000);
        }
    }, 100);
}

function resetUnifiedUpload() {
    console.log('🔄 Reset du système unifié...');
    
    if (window.unifiedMediaUpload) {
        // Supprimer toutes les photos
        for (let i = unifiedMediaUpload.currentPhotos.length - 1; i >= 0; i--) {
            unifiedMediaUpload.removePhoto(i);
        }
        
        // Supprimer la vidéo
        unifiedMediaUpload.removeVideo();
        
        console.log('✅ Système unifié reset');
    }
}

function showUnifiedStatus() {
    if (window.unifiedMediaUpload) {
        const status = unifiedMediaUpload.getStatus();
        console.log('📊 Statut du système unifié:', status);
        return status;
    } else {
        console.log('❌ Système unifié non disponible');
        return null;
    }
}

// Exposer les fonctions globalement
window.testUnifiedUpload = testUnifiedUpload;
window.resetUnifiedUpload = resetUnifiedUpload;
window.showUnifiedStatus = showUnifiedStatus;

console.log('✅ Script de test unifié chargé');
console.log('💡 Utilisez testUnifiedUpload() pour tester le système complet');
console.log('💡 Utilisez resetUnifiedUpload() pour tout reset');
console.log('💡 Utilisez showUnifiedStatus() pour voir le statut'); 