/**
 * 🚀 INTELLIGENT AUTO-SAVE SYSTEM FOR PROFILE BUILDER
 * Inspired by Tesla's seamless user experience
 */

class ProfileBuilderAutoSave {
    constructor() {
        this.debounceTimer = null;
        this.saveTimeout = 2000; // 2 seconds
        this.isSaving = false;
        this.hasUnsavedChanges = false;
        this.autoSaveEnabled = true;
        
        this.init();
    }

    init() {
        console.log('🚀 Profile Builder Auto-Save initialized');
        this.setupEventListeners();
        this.setupVisibilityChangeListener();
        this.setupBeforeUnloadListener();
        this.showAutoSaveIndicator();
    }

    setupEventListeners() {
        // Listen for form changes
        document.addEventListener('input', (e) => {
            if (this.isFormField(e.target)) {
                this.handleFieldChange(e.target);
            }
        });

        document.addEventListener('change', (e) => {
            if (this.isFormField(e.target)) {
                this.handleFieldChange(e.target);
            }
        });

        // Listen for focus events to show field hints
        document.addEventListener('focus', (e) => {
            if (this.isFormField(e.target)) {
                this.showFieldHint(e.target);
            }
        }, true);

        document.addEventListener('blur', (e) => {
            if (this.isFormField(e.target)) {
                this.hideFieldHint(e.target);
            }
        }, true);
    }

    setupVisibilityChangeListener() {
        // Auto-save when user switches tabs or minimizes window
        document.addEventListener('visibilitychange', () => {
            if (document.hidden && this.hasUnsavedChanges) {
                this.saveNow();
            }
        });
    }

    setupBeforeUnloadListener() {
        // Warn user about unsaved changes
        window.addEventListener('beforeunload', (e) => {
            if (this.hasUnsavedChanges) {
                const message = 'You have unsaved changes. Are you sure you want to leave?';
                e.returnValue = message;
                return message;
            }
        });
    }

    isFormField(element) {
        const formFieldSelectors = [
            'input', 'select', 'textarea', 
            '.modern-input', '.modern-select', '.modern-textarea'
        ];
        
        return formFieldSelectors.some(selector => 
            element.matches && element.matches(selector)
        );
    }

    handleFieldChange(field) {
        this.hasUnsavedChanges = true;
        this.updateAutoSaveIndicator('typing');
        
        // Clear existing timer
        if (this.debounceTimer) {
            clearTimeout(this.debounceTimer);
        }

        // Set new timer
        this.debounceTimer = setTimeout(() => {
            this.saveNow();
        }, this.saveTimeout);
    }

    async saveNow() {
        if (this.isSaving || !this.hasUnsavedChanges) {
            return;
        }

        this.isSaving = true;
        this.updateAutoSaveIndicator('saving');

        try {
            const form = document.querySelector('.modern-form');
            if (!form) {
                throw new Error('Form not found');
            }

            const formData = new FormData(form);
            const currentUrl = window.location.pathname;

            const response = await fetch(currentUrl, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
                }
            });

            const data = await response.json();

