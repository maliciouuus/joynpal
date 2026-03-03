// Système d'upload de photos et vidéos
console.log('📸 Système d\'upload média chargé');

class MediaUploadSystem {
    constructor() {
        this.photoInput = null;
        this.videoInput = null;
        this.photoPreviewGrid = null;
        this.videoPreview = null;
        this.photoCount = 0;
        this.maxPhotos = 20;
        this.minPhotos = 3;
        this.init();
    }

    init() {
        console.log('🔧 Initialisation du système d\'upload média...');
        
        // Éléments DOM
        this.photoInput = document.getElementById('photoInput');
        this.videoInput = document.getElementById('videoInput');
        this.photoPreviewGrid = document.getElementById('photoPreviewGrid');
        this.videoPreview = document.getElementById('videoPreview');
        
        if (!this.photoInput || !this.videoInput) {
            console.error('❌ Éléments d\'upload non trouvés');
            return;
        }
        
        // Configuration des événements
        this.setupPhotoUpload();
        this.setupVideoUpload();
        this.setupDragAndDrop();
        
        console.log('✅ Système d\'upload initialisé');
    }

    setupPhotoUpload() {
        console.log('📷 Configuration upload photos...');
        
        this.photoInput.addEventListener('change', (e) => {
            this.handlePhotoUpload(e.target.files);
        });
        
        // Zone de drag & drop pour photos
        const photoUploadZone = document.getElementById('photoUploadZone');
        if (photoUploadZone) {
            photoUploadZone.addEventListener('click', () => {
                this.photoInput.click();
            });
        }
    }

    setupVideoUpload() {
        console.log('🎥 Configuration upload vidéo...');
        
        this.videoInput.addEventListener('change', (e) => {
            this.handleVideoUpload(e.target.files[0]);
        });
        
        // Zone de drag & drop pour vidéo
        const videoUploadZone = document.getElementById('videoUploadZone');
        if (videoUploadZone) {
            videoUploadZone.addEventListener('click', () => {
                this.videoInput.click();
            });
        }
    }

    setupDragAndDrop() {
        console.log('🖱️ Configuration drag & drop...');
        
        // Drag & drop pour photos
        const photoUploadZone = document.getElementById('photoUploadZone');
        if (photoUploadZone) {
            photoUploadZone.addEventListener('dragover', (e) => {
                e.preventDefault();
                photoUploadZone.style.borderColor = '#FE94D3';
                photoUploadZone.style.background = 'linear-gradient(135deg, rgba(254, 148, 211, 0.2) 0%, rgba(140, 30, 214, 0.2) 100%)';
            });
            
            photoUploadZone.addEventListener('dragleave', (e) => {
                e.preventDefault();
                photoUploadZone.style.borderColor = 'rgba(254, 148, 211, 0.5)';
                photoUploadZone.style.background = 'linear-gradient(135deg, rgba(254, 148, 211, 0.05) 0%, rgba(140, 30, 214, 0.05) 100%)';
            });
            
            photoUploadZone.addEventListener('drop', (e) => {
                e.preventDefault();
                photoUploadZone.style.borderColor = 'rgba(254, 148, 211, 0.5)';
                photoUploadZone.style.background = 'linear-gradient(135deg, rgba(254, 148, 211, 0.05) 0%, rgba(140, 30, 214, 0.05) 100%)';
                
                const files = Array.from(e.dataTransfer.files).filter(file => file.type.startsWith('image/'));
                this.handlePhotoUpload(files);
            });
        }
        
        // Drag & drop pour vidéo
        const videoUploadZone = document.getElementById('videoUploadZone');
        if (videoUploadZone) {
            videoUploadZone.addEventListener('dragover', (e) => {
                e.preventDefault();
                videoUploadZone.style.borderColor = '#FE94D3';
                videoUploadZone.style.background = 'linear-gradient(135deg, rgba(254, 148, 211, 0.2) 0%, rgba(140, 30, 214, 0.2) 100%)';
            });
            
            videoUploadZone.addEventListener('dragleave', (e) => {
                e.preventDefault();
                videoUploadZone.style.borderColor = 'rgba(254, 148, 211, 0.5)';
                videoUploadZone.style.background = 'linear-gradient(135deg, rgba(254, 148, 211, 0.05) 0%, rgba(140, 30, 214, 0.05) 100%)';
            });
            
            videoUploadZone.addEventListener('drop', (e) => {
                e.preventDefault();
                videoUploadZone.style.borderColor = 'rgba(254, 148, 211, 0.5)';
                videoUploadZone.style.background = 'linear-gradient(135deg, rgba(254, 148, 211, 0.05) 0%, rgba(140, 30, 214, 0.05) 100%)';
                
                const files = Array.from(e.dataTransfer.files).filter(file => file.type.startsWith('video/'));
                if (files.length > 0) {
                    this.handleVideoUpload(files[0]);
                }
            });
        }
    }

