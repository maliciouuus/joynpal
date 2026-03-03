// Test de l'upload serveur
console.log('🧪 Test upload serveur chargé');

function testServerUpload() {
    console.log('=== TEST UPLOAD SERVEUR ===');
    
    if (!window.unifiedMediaUpload) {
        console.error('❌ Système d\'upload unifié non initialisé');
        return;
    }
    
    console.log('✅ Système d\'upload unifié trouvé');
    
    // Vérifier le token CSRF
    const csrfToken = unifiedMediaUpload.getCSRFToken();
    if (!csrfToken) {
        console.error('❌ Token CSRF manquant');
        return;
    }
    
    console.log('✅ Token CSRF trouvé');
    
    // Test d'upload de photo
    testPhotoUpload();
}

function testPhotoUpload() {
    console.log('📸 Test upload photo vers le serveur...');
    
    // Créer une image de test
    const canvas = document.createElement('canvas');
    canvas.width = 200;
    canvas.height = 200;
    const ctx = canvas.getContext('2d');
    
    // Dessiner quelque chose
    ctx.fillStyle = '#FE94D3';
    ctx.fillRect(0, 0, 200, 200);
    ctx.fillStyle = '#fff';
    ctx.font = 'bold 20px Arial';
    ctx.textAlign = 'center';
    ctx.fillText('TEST SERVER', 100, 100);
    
    canvas.toBlob((blob) => {
        const testFile = new File([blob], 'test-server-upload.jpg', { type: 'image/jpeg' });
        
        console.log(`📤 Upload de ${testFile.name} (${testFile.size} bytes)`);
        
        // Utiliser le système d'upload
        unifiedMediaUpload.uploadPhotoToServer(testFile);
        
        // Vérifier après un délai
        setTimeout(() => {
            const status = unifiedMediaUpload.getStatus();
            console.log('📊 Statut après upload:', status);
            
            if (status.photos.uploaded > 0) {
                console.log('✅ Upload serveur réussi !');
                testVideoUpload();
            } else {
                console.log('❌ Upload serveur échoué');
            }
        }, 3000);
    }, 'image/jpeg');
}

function testVideoUpload() {
    console.log('🎥 Test upload vidéo vers le serveur...');
    
    // Créer une vidéo de test simple
    const canvas = document.createElement('canvas');
    canvas.width = 320;
    canvas.height = 240;
    const ctx = canvas.getContext('2d');
    
    // Animation simple
    let frame = 0;
    const stream = canvas.captureStream(5); // 5 FPS pour un test rapide
    
    const animation = setInterval(() => {
        ctx.fillStyle = '#8C1ED6';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        ctx.fillStyle = '#FE94D3';
        ctx.beginPath();
        ctx.arc(
            160 + Math.sin(frame * 0.2) * 50,
            120 + Math.cos(frame * 0.2) * 30,
            20,
            0,
            2 * Math.PI
        );
        ctx.fill();
        
        ctx.fillStyle = '#fff';
        ctx.font = 'bold 16px Arial';
        ctx.textAlign = 'center';
        ctx.fillText(`VIDEO TEST ${frame}`, 160, 200);
        
        frame++;
        
        if (frame > 15) { // 3 secondes à 5 FPS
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
                const testFile = new File([blob], 'test-server-video.webm', { type: 'video/webm' });
                
                console.log(`📤 Upload de ${testFile.name} (${testFile.size} bytes)`);
                
                // Utiliser le système d'upload
                unifiedMediaUpload.uploadVideoToServer(testFile);
                
                // Vérifier après un délai
                setTimeout(() => {
                    const status = unifiedMediaUpload.getStatus();
                    console.log('📊 Statut final:', status);
                    
                    if (status.video.hasVideo) {
                        console.log('✅ Upload vidéo serveur réussi !');
                        console.log('🎉 Tous les tests d\'upload serveur réussis !');
                    } else {
                        console.log('❌ Upload vidéo serveur échoué');
                    }
                }, 3000);
            };
            
            mediaRecorder.start();
            setTimeout(() => mediaRecorder.stop(), 3000);
        }
    }, 200);
}

function testServerDelete() {
    console.log('🗑️ Test suppression serveur...');
    
    const status = unifiedMediaUpload.getStatus();
    
    if (status.photos.uploaded > 0) {
        console.log('🗑️ Suppression de la première photo...');
        unifiedMediaUpload.removePhoto(0);
        
        setTimeout(() => {
            const newStatus = unifiedMediaUpload.getStatus();
            console.log('📊 Statut après suppression:', newStatus);
            
            if (newStatus.photos.uploaded === status.photos.uploaded - 1) {
                console.log('✅ Suppression serveur réussie !');
            } else {
                console.log('❌ Suppression serveur échouée');
            }
        }, 2000);
    } else {
        console.log('⚠️ Aucune photo à supprimer');
    }
}

function showServerStatus() {
    console.log('📊 Statut du serveur d\'upload...');
    
    const status = unifiedMediaUpload.getStatus();
    console.log('Statut complet:', status);
    
    // Vérifier les endpoints
    fetch('/ajax/upload-photo/', { method: 'GET' })
        .then(response => {
            console.log('📡 Endpoint photo upload:', response.status === 405 ? '✅ Disponible' : '❌ Problème');
        })
        .catch(error => {
            console.log('❌ Endpoint photo upload non accessible:', error);
        });
    
    fetch('/ajax/upload-video/', { method: 'GET' })
        .then(response => {
            console.log('📡 Endpoint vidéo upload:', response.status === 405 ? '✅ Disponible' : '❌ Problème');
        })
        .catch(error => {
            console.log('❌ Endpoint vidéo upload non accessible:', error);
        });
    
    return status;
}

// Exposer les fonctions globalement
window.testServerUpload = testServerUpload;
window.testServerDelete = testServerDelete;
window.showServerStatus = showServerStatus;

console.log('✅ Script de test upload serveur chargé');
console.log('💡 Utilisez testServerUpload() pour tester l\'upload serveur');
console.log('💡 Utilisez testServerDelete() pour tester la suppression serveur');
console.log('💡 Utilisez showServerStatus() pour voir le statut du serveur'); 