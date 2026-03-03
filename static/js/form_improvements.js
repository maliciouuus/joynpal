// Améliorations du formulaire add_escort_profile
// - Sauvegarde automatique
// - Correction du problème de soumission
// - Validation améliorée
// - Feedback utilisateur

console.log('🚀 Chargement des améliorations du formulaire...');

// Configuration
const FORM_CONFIG = {
    autoSaveInterval: 30000, // 30 secondes
    localStorageKey: 'escort_profile_draft',
    minPhotos: 3,
    maxPhotos: 20,
    sections: ['basic', 'personal', 'media', 'services', 'verification', 'contact', 'location', 'pricing']
};

// Classe principale pour gérer le formulaire
class EscortFormManager {
    constructor() {
        this.form = null;
        this.currentSection = 0;
        this.autoSaveTimer = null;
        this.isSubmitting = false;
        this.init();
    }

    init() {
        console.log('🔧 Initialisation du gestionnaire de formulaire...');
        
        // Attendre que le DOM soit chargé
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => this.setupForm());
        } else {
            this.setupForm();
        }
    }

    setupForm() {
        this.form = document.getElementById('escortForm');
        if (!this.form) {
            console.error('❌ Formulaire non trouvé');
            return;
        }

        console.log('✅ Formulaire trouvé, configuration...');
        
        // Configuration des événements
        this.setupEventListeners();
        
        // Restauration des données sauvegardées
        this.restoreDraft();
        
        // Démarrage de la sauvegarde automatique
        this.startAutoSave();
        
        // Amélioration de la validation
        this.setupEnhancedValidation();
        
        // Correction du bouton submit
        this.fixSubmitButton();
        
        console.log('✅ Configuration terminée');
    }

    setupEventListeners() {
        // Événement de soumission du formulaire
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
        
        // Événements sur les champs pour la sauvegarde
        const inputs = this.form.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('change', () => this.saveDraft());
            input.addEventListener('input', () => this.debouncedSave());
        });

        // Événements sur les uploads de fichiers
        const fileInputs = this.form.querySelectorAll('input[type="file"]');
        fileInputs.forEach(input => {
            input.addEventListener('change', () => this.handleFileUpload(input));
        });

        // Événements sur les boutons de navigation
        const nextBtn = document.getElementById('nextBtn');
        const prevBtn = document.getElementById('prevBtn');
        const submitBtn = document.getElementById('submitBtn');

        if (nextBtn) nextBtn.addEventListener('click', () => this.nextSection());
        if (prevBtn) prevBtn.addEventListener('click', () => this.prevSection());
        if (submitBtn) submitBtn.addEventListener('click', () => this.handleSubmitClick());
    }

    // Gestion de la soumission
    handleSubmit(e) {
        console.log('🎯 Soumission du formulaire...');
        
        if (this.isSubmitting) {
            console.log('⚠️ Soumission déjà en cours...');
            e.preventDefault();
            return;
        }

        // Validation avant soumission
        if (!this.validateForm()) {
            console.log('❌ Validation échouée');
            e.preventDefault();
            this.showError('Veuillez corriger les erreurs avant de soumettre');
            return;
        }

        // Préparation des données
        this.prepareFormData();
        
        // Marquer comme en cours de soumission
        this.isSubmitting = true;
        this.showLoadingState();
        
        console.log('✅ Formulaire prêt pour soumission');
        // Laisser la soumission normale se faire
    }

    handleSubmitClick() {
        console.log('🎯 Clic sur le bouton submit');
        
        // Déclencher la soumission du formulaire
        if (this.form) {
            this.form.dispatchEvent(new Event('submit', { bubbles: true }));
        }
    }

    // Validation améliorée
    validateForm() {
        console.log('🔍 Validation du formulaire...');
        
        let isValid = true;
        const errors = [];

        // Validation des champs requis
        const requiredFields = this.form.querySelectorAll('[required]');
        requiredFields.forEach(field => {
            if (!field.value.trim()) {
                field.classList.add('error');
                errors.push(`${field.name || field.id} est requis`);
                isValid = false;
            } else {
                field.classList.remove('error');
            }
        });

        // Validation des photos
        const photoValidation = this.validatePhotos();
        if (!photoValidation.isValid) {
            errors.push(photoValidation.message);
            isValid = false;
        }

        // Validation des emails
        const emailFields = this.form.querySelectorAll('input[type="email"]');
        emailFields.forEach(field => {
            if (field.value && !this.isValidEmail(field.value)) {
                field.classList.add('error');
                errors.push('Email invalide');
                isValid = false;
            }
        });

        // Validation des URLs
        const urlFields = this.form.querySelectorAll('input[type="url"]');
        urlFields.forEach(field => {
            if (field.value && !this.isValidUrl(field.value)) {
                field.classList.add('error');
                errors.push('URL invalide');
                isValid = false;
            }
        });

        // Affichage des erreurs
        if (!isValid) {
            this.showErrors(errors);
        } else {
            this.hideErrors();
        }

        console.log('Validation:', isValid ? '✅' : '❌');
        return isValid;
    }

    validatePhotos() {
        const photoInputs = this.form.querySelectorAll('input[type="file"][accept*="image"]');
        let totalPhotos = 0;

        photoInputs.forEach(input => {
            if (input.files) {
                totalPhotos += input.files.length;
            }
        });

        if (totalPhotos < FORM_CONFIG.minPhotos) {
            return {
                isValid: false,
                message: `Au moins ${FORM_CONFIG.minPhotos} photos sont requises`
            };
        }

        if (totalPhotos > FORM_CONFIG.maxPhotos) {
            return {
                isValid: false,
                message: `Maximum ${FORM_CONFIG.maxPhotos} photos autorisées`
            };
        }

        return { isValid: true };
    }

    // Sauvegarde automatique
    startAutoSave() {
        this.autoSaveTimer = setInterval(() => {
            this.saveDraft();
        }, FORM_CONFIG.autoSaveInterval);
        
        console.log('💾 Sauvegarde automatique activée');
    }

    saveDraft() {
        try {
            const formData = new FormData(this.form);
            const draft = {};

            // Convertir FormData en objet
            for (let [key, value] of formData.entries()) {
                if (value instanceof File) {
                    // Pour les fichiers, on sauvegarde juste le nom
                    draft[key] = { name: value.name, size: value.size, type: value.type };
                } else {
                    draft[key] = value;
                }
            }

            // Ajouter la section actuelle
            draft.currentSection = this.currentSection;
            draft.lastSaved = new Date().toISOString();

            // Sauvegarder dans localStorage
            localStorage.setItem(FORM_CONFIG.localStorageKey, JSON.stringify(draft));
            
            console.log('💾 Brouillon sauvegardé');
            this.showSaveIndicator();
        } catch (error) {
            console.error('❌ Erreur lors de la sauvegarde:', error);
        }
    }

    restoreDraft() {
        try {
            const saved = localStorage.getItem(FORM_CONFIG.localStorageKey);
            if (!saved) return;

            const draft = JSON.parse(saved);
            console.log('📂 Restauration du brouillon...');

            // Restaurer les valeurs des champs
            Object.keys(draft).forEach(key => {
                if (key === 'currentSection' || key === 'lastSaved') return;
                
                const field = this.form.querySelector(`[name="${key}"]`);
                if (field && draft[key] !== null && draft[key] !== undefined) {
                    if (field.type === 'file') {
                        // Pour les fichiers, on ne peut pas restaurer automatiquement
                        console.log(`Fichier ${key}: ${draft[key].name}`);
                    } else {
                        field.value = draft[key];
                    }
                }
            });

            // Restaurer la section
            if (draft.currentSection !== undefined) {
                this.currentSection = draft.currentSection;
                this.showSection(this.currentSection);
            }

            console.log('✅ Brouillon restauré');
            this.showRestoreIndicator();
        } catch (error) {
            console.error('❌ Erreur lors de la restauration:', error);
        }
    }

    // Navigation des sections
    nextSection() {
        if (this.currentSection < FORM_CONFIG.sections.length - 1) {
            this.currentSection++;
            this.showSection(this.currentSection);
        }
    }

    prevSection() {
        if (this.currentSection > 0) {
            this.currentSection--;
            this.showSection(this.currentSection);
        }
    }

    showSection(sectionIndex) {
        // Masquer toutes les sections
        FORM_CONFIG.sections.forEach(sectionName => {
            const section = document.getElementById(sectionName);
            if (section) section.classList.remove('active');
        });

        // Afficher la section actuelle
        const currentSection = document.getElementById(FORM_CONFIG.sections[sectionIndex]);
        if (currentSection) {
            currentSection.classList.add('active');
        }

        // Mettre à jour les boutons
        this.updateNavigationButtons(sectionIndex);
        
        // Mettre à jour les statuts de completion
        this.updateCompletionStatus();
    }

    updateNavigationButtons(sectionIndex) {
        const prevBtn = document.getElementById('prevBtn');
        const nextBtn = document.getElementById('nextBtn');
        const submitBtn = document.getElementById('submitBtn');

        if (prevBtn) {
            prevBtn.style.display = sectionIndex === 0 ? 'none' : 'inline-flex';
        }

        if (nextBtn) {
            nextBtn.style.display = sectionIndex === FORM_CONFIG.sections.length - 1 ? 'none' : 'inline-flex';
        }

        if (submitBtn) {
            submitBtn.style.display = sectionIndex === FORM_CONFIG.sections.length - 1 ? 'inline-flex' : 'none';
        }
    }

    // Correction du bouton submit
    fixSubmitButton() {
        const submitBtn = document.getElementById('submitBtn');
        if (!submitBtn) {
            console.error('❌ Bouton submit non trouvé');
            return;
        }

        // S'assurer que le bouton est visible sur la dernière section
        submitBtn.style.display = 'inline-flex';
        submitBtn.style.visibility = 'visible';
        submitBtn.style.opacity = '1';
        
        // Ajouter des styles pour s'assurer qu'il est cliquable
        submitBtn.style.pointerEvents = 'auto';
        submitBtn.style.cursor = 'pointer';
        
        console.log('✅ Bouton submit corrigé');
    }

    // Préparation des données du formulaire
    prepareFormData() {
        // S'assurer que tous les champs sont correctement nommés
        const formsetInputs = this.form.querySelectorAll('[name*="formset"]');
        formsetInputs.forEach(input => {
            if (!input.name.includes('TOTAL_FORMS')) {
                console.log('Préparation du champ:', input.name, input.value);
            }
        });
    }

    // Gestion des uploads de fichiers
    handleFileUpload(input) {
        console.log('📁 Upload de fichier:', input.name);
        
        if (input.files && input.files.length > 0) {
            console.log('Fichiers sélectionnés:', input.files.length);
            
            // Validation des types de fichiers
            Array.from(input.files).forEach(file => {
                if (input.accept && !input.accept.includes(file.type)) {
                    this.showError(`Type de fichier non autorisé: ${file.name}`);
                }
            });
        }
        
        // Sauvegarder après upload
        this.saveDraft();
    }

    // Utilitaires
    isValidEmail(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    }

    isValidUrl(url) {
        try {
            new URL(url);
            return true;
        } catch {
            return false;
        }
    }

    debouncedSave() {
        clearTimeout(this.saveTimeout);
        this.saveTimeout = setTimeout(() => this.saveDraft(), 1000);
    }

    // Feedback utilisateur
    showLoadingState() {
        const submitBtn = document.getElementById('submitBtn');
        if (submitBtn) {
            submitBtn.textContent = '⏳ Création en cours...';
            submitBtn.disabled = true;
        }
    }

    showSaveIndicator() {
        this.showNotification('💾 Brouillon sauvegardé', 'success');
    }

    showRestoreIndicator() {
        this.showNotification('📂 Brouillon restauré', 'info');
    }

    showError(message) {
        this.showNotification(message, 'error');
    }

    showErrors(errors) {
        const message = errors.join('\n');
        this.showNotification(message, 'error');
    }

    hideErrors() {
        // Masquer les notifications d'erreur
        const errorNotifications = document.querySelectorAll('.notification.error');
        errorNotifications.forEach(notification => {
            notification.remove();
        });
    }

    showNotification(message, type = 'info') {
        // Créer une notification
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        
        // Styles de base
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            border-radius: 8px;
            color: white;
            font-weight: 600;
            z-index: 10000;
            max-width: 300px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            animation: slideIn 0.3s ease;
        `;

        // Couleurs selon le type
        switch (type) {
            case 'success':
                notification.style.background = '#4CAF50';
                break;
            case 'error':
                notification.style.background = '#f44336';
                break;
            case 'info':
                notification.style.background = '#2196F3';
                break;
        }

        // Ajouter au DOM
        document.body.appendChild(notification);

        // Supprimer après 5 secondes
        setTimeout(() => {
            notification.remove();
        }, 5000);
    }

    // Mise à jour du statut de completion
    updateCompletionStatus() {
        FORM_CONFIG.sections.forEach((sectionName, index) => {
            const section = document.getElementById(sectionName);
            if (!section) return;

            const fields = section.querySelectorAll('input, select, textarea');
            const filledFields = Array.from(fields).filter(field => {
                if (field.type === 'file') {
                    return field.files && field.files.length > 0;
                }
                return field.value && field.value.trim() !== '';
            });

            const completionPercentage = fields.length > 0 ? 
                Math.round((filledFields.length / fields.length) * 100) : 0;

            // Mettre à jour l'indicateur de completion
            const statusElement = document.getElementById(sectionName + '-status');
            if (statusElement) {
                statusElement.textContent = `${completionPercentage}%`;
                statusElement.className = completionPercentage === 100 ? 'completed' : 'incomplete';
            }

            // Mettre à jour la navigation
            const navItem = document.querySelector(`[data-section="${sectionName}"]`);
            if (navItem) {
                navItem.classList.toggle('completed', completionPercentage === 100);
            }
        });
    }

    // Configuration de la validation améliorée
    setupEnhancedValidation() {
        // Validation en temps réel
        const inputs = this.form.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('blur', () => this.validateField(input));
            input.addEventListener('input', () => this.clearFieldError(input));
        });
    }

    validateField(field) {
        if (field.hasAttribute('required') && !field.value.trim()) {
            field.classList.add('error');
            this.showFieldError(field, 'Ce champ est requis');
        } else if (field.type === 'email' && field.value && !this.isValidEmail(field.value)) {
            field.classList.add('error');
            this.showFieldError(field, 'Email invalide');
        } else {
            field.classList.remove('error');
            this.clearFieldError(field);
        }
    }

    showFieldError(field, message) {
        // Supprimer l'erreur existante
        this.clearFieldError(field);

        // Créer le message d'erreur
        const errorDiv = document.createElement('div');
        errorDiv.className = 'field-error';
        errorDiv.textContent = message;
        errorDiv.style.cssText = `
            color: #f44336;
            font-size: 0.8rem;
            margin-top: 5px;
            animation: fadeIn 0.3s ease;
        `;

        // Insérer après le champ
        field.parentNode.insertBefore(errorDiv, field.nextSibling);
    }

    clearFieldError(field) {
        const errorDiv = field.parentNode.querySelector('.field-error');
        if (errorDiv) {
            errorDiv.remove();
        }
    }
}

// Styles CSS pour les animations
const styles = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    .notification {
        font-family: 'Sofia Sans Condensed', Arial, sans-serif;
    }
    
    .field-error {
        color: #f44336;
        font-size: 0.8rem;
        margin-top: 5px;
    }
    
    .completed {
        color: #4CAF50 !important;
    }
    
    .incomplete {
        color: #FF9800 !important;
    }
`;

// Ajouter les styles au DOM
const styleSheet = document.createElement('style');
styleSheet.textContent = styles;
document.head.appendChild(styleSheet);

// Initialiser le gestionnaire
let formManager;

document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Initialisation du gestionnaire de formulaire...');
    formManager = new EscortFormManager();
});

// Exposer globalement pour le debug
window.formManager = formManager;
window.FORM_CONFIG = FORM_CONFIG;

console.log('✅ Script d\'amélioration chargé'); 