    handlePhotoUpload(files) {
        console.log(`📸 Upload de ${files.length} photo(s)...`);
        
        if (!files || files.length === 0) return;
        
        // Vérifier la limite de photos
        if (this.photoCount + files.length > this.maxPhotos) {
            this.showNotification(`Maximum ${this.maxPhotos} photos autorisées`, 'error');
            return;
        }
        
        Array.from(files).forEach((file, index) => {
            if (!file.type.startsWith('image/')) {
                this.showNotification(`${file.name} n'est pas une image valide`, 'error');
                return;
            }
            
            this.addPhotoPreview(file, this.photoCount + index);
        });
        
        this.photoCount += files.length;
        this.updatePhotoCounter();
        this.updateFormset();
        
        console.log(`✅ ${files.length} photo(s) ajoutée(s)`);
    }

    handleVideoUpload(file) {
        console.log('🎥 Upload vidéo...');
        
        if (!file) return;
        
        if (!file.type.startsWith('video/')) {
            this.showNotification(`${file.name} n'est pas une vidéo valide`, 'error');
            return;
        }
        
        // Vérifier la taille (max 100MB)
        if (file.size > 100 * 1024 * 1024) {
            this.showNotification('La vidéo ne doit pas dépasser 100MB', 'error');
            return;
        }
        
        this.addVideoPreview(file);
        this.updateVideoForm();
        
        console.log('✅ Vidéo ajoutée');
    }

    addPhotoPreview(file, index) {
        const reader = new FileReader();
        reader.onload = (e) => {
            const previewDiv = document.createElement('div');
            previewDiv.className = 'photo-preview-item';
            previewDiv.style.cssText = `
                position: relative;
                border-radius: 15px;
                overflow: hidden;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
                animation: fadeInPhoto 0.3s ease-out;
            `;
            
            previewDiv.innerHTML = `
                <img src="${e.target.result}" alt="Photo ${index + 1}" style="width: 100%; height: 150px; object-fit: cover;">
                <div style="
                    position: absolute;
                    top: 8px;
                    right: 8px;
                    background: rgba(244, 67, 54, 0.9);
                    color: white;
                    border-radius: 50%;
                    width: 24px;
                    height: 24px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    cursor: pointer;
                    font-size: 12px;
                    font-weight: bold;
                " onclick="mediaUploadSystem.removePhoto(${index})">×</div>
                <div style="
                    position: absolute;
                    bottom: 0;
                    left: 0;
                    right: 0;
                    background: linear-gradient(transparent, rgba(0, 0, 0, 0.7));
                    color: white;
                    padding: 8px;
                    font-size: 12px;
                    text-align: center;
                ">Photo ${index + 1}</div>
            `;
            
            this.photoPreviewGrid.appendChild(previewDiv);
        };
        
        reader.readAsDataURL(file);
    }

