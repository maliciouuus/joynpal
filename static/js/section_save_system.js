/**
 * Section Save System - Gère la sauvegarde automatique des sections
 * et empêche la navigation tant que la section n'est pas sauvegardée
 */
class SectionSaveSystem {
    constructor() {
        this.currentSection = 1;
        this.sections = [
            'basic-info',
            'contact-info', 
            'services',
            'appearance',
            'media'
        ];
        this.sectionStatus = {};
        this.draftData = null;
        
        this.init();
    }
    
    init() {
        this.loadDraftStatus();
        this.setupEventListeners();
        this.updateNavigationButtons();
    }
    
    async loadDraftStatus() {
        try {
            const response = await fetch('/ajax/get-draft-status/', {
                method: 'GET',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': this.getCSRFToken()
                }
            });
            
            const data = await response.json();
            
            if (data.success && data.draft) {
                this.sectionStatus = {
                    'basic-info': data.draft.basic_info_completed,
                    'contact-info': data.draft.contact_completed,
                    'services': data.draft.services_completed,
                    'appearance': data.draft.appearance_completed,
                    'media': data.draft.media_completed
                };
                
                this.loadDraftData();
                this.updateSectionIndicators();
            }
        } catch (error) {
            console.error('Erreur lors du chargement du statut:', error);
        }
    }
    
    async loadDraftData() {
        try {
            const response = await fetch('/ajax/load-draft-data/', {
                method: 'GET',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': this.getCSRFToken()
                }
            });
            
            const data = await response.json();
            
            if (data.success && data.data) {
                this.draftData = data.data;
                this.populateFormFields();
            }
        } catch (error) {
            console.error('Erreur lors du chargement des données:', error);
        }
    }
    
    populateFormFields() {
        if (!this.draftData) return;
        
        // Basic Info
        if (this.draftData.basic_info) {
            Object.keys(this.draftData.basic_info).forEach(field => {
                const element = document.querySelector(`[name="${field}"]`);
                if (element && this.draftData.basic_info[field]) {
                    element.value = this.draftData.basic_info[field];
                }
            });
        }
        
        // Contact Info
        if (this.draftData.contact) {
            Object.keys(this.draftData.contact).forEach(field => {
                const element = document.querySelector(`[name="${field}"]`);
                if (element && this.draftData.contact[field]) {
                    element.value = this.draftData.contact[field];
                }
            });
        }
        
        // Services
        if (this.draftData.services) {
            // Services offered for
            if (this.draftData.services.services_offered_for) {
                this.draftData.services.services_offered_for.forEach(service => {
                    const checkbox = document.querySelector(`input[name="services_offered_for"][value="${service}"]`);
                    if (checkbox) checkbox.checked = true;
                });
            }
            
            // Provided services
            if (this.draftData.services.provided_services) {
                this.draftData.services.provided_services.forEach(service => {
                    const checkbox = document.querySelector(`input[name="provided_services"][value="${service}"]`);
                    if (checkbox) checkbox.checked = true;
                });
            }
            
            // Languages spoken
            if (this.draftData.services.languages_spoken) {
                this.draftData.services.languages_spoken.forEach(language => {
                    const checkbox = document.querySelector(`input[name="languages_spoken"][value="${language}"]`);
                    if (checkbox) checkbox.checked = true;
                });
            }
        }
        
        // Appearance
        if (this.draftData.appearance && this.draftData.appearance.description) {
            const descriptionField = document.querySelector('[name="description"]');
            if (descriptionField) {
                descriptionField.value = this.draftData.appearance.description;
            }
        }
    }
    
    setupEventListeners() {
        // Intercepter les clics sur les boutons de navigation
        const nextButtons = document.querySelectorAll('.next-section');
        const prevButtons = document.querySelectorAll('.prev-section');
        
        nextButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                e.preventDefault();
                this.handleNextSection();
            });
        });
        
        prevButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                e.preventDefault();
                this.handlePrevSection();
            });
        });
        
        // Auto-save sur changement de champs
        this.setupAutoSave();
    }
    
    setupAutoSave() {
        // Basic Info fields
        const basicInfoFields = document.querySelectorAll('#basic-info input, #basic-info select');
        basicInfoFields.forEach(field => {
            field.addEventListener('change', () => {
                this.autoSaveSection('basic-info');
            });
        });
        
        // Contact fields
        const contactFields = document.querySelectorAll('#contact-info input, #contact-info select');
        contactFields.forEach(field => {
            field.addEventListener('change', () => {
                this.autoSaveSection('contact-info');
            });
        });
        
        // Services checkboxes
        const serviceCheckboxes = document.querySelectorAll('input[name="services_offered_for"], input[name="provided_services"], input[name="languages_spoken"]');
        serviceCheckboxes.forEach(checkbox => {
            checkbox.addEventListener('change', () => {
                this.autoSaveSection('services');
            });
        });
        
        // Appearance description
        const descriptionField = document.querySelector('[name="description"]');
        if (descriptionField) {
            descriptionField.addEventListener('input', () => {
                this.autoSaveSection('appearance');
            });
        }
    }
    
    async autoSaveSection(sectionName) {
        // Délai pour éviter trop de requêtes
        clearTimeout(this.autoSaveTimeout);
        this.autoSaveTimeout = setTimeout(() => {
            this.saveSection(sectionName);
        }, 1000);
    }
    
    async handleNextSection() {
        const currentSectionName = this.sections[this.currentSection - 1];
        
        // Sauvegarder la section actuelle
        const saved = await this.saveSection(currentSectionName);
        
        if (saved && this.sectionStatus[currentSectionName]) {
            // Section sauvegardée et complète, permettre la navigation
            this.navigateToSection(this.currentSection + 1);
        } else if (saved) {
            // Section sauvegardée mais incomplète
            this.showMessage('Section sauvegardée mais incomplète. Veuillez remplir tous les champs requis.', 'warning');
        } else {
            // Erreur de sauvegarde
            this.showMessage('Erreur lors de la sauvegarde. Veuillez réessayer.', 'error');
        }
    }
    
    handlePrevSection() {
        // Navigation vers la section précédente (toujours autorisée)
        this.navigateToSection(this.currentSection - 1);
    }
    
    async saveSection(sectionName) {
        try {
            const formData = this.getSectionData(sectionName);
            const endpoint = this.getSaveEndpoint(sectionName);
            
            const response = await fetch(endpoint, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': this.getCSRFToken()
                },
                body: formData
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.sectionStatus[sectionName] = data.section_completed;
                this.updateSectionIndicators();
                this.updateNavigationButtons();
                
                if (data.section_completed) {
                    this.showMessage(data.message, 'success');
                }
                
                return true;
            } else {
                this.showMessage(data.error || 'Erreur lors de la sauvegarde', 'error');
                return false;
            }
            
        } catch (error) {
            console.error('Erreur lors de la sauvegarde:', error);
            this.showMessage('Erreur de connexion lors de la sauvegarde', 'error');
            return false;
        }
    }
    
    getSectionData(sectionName) {
        const formData = new FormData();
        
        switch (sectionName) {
            case 'basic-info':
                const basicFields = ['escort_name', 'age', 'height', 'weight', 'hair_color', 'eye_color', 'ethnicity', 'body_type', 'bust_size', 'cup_size'];
                basicFields.forEach(field => {
                    const element = document.querySelector(`[name="${field}"]`);
                    if (element) {
                        formData.append(field, element.value);
                    }
                });
                break;
                
            case 'contact-info':
                const contactFields = ['phone', 'email', 'website', 'city', 'country'];
                contactFields.forEach(field => {
                    const element = document.querySelector(`[name="${field}"]`);
                    if (element) {
                        formData.append(field, element.value);
                    }
                });
                break;
                
            case 'services':
                // Services offered for
                document.querySelectorAll('input[name="services_offered_for"]:checked').forEach(checkbox => {
                    formData.append('services_offered_for', checkbox.value);
                });
                
                // Provided services
                document.querySelectorAll('input[name="provided_services"]:checked').forEach(checkbox => {
                    formData.append('provided_services', checkbox.value);
                });
                
                // Languages spoken
                document.querySelectorAll('input[name="languages_spoken"]:checked').forEach(checkbox => {
                    formData.append('languages_spoken', checkbox.value);
                });
                break;
                
            case 'appearance':
                const descriptionField = document.querySelector('[name="description"]');
                if (descriptionField) {
                    formData.append('description', descriptionField.value);
                }
                break;
                
            case 'media':
                // Photos (utiliser les IDs des photos uploadées)
                if (window.unifiedMediaUpload && window.unifiedMediaUpload.uploadedPhotos) {
                    window.unifiedMediaUpload.uploadedPhotos.forEach(photoId => {
                        formData.append('photos', photoId);
                    });
                }
                
                // Video
                if (window.unifiedMediaUpload && window.unifiedMediaUpload.uploadedVideo) {
                    formData.append('video', window.unifiedMediaUpload.uploadedVideo);
                }
                break;
        }
        
        return formData;
    }
    
    getSaveEndpoint(sectionName) {
        // ⚠️ DEPRECATED: Ces endpoints ne sont plus utilisés
        // Utiliser les endpoints Unicorn à la place :
        // - /api/unicorn/sections/basic-info/
        // - /api/unicorn/sections/contact-info/
        // - /api/unicorn/sections/services/
        // - /api/unicorn/media/
        const endpoints = {
            'basic-info': '/api/unicorn/sections/basic-info/',
            'contact-info': '/api/unicorn/sections/contact-info/',
            'services': '/api/unicorn/sections/services/',
            'appearance': '/api/unicorn/sections/appearance/',
            'media': '/api/unicorn/media/'
        };
        
        return endpoints[sectionName];
    }
    
    navigateToSection(sectionNumber) {
        if (sectionNumber < 1 || sectionNumber > this.sections.length) {
            return;
        }
        
        // Vérifier si on peut accéder à cette section
        if (sectionNumber > 1) {
            const previousSection = this.sections[sectionNumber - 2];
            if (!this.sectionStatus[previousSection]) {
                this.showMessage('Veuillez compléter la section précédente avant de continuer.', 'warning');
                return;
            }
        }
        
        this.currentSection = sectionNumber;
        
        // Masquer toutes les sections
        document.querySelectorAll('.form-section').forEach(section => {
            section.style.display = 'none';
        });
        
        // Afficher la section actuelle
        const currentSectionElement = document.getElementById(this.sections[sectionNumber - 1]);
        if (currentSectionElement) {
            currentSectionElement.style.display = 'block';
        }
        
        this.updateNavigationButtons();
        this.updateProgressBar();
    }
    
    updateSectionIndicators() {
        this.sections.forEach((section, index) => {
            const indicator = document.querySelector(`.section-indicator[data-section="${section}"]`);
            if (indicator) {
                if (this.sectionStatus[section]) {
                    indicator.classList.add('completed');
                    indicator.classList.remove('incomplete');
                } else {
                    indicator.classList.add('incomplete');
                    indicator.classList.remove('completed');
                }
            }
        });
    }
    
    updateNavigationButtons() {
        const nextButtons = document.querySelectorAll('.next-section');
        const prevButtons = document.querySelectorAll('.prev-section');
        
        nextButtons.forEach(button => {
            const currentSectionName = this.sections[this.currentSection - 1];
            if (this.sectionStatus[currentSectionName]) {
                button.disabled = false;
                button.classList.remove('disabled');
            } else {
                button.disabled = true;
                button.classList.add('disabled');
            }
        });
        
        prevButtons.forEach(button => {
            button.disabled = false;
            button.classList.remove('disabled');
        });
    }
    
    updateProgressBar() {
        const progressBar = document.querySelector('.progress-bar');
        if (progressBar) {
            const progress = (this.currentSection / this.sections.length) * 100;
            progressBar.style.width = `${progress}%`;
        }
    }
    
    showMessage(message, type = 'info') {
        // Créer un élément de message temporaire
        const messageElement = document.createElement('div');
        messageElement.className = `alert alert-${type} section-message`;
        messageElement.textContent = message;
        
        // Ajouter au formulaire
        const form = document.querySelector('.escort-form');
        if (form) {
            form.insertBefore(messageElement, form.firstChild);
            
            // Supprimer après 5 secondes
            setTimeout(() => {
                if (messageElement.parentNode) {
                    messageElement.parentNode.removeChild(messageElement);
                }
            }, 5000);
        }
    }
    
    getCSRFToken() {
        const token = document.querySelector('[name=csrfmiddlewaretoken]');
        return token ? token.value : '';
    }
}

// Initialiser le système quand le DOM est chargé
document.addEventListener('DOMContentLoaded', () => {
    window.sectionSaveSystem = new SectionSaveSystem();
});

// Fonctions globales pour les tests
window.testSectionSave = () => {
    if (window.sectionSaveSystem) {
        console.log('Section Save System Status:', window.sectionSaveSystem.sectionStatus);
        console.log('Current Section:', window.sectionSaveSystem.currentSection);
        console.log('Draft Data:', window.sectionSaveSystem.draftData);
    }
};

window.saveCurrentSection = () => {
    if (window.sectionSaveSystem) {
        const currentSectionName = window.sectionSaveSystem.sections[window.sectionSaveSystem.currentSection - 1];
        return window.sectionSaveSystem.saveSection(currentSectionName);
    }
}; 