            if (data.success) {
                this.hasUnsavedChanges = false;
                this.updateAutoSaveIndicator('saved');
                this.showSuccessMessage('Changes saved automatically');
            } else {
                throw new Error(data.message || 'Save failed');
            }

        } catch (error) {
            console.error('Auto-save failed:', error);
            this.updateAutoSaveIndicator('error');
            this.showErrorMessage('Auto-save failed: ' + error.message);
        } finally {
            this.isSaving = false;
        }
    }

    updateAutoSaveIndicator(status) {
        let indicator = document.getElementById('auto-save-indicator');
        
        if (!indicator) {
            indicator = this.createAutoSaveIndicator();
        }

        const statusConfig = {
            typing: {
                text: 'Typing...',
                icon: '✏️',
                color: '#FFA500',
                animation: 'pulse'
            },
            saving: {
                text: 'Saving...',
                icon: '💾',
                color: '#2196F3',
                animation: 'spin'
            },
            saved: {
                text: 'Saved',
                icon: '✅',
                color: '#4CAF50',
                animation: 'fade'
            },
            error: {
                text: 'Error',
                icon: '❌',
                color: '#F44336',
                animation: 'shake'
            }
        };

        const config = statusConfig[status];
        if (!config) return;

        indicator.innerHTML = `
            <span class="auto-save-icon ${config.animation}">${config.icon}</span>
            <span class="auto-save-text">${config.text}</span>
        `;
        
        indicator.style.color = config.color;
        indicator.classList.add('active');
        
        if (status === 'saved') {
            setTimeout(() => {
                indicator.classList.remove('active');
            }, 2000);
        }
    }

    createAutoSaveIndicator() {
        const indicator = document.createElement('div');
        indicator.id = 'auto-save-indicator';
        indicator.className = 'auto-save-indicator';
        indicator.innerHTML = `
            <span class="auto-save-icon">💾</span>
            <span class="auto-save-text">Ready</span>
        `;
        
        // Add styles
        const style = document.createElement('style');
        style.textContent = `
            .auto-save-indicator {
                position: fixed;
                top: 20px;
                right: 20px;
                background: rgba(0, 0, 0, 0.8);
                color: #fff;
                padding: 0.75rem 1rem;
                border-radius: 25px;
                font-size: 0.9rem;
                font-weight: 600;
                display: flex;
                align-items: center;
                gap: 0.5rem;
                backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.1);
                opacity: 0;
                transform: translateX(100px);
                transition: all 0.3s ease;
                z-index: 1000;
            }
            
            .auto-save-indicator.active {
                opacity: 1;
                transform: translateX(0);
            }
            
            .auto-save-icon {
                font-size: 1rem;
            }
            
            .auto-save-icon.pulse {
                animation: pulse 1s infinite;
            }
            
            .auto-save-icon.spin {
                animation: spin 1s linear infinite;
            }
            
            .auto-save-icon.fade {
                animation: fadeInOut 2s ease-in-out;
            }
            
            .auto-save-icon.shake {
                animation: shake 0.5s ease-in-out;
            }
            
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.5; }
            }
            
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            
            @keyframes fadeInOut {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.7; }
            }
            
            @keyframes shake {
                0%, 100% { transform: translateX(0); }
                25% { transform: translateX(-5px); }
                75% { transform: translateX(5px); }
            }
        `;
        
        document.head.appendChild(style);
        document.body.appendChild(indicator);
        
        return indicator;
    }

    showAutoSaveIndicator() {
        this.updateAutoSaveIndicator('saved');
    }

    showFieldHint(field) {
        // Add intelligent hints based on field type
        const hint = this.generateFieldHint(field);
        if (hint) {
            this.displayFieldHint(field, hint);
        }
    }

    generateFieldHint(field) {
        const fieldName = field.name || field.id;
        const fieldType = field.type;
        
        const hints = {
            'escort_name_en': 'Choose a memorable stage name',
            'age': 'Must be 18 or older',
            'phone_number': 'Include country code',
            'website': 'Must include our banner',
            'about_me_en': 'Describe your personality and services'
        };

        return hints[fieldName] || null;
    }

    displayFieldHint(field, hint) {
        // Remove existing hint
        const existingHint = field.parentNode.querySelector('.field-hint');
        if (existingHint) {
            existingHint.remove();
        }

        // Create new hint
        const hintElement = document.createElement('div');
        hintElement.className = 'field-hint';
        hintElement.textContent = hint;
        hintElement.style.cssText = `
            position: absolute;
            top: 100%;
            left: 0;
            right: 0;
            background: rgba(254, 148, 211, 0.9);
            color: white;
            padding: 0.5rem 0.75rem;
            border-radius: 8px;
            font-size: 0.85rem;
            z-index: 1000;
            margin-top: 0.25rem;
            animation: slideDown 0.3s ease;
        `;

        field.parentNode.style.position = 'relative';
        field.parentNode.appendChild(hintElement);

        // Auto-remove after 3 seconds
        setTimeout(() => {
            if (hintElement.parentNode) {
                hintElement.style.animation = 'slideUp 0.3s ease';
                setTimeout(() => {
                    hintElement.remove();
                }, 300);
            }
        }, 3000);
    }

    hideFieldHint(field) {
        const hint = field.parentNode.querySelector('.field-hint');
        if (hint) {
            hint.style.animation = 'slideUp 0.3s ease';
            setTimeout(() => {
                hint.remove();
            }, 300);
        }
    }

    showSuccessMessage(message) {
        this.showToast(message, 'success');
    }

    showErrorMessage(message) {
        this.showToast(message, 'error');
    }

    showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.textContent = message;
        
        const colors = {
            success: '#4CAF50',
            error: '#F44336',
            info: '#2196F3'
        };

        toast.style.cssText = `
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: ${colors[type]};
            color: white;
            padding: 1rem 1.5rem;
            border-radius: 12px;
            font-weight: 600;
            z-index: 1001;
            animation: slideInRight 0.3s ease;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2);
        `;

        document.body.appendChild(toast);

        setTimeout(() => {
            toast.style.animation = 'slideOutRight 0.3s ease';
            setTimeout(() => {
                toast.remove();
            }, 300);
        }, 3000);
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    new ProfileBuilderAutoSave();
});

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideDown {
        from {
            opacity: 0;
            transform: translateY(-10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideUp {
        from {
            opacity: 1;
            transform: translateY(0);
        }
        to {
            opacity: 0;
            transform: translateY(-10px);
        }
    }
    
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(100px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes slideOutRight {
        from {
            opacity: 1;
            transform: translateX(0);
        }
        to {
            opacity: 0;
            transform: translateX(100px);
        }
    }
`;
document.head.appendChild(style);