    addVideoPreview(file) {
        const reader = new FileReader();
        reader.onload = (e) => {
            const videoPlayer = document.getElementById('videoPlayer');
            if (videoPlayer) {
                videoPlayer.src = e.target.result;
                this.videoPreview.style.display = 'block';
                
                // Ajouter un bouton de suppression
                const removeBtn = document.createElement('button');
                removeBtn.innerHTML = '× Supprimer la vidéo';
                removeBtn.style.cssText = `
                    background: rgba(244, 67, 54, 0.9);
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 8px 16px;
                    margin-top: 10px;
                    cursor: pointer;
                    font-weight: 600;
                `;
                removeBtn.onclick = () => this.removeVideo();
                
                this.videoPreview.appendChild(removeBtn);
            }
        };
        
        reader.readAsDataURL(file);
    }

    removePhoto(index) {
        console.log(`🗑️ Suppression photo ${index}`);
        
        const previewItems = this.photoPreviewGrid.querySelectorAll('.photo-preview-item');
        if (previewItems[index]) {
            previewItems[index].remove();
            this.photoCount--;
            this.updatePhotoCounter();
            this.updateFormset();
        }
    }

    removeVideo() {
        console.log('🗑️ Suppression vidéo');
        
        const videoPlayer = document.getElementById('videoPlayer');
        if (videoPlayer) {
            videoPlayer.src = '';
        }
        
        this.videoPreview.style.display = 'none';
        this.videoInput.value = '';
        
        // Supprimer le bouton de suppression
        const removeBtn = this.videoPreview.querySelector('button');
        if (removeBtn) {
            removeBtn.remove();
        }
    }

    updatePhotoCounter() {
        const counter = document.getElementById('photoCount');
        if (counter) {
            counter.textContent = this.photoCount;
            
            // Changer la couleur selon le nombre de photos
            if (this.photoCount >= this.minPhotos) {
                counter.style.color = '#4CAF50';
            } else {
                counter.style.color = '#FF9800';
            }
        }
    }

    updateFormset() {
        // Mettre à jour le formset Django pour les photos
        const formsetContainer = document.getElementById('photoFormsetContainer');
        if (formsetContainer) {
            const totalFormsInput = formsetContainer.querySelector('input[name$="-TOTAL_FORMS"]');
            if (totalFormsInput) {
                totalFormsInput.value = this.photoCount;
            }
        }
    }

    updateVideoForm() {
        // Mettre à jour le formulaire Django pour la vidéo
        const videoFormContainer = document.getElementById('videoFormContainer');
        if (videoFormContainer) {
            const videoInput = videoFormContainer.querySelector('input[type="file"]');
            if (videoInput && this.videoInput.files[0]) {
                // Créer un nouveau FileList pour la vidéo
                const dt = new DataTransfer();
                dt.items.add(this.videoInput.files[0]);
                videoInput.files = dt.files;
            }
        }
    }

    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${type === 'error' ? '#f44336' : '#4CAF50'};
            color: white;
            padding: 15px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            z-index: 10000;
            font-family: 'Sofia Sans Condensed', Arial, sans-serif;
            font-weight: 600;
            animation: slideInNotification 0.3s ease-out;
        `;
        
        notification.textContent = message;
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 5000);
    }

    getUploadStatus() {
        return {
            photos: this.photoCount,
            hasVideo: this.videoInput.files.length > 0,
            isValid: this.photoCount >= this.minPhotos
        };
    }
}

// Styles CSS pour les animations
const mediaStyles = `
    @keyframes fadeInPhoto {
        from {
            opacity: 0;
            transform: scale(0.8);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }
    
    @keyframes slideInNotification {
        from {
            opacity: 0;
            transform: translateX(100%);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
`;

// Ajouter les styles au DOM
const styleSheet = document.createElement('style');
styleSheet.textContent = mediaStyles;
document.head.appendChild(styleSheet);

// Initialiser le système
let mediaUploadSystem;

document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 DOM chargé, initialisation du système d\'upload...');
    mediaUploadSystem = new MediaUploadSystem();
});

// Exposer globalement
window.mediaUploadSystem = mediaUploadSystem;

console.log('✅ Système d\'upload média prêt'); 