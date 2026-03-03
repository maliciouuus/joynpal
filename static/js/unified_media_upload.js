// Système d'upload unifié pour images et vidéos avec upload en temps réel
console.log('🎯 Système d\'upload unifié avec upload serveur chargé');

class UnifiedMediaUpload {
    constructor() {
        this.photoInput = document.getElementById('photoInput');
        this.videoInput = document.getElementById('videoInput');
        this.photoUploadZone = document.getElementById('photoUploadZone');
        this.videoUploadZone = document.getElementById('videoUploadZone');
        this.photoPreviewGrid = document.getElementById('photoPreviewGrid');
        this.videoPreview = document.getElementById('videoPreview');
        this.videoPlayer = document.getElementById('videoPlayer');
        this.photoCount = document.getElementById('photoCount');
        
        // Formset Django
        this.photoFormsetContainer = document.getElementById('photoFormsetContainer');
        this.videoFormContainer = document.getElementById('videoFormContainer');
        this.djangoPhotoInputs = [];
        this.djangoVideoInput = null;
        
        // Configuration
        this.maxPhotos = 20;
        this.minPhotos = 3;
        this.maxVideoSize = 100 * 1024 * 1024; // 100MB
        this.allowedImageTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'];
        this.allowedVideoTypes = ['video/mp4', 'video/avi', 'video/mov', 'video/wmv', 'video/flv', 'video/webm'];
        
        this.photoCounter = 0;
        this.currentPhotos = [];
        this.uploadedPhotos = []; // Stocker les IDs des photos uploadées
        this.uploadedVideo = null; // Stocker l'ID de la vidéo uploadée
        
        this.init();
    }
    
    init() {
        console.log('🎯 Initialisation du système d\'upload unifié avec upload serveur...');
        
        // Vérifier les éléments essentiels
        if (!this.photoInput || !this.videoInput) {
            console.error('❌ Inputs de fichiers manquants');
            return;
        }
        
        // Initialiser les inputs Django
        this.initDjangoInputs();
        
        // Configurer les événements
        this.setupPhotoEvents();
        this.setupVideoEvents();
        this.setupDragAndDrop();
        
        console.log('✅ Système d\'upload unifié avec upload serveur initialisé');
    }
    
    initDjangoInputs() {
        // Initialiser les inputs Django pour les photos
        if (this.photoFormsetContainer) {
            this.djangoPhotoInputs = this.photoFormsetContainer.querySelectorAll('input[type="file"]');
            console.log(`📸 ${this.djangoPhotoInputs.length} inputs Django photos trouvés`);
        }
        
        // Initialiser l'input Django pour la vidéo
        if (this.videoFormContainer) {
            this.djangoVideoInput = this.videoFormContainer.querySelector('input[type="file"]');
            console.log(`🎥 Input Django vidéo: ${this.djangoVideoInput ? '✅' : '❌'}`);
        }
    }
    
    setupPhotoEvents() {
        // Gestionnaire pour l'input photo
        this.photoInput.addEventListener('change', (e) => {
            this.handlePhotoSelection(e.target.files);
        });
        
        // Gestionnaire pour le clic sur la zone photo
        this.photoUploadZone.addEventListener('click', () => {
            this.photoInput.click();
        });
    }
    
    setupVideoEvents() {
        // Gestionnaire pour l'input vidéo
        this.videoInput.addEventListener('change', (e) => {
            this.handleVideoSelection(e.target.files);
        });
        
        // Gestionnaire pour le clic sur la zone vidéo
        this.videoUploadZone.addEventListener('click', () => {
            this.videoInput.click();
        });
    }
    
    setupDragAndDrop() {
        // Drag & Drop pour les photos
        this.setupPhotoDragAndDrop();
        
        // Drag & Drop pour les vidéos
        this.setupVideoDragAndDrop();
    }
    
