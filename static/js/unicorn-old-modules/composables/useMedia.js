// 🦄 UNICORN USE MEDIA - Media Upload & Management Composable
// Handles photo/video uploads, drag & drop, validation, preview

import { api } from '../services/api.js';
import { validateFile, validateImageDimensions, validateVideoDuration } from '../services/validation-rules.js';

/**
 * useMedia - Composable for media management
 * @returns {Object} Media management methods
 */
export function useMedia() {
    return {
        /**
         * Trigger file input click
         * @param {string} type - 'gallery', 'video', or 'verification'
         */
        triggerFileUpload(type) {
            console.log('🔍 triggerFileUpload called with type:', type);
            
            // Wait for next tick to ensure template is rendered
            this.$nextTick(() => {
                const inputMap = {
                    'gallery': this.$refs.galleryPhotosInput,
                    'video': this.$refs.videoInput,
                    'verification': this.$refs.verificationPhotoInput
                };
                
                const input = inputMap[type];
                
                if (input) {
                    input.click();
                    console.log('✅ File input triggered');
                } else {
                    console.error('❌ Input not found for type:', type);
                }
            });
        },
        
        /**
         * Handle file upload event
         * @param {Event} event - File input change event
         * @param {string} type - 'gallery', 'video', or 'verification'
         */
        async handleFileUpload(event, type) {
            const files = Array.from(event.target.files);
            console.log(`📤 Uploading ${files.length} files, type: ${type}`);
            
            for (const file of files) {
                // Validate file type and size
                const validation = validateFile(file, type === 'gallery' ? 'photo' : type);
                if (!validation.valid) {
                    this.errorMessage = validation.error;
                    console.error('❌ File validation failed:', validation.error);
                    continue;
                }
                
                // Validate image dimensions
                if (file.type.startsWith('image/')) {
                    const dimensionCheck = await validateImageDimensions(file, 800, 600);
                    if (!dimensionCheck.valid) {
                        this.errorMessage = dimensionCheck.error;
                        alert(dimensionCheck.error);
                        console.warn(`⚠️ Skipping ${file.name} - ${dimensionCheck.error}`);
                        continue;
                    }
                }
                
                // Upload file
                await this.uploadFile(file, type);
            }
            
            // Reset input
            event.target.value = '';
        },
        
        /**
         * Preview video before upload
         * @param {File} file - Video file
         * @returns {Promise<boolean>} True if user wants to upload
         */
        async previewVideo(file) {
            return new Promise(async (resolve) => {
                // Validate duration first
                const durationCheck = await validateVideoDuration(file, 60);
                if (!durationCheck.valid) {
                    alert(durationCheck.error);
                    resolve(false);
                    return;
                }
                
                const url = URL.createObjectURL(file);
                const duration = durationCheck.duration;
                
                // Create preview modal
                const modal = document.createElement('div');
                modal.style.cssText = `
                    position: fixed;
                    top: 0;
                    left: 0;
                    width: 100%;
                    height: 100%;
                    background: rgba(0, 0, 0, 0.95);
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    justify-content: center;
                    z-index: 10000;
                    backdrop-filter: blur(10px);
                `;
                
                // Video element
                const previewVideo = document.createElement('video');
                previewVideo.src = url;
                previewVideo.controls = true;
                previewVideo.autoplay = true;
                previewVideo.style.cssText = `
                    max-width: 90%;
                    max-height: 70%;
                    border-radius: 16px;
                    box-shadow: 0 20px 60px rgba(255, 20, 147, 0.6);
                    border: 2px solid rgba(255, 105, 180, 0.3);
                `;
                
                // Info section
                const info = document.createElement('div');
                info.style.cssText = `
                    color: white;
                    margin-top: 30px;
                    text-align: center;
                    font-family: 'Inter', sans-serif;
                `;
                info.innerHTML = `
                    <p style="font-size: 24px; font-weight: 700; margin-bottom: 12px; background: linear-gradient(135deg, #FE94D3, #8C1ED6); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                        📹 Preview Your Video
                    </p>
                    <p style="font-size: 16px; color: rgba(255, 255, 255, 0.8);">
                        Duration: <span style="color: #ff69b4; font-weight: 600;">${Math.round(duration)}s</span> • 
                        Size: <span style="color: #ff69b4; font-weight: 600;">${(file.size / 1024 / 1024).toFixed(2)}MB</span>
                    </p>
                `;
                
                // Buttons
                const buttons = document.createElement('div');
                buttons.style.cssText = `
                    margin-top: 30px;
                    display: flex;
                    gap: 20px;
                `;
                
                // Upload button
                const uploadBtn = document.createElement('button');
                uploadBtn.innerHTML = '<i class="fas fa-upload"></i> Upload This Video';
                uploadBtn.style.cssText = `
                    padding: 16px 40px;
                    background: linear-gradient(135deg, #ff1493 0%, #ff69b4 100%);
                    color: white;
                    border: none;
                    border-radius: 12px;
                    font-size: 18px;
                    font-weight: 700;
                    cursor: pointer;
                    transition: all 0.3s ease;
                    box-shadow: 0 8px 25px rgba(255, 20, 147, 0.5);
                    display: flex;
                    align-items: center;
                    gap: 10px;
                `;
                uploadBtn.onmouseover = () => {
                    uploadBtn.style.transform = 'translateY(-2px) scale(1.05)';
                    uploadBtn.style.boxShadow = '0 12px 35px rgba(255, 20, 147, 0.7)';
                };
                uploadBtn.onmouseout = () => {
                    uploadBtn.style.transform = 'none';
                    uploadBtn.style.boxShadow = '0 8px 25px rgba(255, 20, 147, 0.5)';
                };
                uploadBtn.onclick = () => {
                    URL.revokeObjectURL(url);
                    document.body.removeChild(modal);
                    resolve(true);
                };
                
                // Cancel button
                const cancelBtn = document.createElement('button');
                cancelBtn.innerHTML = '<i class="fas fa-times"></i> Cancel';
                cancelBtn.style.cssText = `
                    padding: 16px 40px;
                    background: rgba(255, 255, 255, 0.05);
                    color: white;
                    border: 2px solid rgba(255, 255, 255, 0.2);
                    border-radius: 12px;
                    font-size: 18px;
                    font-weight: 700;
                    cursor: pointer;
                    transition: all 0.3s ease;
                    display: flex;
                    align-items: center;
                    gap: 10px;
                `;
                cancelBtn.onmouseover = () => {
                    cancelBtn.style.background = 'rgba(255, 255, 255, 0.1)';
                    cancelBtn.style.borderColor = 'rgba(255, 255, 255, 0.4)';
                    cancelBtn.style.transform = 'translateY(-2px) scale(1.05)';
                };
                cancelBtn.onmouseout = () => {
                    cancelBtn.style.background = 'rgba(255, 255, 255, 0.05)';
                    cancelBtn.style.borderColor = 'rgba(255, 255, 255, 0.2)';
                    cancelBtn.style.transform = 'none';
                };
                cancelBtn.onclick = () => {
                    URL.revokeObjectURL(url);
                    document.body.removeChild(modal);
                    resolve(false);
                };
                
                buttons.appendChild(uploadBtn);
                buttons.appendChild(cancelBtn);
                
                modal.appendChild(previewVideo);
                modal.appendChild(info);
                modal.appendChild(buttons);
                document.body.appendChild(modal);
            });
        },
        
        /**
         * Upload file to server
         * @param {File} file - File to upload
         * @param {string} type - 'gallery', 'video', or 'verification'
         */
        async uploadFile(file, type) {
            try {
                // Preview video before upload
                if (type === 'video' && file.type.startsWith('video/')) {
                    const shouldUpload = await this.previewVideo(file);
                    if (!shouldUpload) {
                        console.log('❌ User cancelled video upload');
                        return;
                    }
                }
                
                // Show upload progress
                this.formData.uploadProgress = {
                    show: true,
                    fileName: file.name,
                    percentage: 0,
                    status: 'Uploading...'
                };
                
                // Upload via API with progress tracking
                const result = await api.uploadMedia(
                    file,
                    type === 'gallery' ? 'photo' : type,
                    type === 'gallery' ? 'gallery' : undefined,
                    (percentage) => {
                        this.formData.uploadProgress.percentage = percentage;
                    }
                );
                
                // Update progress
                this.formData.uploadProgress.percentage = 100;
                this.formData.uploadProgress.status = '✅ Uploaded successfully!';
                
                // Update formData based on type
                if (type === 'gallery') {
                    this.formData.gallery_photos.push(result.media);
                } else if (type === 'video') {
                    this.formData.video = result.media;
                } else if (type === 'verification') {
                    this.formData.verification_photo = result.media;
                }
                
                this.successMessage = `✅ ${file.name} uploaded successfully!`;
                
                // Hide progress after delay
                setTimeout(() => {
                    this.formData.uploadProgress.show = false;
                }, 2000);
                
            } catch (error) {
                console.error('❌ Upload error:', error);
                this.formData.uploadProgress.status = '❌ Upload failed!';
                this.errorMessage = error.message || 'Upload failed. Please try again.';
                
                setTimeout(() => {
                    this.formData.uploadProgress.show = false;
                }, 3000);
            }
        },
        
        /**
         * Delete media
         * @param {Object} media - Media object to delete
         */
        async deleteMedia(media) {
            if (!confirm(`Delete "${media.file_name || 'this file'}"?`)) {
                return;
            }
            
            try {
                console.log('🗑️ Deleting media:', media);
                
                await api.deleteMedia(media.id);
                
                // Remove from formData based on type
                if (media.media_type === 'photo' && media.photo_type === 'gallery') {
                    const index = this.formData.gallery_photos.findIndex(p => p.id === media.id);
                    if (index > -1) {
                        this.formData.gallery_photos.splice(index, 1);
                    }
                } else if (media.media_type === 'video') {
                    this.formData.video = null;
                } else if (media.media_type === 'photo' && media.photo_type === 'verification') {
                    this.formData.verification_photo = null;
                }
                
                this.successMessage = '✅ Media deleted successfully!';
                setTimeout(() => {
                    this.successMessage = '';
                }, 3000);
                
            } catch (error) {
                console.error('❌ Delete error:', error);
                this.errorMessage = 'Failed to delete media. Please try again.';
                setTimeout(() => {
                    this.errorMessage = '';
                }, 3000);
            }
        },
        
        /**
         * Handle drag start
         * @param {DragEvent} event - Drag event
         * @param {number} index - Item index
         */
        handleDragStart(event, index) {
            this.draggedIndex = index;
            event.dataTransfer.effectAllowed = 'move';
            event.dataTransfer.setData('text/html', event.target.innerHTML);
            event.target.style.opacity = '0.4';
            console.log('🎯 Drag started:', index);
        },
        
        /**
         * Handle drag over
         * @param {DragEvent} event - Drag event
         * @param {number} index - Item index
         */
        handleDragOver(event, index) {
            event.preventDefault();
            this.dragOverIndex = index;
            event.dataTransfer.dropEffect = 'move';
        },
        
        /**
         * Handle drop
         * @param {DragEvent} event - Drop event
         * @param {number} dropIndex - Drop index
         */
        handleDrop(event, dropIndex) {
            event.preventDefault();
            event.stopPropagation();
            
            if (this.draggedIndex === null || this.draggedIndex === dropIndex) {
                return;
            }
            
            console.log(`🎯 Dropping from ${this.draggedIndex} to ${dropIndex}`);
            
            // Reorder array
            const photos = [...this.formData.gallery_photos];
            const [draggedPhoto] = photos.splice(this.draggedIndex, 1);
            photos.splice(dropIndex, 0, draggedPhoto);
            
            this.formData.gallery_photos = photos;
            
            // Save new order
            this.savePhotoOrder();
            
            this.draggedIndex = null;
            this.dragOverIndex = null;
        },
        
        /**
         * Handle drag end
         * @param {DragEvent} event - Drag event
         */
        handleDragEnd(event) {
            event.target.style.opacity = '1';
            this.draggedIndex = null;
            this.dragOverIndex = null;
        },
        
        /**
         * Save photo order to backend
         */
        async savePhotoOrder() {
            try {
                const photoIds = this.formData.gallery_photos.map(p => p.id);
                console.log('💾 Saving photo order:', photoIds);
                
                await api.reorderPhotos(photoIds);
                
                console.log('✅ Photo order saved');
                this.successMessage = '✅ Photos reordered successfully!';
                setTimeout(() => {
                    this.successMessage = '';
                }, 2000);
                
            } catch (error) {
                console.error('❌ Error saving photo order:', error);
                this.errorMessage = '❌ Failed to save photo order';
                setTimeout(() => {
                    this.errorMessage = '';
                }, 3000);
            }
        },
        
        /**
         * Edit media (placeholder)
         * @param {Object} media - Media object
         */
        editMedia(media) {
            console.log('Edit media:', media);
            // TODO: Implement edit functionality
            this.errorMessage = 'Edit functionality coming soon!';
            setTimeout(() => {
                this.errorMessage = '';
            }, 2000);
        },
        
        /**
         * Reorder media (placeholder)
         * @param {Object} media - Media object
         * @param {string} direction - 'up' or 'down'
         */
        reorderMedia(media, direction) {
            console.log('Reorder media:', media, direction);
            // TODO: Implement reorder functionality
        }
    };
}

