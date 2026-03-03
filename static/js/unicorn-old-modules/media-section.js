/**
 * Media Section Handler
 * Gestion des médias (photos/vidéos) avec Supabase
 */

const MediaSection = {
    name: 'MediaSection',
    
    methods: {
        // Initialiser les données des médias
        initializeMediaData() {
            this.formData.profile_photo = null;
            this.formData.gallery_photos = [];
            this.formData.videos = [];
            this.formData.verification_photo = null;
            
            // Progression d'upload
            this.formData.uploadProgress = {
                show: false,
                fileName: '',
                percentage: 0,
                status: ''
            };
        },
        
        // Déclencher la sélection de fichier
        triggerFileUpload(type) {
            const inputMap = {
                'profile': this.$refs.profilePhotoInput,
                'gallery': this.$refs.galleryPhotosInput,
                'video': this.$refs.videosInput,
                'verification': this.$refs.verificationPhotoInput
            };
            
            const input = inputMap[type];
            if (input) {
                input.click();
            }
        },
        
        // Gérer l'upload de fichiers
        async handleFileUpload(event, type) {
            const files = Array.from(event.target.files);
            
            for (const file of files) {
                await this.uploadFile(file, type);
            }
            
            // Réinitialiser l'input
            event.target.value = '';
        },
        
        // Uploader un fichier
        async uploadFile(file, type) {
            try {
                this.showUploadProgress(file.name, 'Preparing upload...');
                
                // Créer FormData
                const formData = new FormData();
                formData.append('file', file);
                formData.append('media_type', this.getMediaType(type));
                
                // Ajouter les paramètres spécifiques
                if (type === 'profile') {
                    formData.append('photo_type', 'profile');
                    formData.append('is_primary', 'true');
                } else if (type === 'gallery') {
                    formData.append('photo_type', 'gallery');
                } else if (type === 'video') {
                    formData.append('video_type', 'intro');
                } else if (type === 'verification') {
                    formData.append('photo_type', 'verification');
                }
                
                // Upload avec progression
                const response = await this.uploadWithProgress('/api/unicorn/media/', formData);
                
                if (response.success) {
                    this.hideUploadProgress();
                    
                    // Ajouter le média aux données
                    this.addMediaToData(response.media, type);
                    
                    // Afficher les avertissements s'il y en a
                    if (response.warnings && response.warnings.length > 0) {
                        this.showWarnings(response.warnings);
                    }
                    
                    this.showSuccess(`✅ ${file.name} uploaded successfully`);
                } else {
                    this.hideUploadProgress();
                    this.showError(`❌ Upload failed: ${response.error || 'Unknown error'}`);
                }
                
            } catch (error) {
                this.hideUploadProgress();
                this.showError(`❌ Upload error: ${error.message}`);
            }
        },
        
        // Upload avec progression
        async uploadWithProgress(url, formData) {
            return new Promise((resolve, reject) => {
                const xhr = new XMLHttpRequest();
                
                // Suivre la progression
                xhr.upload.addEventListener('progress', (e) => {
                    if (e.lengthComputable) {
                        const percentage = Math.round((e.loaded / e.total) * 100);
                        this.updateUploadProgress(percentage, 'Uploading...');
                    }
                });
                
                // Gérer la réponse
                xhr.addEventListener('load', () => {
                    if (xhr.status === 200) {
                        try {
                            const response = JSON.parse(xhr.responseText);
                            resolve(response);
                        } catch (e) {
                            reject(new Error('Invalid response format'));
                        }
                    } else {
                        try {
                            const error = JSON.parse(xhr.responseText);
                            reject(new Error(error.error || 'Upload failed'));
                        } catch (e) {
                            reject(new Error('Upload failed'));
                        }
                    }
                });
                
                // Gérer les erreurs
                xhr.addEventListener('error', () => {
                    reject(new Error('Network error'));
                });
                
                // Envoyer la requête
                xhr.open('POST', url);
                xhr.setRequestHeader('X-CSRFToken', this.getCSRFToken());
                xhr.send(formData);
            });
        },
        
        // Obtenir le type de média
        getMediaType(type) {
            const typeMap = {
                'profile': 'photo',
                'gallery': 'photo',
                'video': 'video',
                'verification': 'photo'
            };
            return typeMap[type] || 'photo';
        },
        
        // Ajouter un média aux données
        addMediaToData(media, type) {
            if (type === 'profile') {
                this.formData.profile_photo = media;
            } else if (type === 'gallery') {
                this.formData.gallery_photos.push(media);
            } else if (type === 'video') {
                this.formData.videos.push(media);
            } else if (type === 'verification') {
                this.formData.verification_photo = media;
            }
            
            // Vérifier la completion de la section
            this.checkSectionCompletion();
        },
        
        // Supprimer un média
        async deleteMedia(media) {
            try {
                const confirmed = confirm(`Are you sure you want to delete "${media.title || media.file_name}"?`);
                if (!confirmed) return;
                
                this.showLoading('Deleting media...');
                
                const response = await fetch(`/api/unicorn/media/${media.id}/`, {
                    method: 'DELETE',
                    headers: {
                        'X-CSRFToken': this.getCSRFToken(),
                        'Content-Type': 'application/json'
                    }
                });
                
                const result = await response.json();
                
                if (result.success) {
                    // Retirer le média des données
                    this.removeMediaFromData(media);
                    this.showSuccess('✅ Media deleted successfully');
                } else {
                    this.showError(`❌ Delete failed: ${result.error}`);
                }
                
            } catch (error) {
                this.showError(`❌ Delete error: ${error.message}`);
            } finally {
                this.hideLoading();
            }
        },
        
        // Retirer un média des données
        removeMediaFromData(media) {
            if (this.formData.profile_photo && this.formData.profile_photo.id === media.id) {
                this.formData.profile_photo = null;
            } else if (this.formData.verification_photo && this.formData.verification_photo.id === media.id) {
                this.formData.verification_photo = null;
            } else {
                // Retirer des tableaux
                this.formData.gallery_photos = this.formData.gallery_photos.filter(m => m.id !== media.id);
                this.formData.videos = this.formData.videos.filter(m => m.id !== media.id);
            }
            
            this.checkSectionCompletion();
        },
        
        // Réorganiser les médias
        async reorderMedia(media, direction) {
            try {
                const currentIndex = this.formData.gallery_photos.findIndex(m => m.id === media.id);
                if (currentIndex === -1) return;
                
                const newIndex = direction === 'up' ? currentIndex - 1 : currentIndex + 1;
                if (newIndex < 0 || newIndex >= this.formData.gallery_photos.length) return;
                
                // Échanger les éléments
                const photos = [...this.formData.gallery_photos];
                [photos[currentIndex], photos[newIndex]] = [photos[newIndex], photos[currentIndex]];
                this.formData.gallery_photos = photos;
                
                // Sauvegarder l'ordre
                const mediaIds = photos.map(p => p.id);
                await this.saveMediaOrder(mediaIds);
                
            } catch (error) {
                this.showError(`❌ Reorder error: ${error.message}`);
            }
        },
        
        // Sauvegarder l'ordre des médias
        async saveMediaOrder(mediaIds) {
            try {
                const response = await fetch('/api/unicorn/media/reorder/', {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': this.getCSRFToken(),
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ media_ids: mediaIds })
                });
                
                const result = await response.json();
                if (!result.success) {
                    this.showError(`❌ Reorder failed: ${result.error}`);
                }
                
            } catch (error) {
                this.showError(`❌ Reorder error: ${error.message}`);
            }
        },
        
        // Éditer un média
        editMedia(media) {
            // Ouvrir un modal d'édition
            this.showMediaEditModal(media);
        },
        
        // Afficher le modal d'édition
        showMediaEditModal(media) {
            // TODO: Implémenter le modal d'édition
            console.log('Edit media:', media);
        },
        
        // Vérifier la completion de la section
        checkSectionCompletion() {
            const hasProfilePhoto = !!this.formData.profile_photo;
            const hasVerificationPhoto = !!this.formData.verification_photo;
            const hasGalleryPhotos = this.formData.gallery_photos.length > 0;
            
            // La section est complète si on a au moins une photo de profil et une photo de vérification
            return hasProfilePhoto && hasVerificationPhoto;
        },
        
        // Progression d'upload
        showUploadProgress(fileName, status) {
            this.formData.uploadProgress = {
                show: true,
                fileName: fileName,
                percentage: 0,
                status: status
            };
        },
        
        updateUploadProgress(percentage, status) {
            this.formData.uploadProgress.percentage = percentage;
            this.formData.uploadProgress.status = status;
        },
        
        hideUploadProgress() {
            this.formData.uploadProgress.show = false;
        },
        
        // Charger les médias depuis l'API
        async loadMedia() {
            try {
                const response = await fetch('/api/unicorn/media/');
                const result = await response.json();
                
                if (result.success) {
                    this.formData.profile_photo = result.media.profile_photo;
                    this.formData.gallery_photos = result.media.gallery_photos || [];
                    this.formData.videos = result.media.videos || [];
                    this.formData.verification_photo = result.media.verification_photo;
                } else {
                    console.error('Error loading media:', result.error);
                }
                
            } catch (error) {
                console.error('Error loading media:', error);
            }
        },
        
        // Obtenir le token CSRF
        getCSRFToken() {
            return document.querySelector('[name=csrfmiddlewaretoken]').value;
        },
        
        // Messages
        showSuccess(message) {
            // TODO: Implémenter les notifications
            console.log(message);
        },
        
        showError(message) {
            // TODO: Implémenter les notifications
            console.error(message);
        },
        
        showWarnings(warnings) {
            // TODO: Implémenter les notifications d'avertissement
            console.warn('Warnings:', warnings);
        },
        
        showLoading(message) {
            // TODO: Implémenter le loading
            console.log(message);
        },
        
        hideLoading() {
            // TODO: Implémenter le loading
        }
    },
    
    // Données de la section
    getData(formData) {
        return {
            // Les médias sont gérés séparément via l'API
            // Cette méthode peut être utilisée pour des métadonnées
            has_profile_photo: !!formData.profile_photo,
            has_verification_photo: !!formData.verification_photo,
            gallery_photos_count: formData.gallery_photos ? formData.gallery_photos.length : 0,
            videos_count: formData.videos ? formData.videos.length : 0
        };
    },
    
    // Validation
    validate(data) {
        const errors = [];
        
        if (!data.has_profile_photo) {
            errors.push('Profile photo is required');
        }
        
        if (!data.has_verification_photo) {
            errors.push('Verification photo is required');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    }
};

// Exporter pour utilisation dans l'app principale
window.MediaSection = MediaSection;
window.UnicornSections = window.UnicornSections || {};
window.UnicornSections.MediaSection = MediaSection;