    setupPhotoDragAndDrop() {
        this.photoUploadZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            this.photoUploadZone.style.borderColor = '#FE94D3';
            this.photoUploadZone.style.background = 'linear-gradient(135deg, rgba(254, 148, 211, 0.2) 0%, rgba(140, 30, 214, 0.2) 100%)';
        });
        
        this.photoUploadZone.addEventListener('dragleave', (e) => {
            e.preventDefault();
            this.photoUploadZone.style.borderColor = 'rgba(254, 148, 211, 0.5)';
            this.photoUploadZone.style.background = 'linear-gradient(135deg, rgba(254, 148, 211, 0.05) 0%, rgba(140, 30, 214, 0.05) 100%)';
        });
        
        this.photoUploadZone.addEventListener('drop', (e) => {
            e.preventDefault();
            this.photoUploadZone.style.borderColor = 'rgba(254, 148, 211, 0.5)';
            this.photoUploadZone.style.background = 'linear-gradient(135deg, rgba(254, 148, 211, 0.05) 0%, rgba(140, 30, 214, 0.05) 100%)';
            
            const files = Array.from(e.dataTransfer.files);
            this.handlePhotoSelection(files);
        });
    }
    
    setupVideoDragAndDrop() {
        this.videoUploadZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            this.videoUploadZone.style.borderColor = '#FE94D3';
            this.videoUploadZone.style.background = 'linear-gradient(135deg, rgba(254, 148, 211, 0.2) 0%, rgba(140, 30, 214, 0.2) 100%)';
        });
        
        this.videoUploadZone.addEventListener('dragleave', (e) => {
            e.preventDefault();
            this.videoUploadZone.style.borderColor = 'rgba(254, 148, 211, 0.5)';
            this.videoUploadZone.style.background = 'linear-gradient(135deg, rgba(254, 148, 211, 0.05) 0%, rgba(140, 30, 214, 0.05) 100%)';
        });
        
        this.videoUploadZone.addEventListener('drop', (e) => {
            e.preventDefault();
            this.videoUploadZone.style.borderColor = 'rgba(254, 148, 211, 0.5)';
            this.videoUploadZone.style.background = 'linear-gradient(135deg, rgba(254, 148, 211, 0.05) 0%, rgba(140, 30, 214, 0.05) 100%)';
            
            const files = Array.from(e.dataTransfer.files);
            this.handleVideoSelection(files);
        });
    }
    
    handlePhotoSelection(files) {
        console.log(`📸 ${files.length} photo(s) sélectionnée(s)`);
        
        const imageFiles = Array.from(files).filter(file => 
            this.allowedImageTypes.includes(file.type)
        );
        
        if (imageFiles.length === 0) {
            this.showError('Aucune image valide sélectionnée. Types supportés: JPG, PNG, GIF, WebP');
            return;
        }
        
        if (this.photoCounter + imageFiles.length > this.maxPhotos) {
            this.showError(`Maximum ${this.maxPhotos} photos autorisées`);
            return;
        }
        
        // Uploader chaque image sur le serveur
        imageFiles.forEach(file => {
            this.uploadPhotoToServer(file);
        });
    }
    
    async uploadPhotoToServer(file) {
        console.log(`📤 Upload de ${file.name} vers le serveur...`);
        
        const formData = new FormData();
        formData.append('photo', file);
        
        try {
            const response = await fetch('/ajax/upload-photo/', {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': this.getCSRFToken()
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                console.log(`✅ Photo uploadée avec succès: ${data.photo_id}`);
                
                // Ajouter à la liste des photos uploadées
                this.uploadedPhotos.push({
                    id: data.photo_id,
                    url: data.photo_url,
                    name: data.photo_name
                });
                
                // Créer la prévisualisation
                this.createPhotoPreview({
                    file: file,
                    preview: data.photo_url,
                    index: this.photoCounter,
                    serverId: data.photo_id
                });
                
                this.photoCounter++;
                this.updatePhotoCounter();
                this.updateMediaSectionCompletion();
                
            } else {
                this.showError(data.error || 'Erreur lors de l\'upload');
            }
            
        } catch (error) {
            console.error('❌ Erreur upload photo:', error);
            this.showError('Erreur de connexion lors de l\'upload');
        }
    }
    
    handleVideoSelection(files) {
        if (files.length === 0) return;
        
        const file = files[0];
        console.log(`🎥 Vidéo sélectionnée: ${file.name}`);
        
        if (!this.allowedVideoTypes.includes(file.type)) {
            this.showError('Type de vidéo non supporté. Types autorisés: MP4, AVI, MOV, WMV, FLV, WebM');
            return;
        }
        
        if (file.size > this.maxVideoSize) {
            this.showError(`Vidéo trop volumineuse. Taille maximum: ${this.formatFileSize(this.maxVideoSize)}`);
            return;
        }
        
        this.uploadVideoToServer(file);
    }
    
    async uploadVideoToServer(file) {
        console.log(`📤 Upload de ${file.name} vers le serveur...`);
        
        const formData = new FormData();
        formData.append('video', file);
        
        try {
            const response = await fetch('/ajax/upload-video/', {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': this.getCSRFToken()
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                console.log(`✅ Vidéo uploadée avec succès: ${data.video_id}`);
                
                // Stocker l'ID de la vidéo uploadée
                this.uploadedVideo = {
                    id: data.video_id,
                    url: data.video_url,
                    name: data.video_name
                };
                
                // Créer la prévisualisation
                this.createVideoPreview(file, data.video_url);
                this.updateMediaSectionCompletion();
                
            } else {
                this.showError(data.error || 'Erreur lors de l\'upload');
            }
            
        } catch (error) {
            console.error('❌ Erreur upload vidéo:', error);
            this.showError('Erreur de connexion lors de l\'upload');
        }
    }
    
    createPhotoPreview(photoData) {
        const previewDiv = document.createElement('div');
        previewDiv.className = 'photo-preview-item';
        previewDiv.dataset.photoIndex = photoData.index;
        previewDiv.dataset.serverId = photoData.serverId;
        previewDiv.style.cssText = `
            position: relative;
            border-radius: 15px;
            overflow: hidden;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
            animation: fadeInPhoto 0.3s ease-out;
        `;
        
        previewDiv.innerHTML = `
            <img src="${photoData.preview}" alt="Photo ${photoData.index + 1}" style="width: 100%; height: 150px; object-fit: cover;">
            <div class="photo-remove-btn" onclick="unifiedMediaUpload.removePhoto(${photoData.index})" style="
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
                font-weight: bold;
                font-size: 14px;
            ">×</div>
        `;
        
        this.photoPreviewGrid.appendChild(previewDiv);
    }
    
    async removePhoto(index) {
        console.log(`🗑️ Suppression de la photo ${index}`);
        
        // Trouver la photo à supprimer
        const photoToRemove = this.uploadedPhotos[index];
        
        if (photoToRemove) {
            // Supprimer du serveur
            try {
                const response = await fetch(`/ajax/delete-media/photo/${photoToRemove.id}/`, {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': this.getCSRFToken()
                    }
                });
                
                const data = await response.json();
                
                if (data.success) {
                    console.log(`✅ Photo supprimée du serveur: ${photoToRemove.id}`);
                } else {
                    console.error('❌ Erreur suppression serveur:', data.error);
                }
                
            } catch (error) {
                console.error('❌ Erreur suppression photo:', error);
            }
        }
        
        // Supprimer de la liste locale
        this.uploadedPhotos.splice(index, 1);
        
        // Supprimer la prévisualisation
        const previewElement = this.photoPreviewGrid.querySelector(`[data-photo-index="${index}"]`);
        if (previewElement) {
            previewElement.remove();
        }
        
        // Réorganiser les indices
        this.reorganizePhotos();
        
        this.photoCounter = this.uploadedPhotos.length;
        this.updatePhotoCounter();
        this.updateMediaSectionCompletion();
        
        console.log('✅ Photo supprimée');
    }
    
    reorganizePhotos() {
        this.uploadedPhotos.forEach((photo, newIndex) => {
            const previewElement = this.photoPreviewGrid.querySelector(`[data-server-id="${photo.id}"]`);
            if (previewElement) {
                previewElement.dataset.photoIndex = newIndex;
                previewElement.querySelector('.photo-remove-btn').onclick = () => this.removePhoto(newIndex);
            }
        });
    }
    
    createVideoPreview(file, videoUrl) {
        // Mettre à jour le lecteur vidéo
        this.videoPlayer.src = videoUrl;
        this.videoPlayer.load();
        
        // Afficher la prévisualisation
        this.videoPreview.style.display = 'block';
        
        // Masquer la zone d'upload
        this.videoUploadZone.style.display = 'none';
        
        // Ajouter les informations
        this.addVideoInfo(file, videoUrl);
    }
    
    addVideoInfo(file, videoUrl) {
        let videoInfo = this.videoPreview.querySelector('.video-info');
        if (!videoInfo) {
            videoInfo = document.createElement('div');
            videoInfo.className = 'video-info';
            videoInfo.style.cssText = `
                background: linear-gradient(135deg, rgba(254, 148, 211, 0.1) 0%, rgba(140, 30, 214, 0.1) 100%);
                border-radius: 10px;
                padding: 15px;
                margin-top: 15px;
                border: 1px solid rgba(254, 148, 211, 0.2);
            `;
            this.videoPreview.appendChild(videoInfo);
        }
        
        videoInfo.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                <span style="color: #FE94D3; font-weight: 600;">📹 ${file.name}</span>
                <button type="button" onclick="unifiedMediaUpload.removeVideo()" style="
                    background: rgba(244, 67, 54, 0.9);
                    color: white;
                    border: none;
                    border-radius: 50%;
                    width: 30px;
                    height: 30px;
                    cursor: pointer;
                    font-weight: bold;
                    font-size: 16px;
                ">×</button>
            </div>
            <div style="color: rgba(255, 255, 255, 0.8); font-size: 0.9rem;">
                <div>Taille: ${this.formatFileSize(file.size)}</div>
                <div>Type: ${file.type}</div>
                <div>Status: ✅ Uploadé sur le serveur</div>
            </div>
        `;
    }
    
    async removeVideo() {
        console.log('🗑️ Suppression de la vidéo...');
        
        if (this.uploadedVideo) {
            // Supprimer du serveur
            try {
                const response = await fetch(`/ajax/delete-media/video/${this.uploadedVideo.id}/`, {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': this.getCSRFToken()
                    }
                });
                
                const data = await response.json();
                
                if (data.success) {
                    console.log(`✅ Vidéo supprimée du serveur: ${this.uploadedVideo.id}`);
                } else {
                    console.error('❌ Erreur suppression serveur:', data.error);
                }
                
            } catch (error) {
                console.error('❌ Erreur suppression vidéo:', error);
            }
        }
        
        // Vider le lecteur vidéo
        this.videoPlayer.src = '';
        this.videoPlayer.load();
        
        // Masquer la prévisualisation
        this.videoPreview.style.display = 'none';
        
        // Afficher la zone d'upload
        this.videoUploadZone.style.display = 'block';
        
        // Réinitialiser la vidéo uploadée
        this.uploadedVideo = null;
        
        this.updateMediaSectionCompletion();
        
        console.log('✅ Vidéo supprimée');
    }
    
    updatePhotoCounter() {
        if (this.photoCount) {
            this.photoCount.textContent = `${this.photoCounter}/${this.maxPhotos}`;
        }
    }
    
    updateMediaSectionCompletion() {
        console.log('📊 Mise à jour de la completion de la section media...');
        
        // Compter les photos
        const photoCount = this.photoCounter;
        const hasEnoughPhotos = photoCount >= this.minPhotos;
        
        // Vérifier la vidéo
        const hasVideo = this.uploadedVideo !== null;
        
        // Calculer le pourcentage
        let percentage = 0;
        if (hasEnoughPhotos) {
            percentage = hasVideo ? 100 : 90; // 90% si photos OK mais pas de vidéo
        } else {
            percentage = Math.round((photoCount / this.minPhotos) * 90); // Max 90% sans vidéo
        }
        
        console.log(`📸 Section media: ${photoCount}/${this.minPhotos} photos, vidéo: ${hasVideo ? 'oui' : 'non'} (${percentage}%)`);
        
        // Mettre à jour le statut
        this.updateSectionStatus(percentage);
    }
    
    updateSectionStatus(percentage) {
        const statusElement = document.getElementById('media-status');
        const desktopNavItem = document.querySelector('[data-section="media"]');
        
        if (statusElement) {
            if (percentage === 100) {
                statusElement.textContent = 'FINI';
                statusElement.classList.add('completed');
            } else {
                statusElement.textContent = percentage + '% FINI';
                statusElement.classList.remove('completed');
            }
        }
        
        if (desktopNavItem) {
            if (percentage === 100) {
                desktopNavItem.classList.add('completed');
            } else {
                desktopNavItem.classList.remove('completed');
            }
        }
    }
    
    getCSRFToken() {
        const token = document.querySelector('[name=csrfmiddlewaretoken]');
        return token ? token.value : '';
    }
    
    showError(message) {
        console.error('❌ Erreur:', message);
        
        const errorDiv = document.createElement('div');
        errorDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: rgba(244, 67, 54, 0.9);
            color: white;
            padding: 15px 20px;
            border-radius: 10px;
            z-index: 10000;
            max-width: 300px;
            box-shadow: 0 8px 25px rgba(244, 67, 54, 0.3);
        `;
        errorDiv.innerHTML = `
            <div style="display: flex; align-items: center; gap: 10px;">
                <span>⚠️</span>
                <span>${message}</span>
            </div>
        `;
        
        document.body.appendChild(errorDiv);
        
        setTimeout(() => {
            if (errorDiv.parentNode) {
                errorDiv.parentNode.removeChild(errorDiv);
            }
        }, 5000);
    }
    
    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
    
    // Méthodes de diagnostic
    getStatus() {
        return {
            photos: {
                count: this.photoCounter,
                max: this.maxPhotos,
                min: this.minPhotos,
                hasEnough: this.photoCounter >= this.minPhotos,
                uploaded: this.uploadedPhotos.length
            },
            video: {
                hasVideo: this.uploadedVideo !== null,
                video: this.uploadedVideo
            },
            django: {
                photoInputs: this.djangoPhotoInputs.length,
                videoInput: !!this.djangoVideoInput
            }
        };
    }
}

// Initialiser le système
let unifiedMediaUpload;

document.addEventListener('DOMContentLoaded', function() {
    unifiedMediaUpload = new UnifiedMediaUpload();
});

// Exposer globalement
window.unifiedMediaUpload = unifiedMediaUpload;

console.log('✅ Système d\'upload unifié avec upload serveur prêt'); 