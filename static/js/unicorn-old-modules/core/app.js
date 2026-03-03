// 🦄 UNICORN APP - Modular Vue Application
// Main entry point - assembles all composables and creates the Vue app

const { createApp } = Vue;

// Import state and config
import { createInitialState } from './state.js';
import { SECTIONS_CONFIG } from './config.js';

// Import composables
import { useValidation } from '../composables/useValidation.js';
import { useLocation } from '../composables/useLocation.js';
import { useMedia } from '../composables/useMedia.js';
import { useSections } from '../composables/useSections.js';
import { useSave } from '../composables/useSave.js';

// Import services
import { api } from '../services/api.js';
import { i18n } from '../services/i18n.js';

// Create and mount the Vue app
createApp({
    data() {
        return {
            ...createInitialState(),
            i18n: i18n // Make i18n available in templates
        };
    },
    
    computed: {
        /**
         * Current section index
         */
        currentSectionIndex() {
            return this.sections.findIndex(s => s.id === this.currentSection);
        },
        
        /**
         * Current section data object
         */
        currentSectionData() {
            return this.sections.find(s => s.id === this.currentSection) || {};
        },
        
        /**
         * Overall progress percentage
         */
        progressPercentage() {
            const completedSections = this.sections.filter(s => s.completed).length;
            return Math.round((completedSections / this.sections.length) * 100);
        },
        
        /**
         * Number of completed sections
         */
        completedSections() {
            return this.sections.filter(s => s.completed).length;
        },
        
        /**
         * Total number of sections
         */
        totalSections() {
            return this.sections.length;
        },
        
        /**
         * Is form valid (basic check)
         */
        isFormValid() {
            return this.formData.escort_name && this.formData.gender && this.formData.age >= 18;
        }
    },
    
    methods: {
        // Import all methods from composables
        ...useValidation(),
        ...useLocation(),
        ...useMedia(),
        ...useSections(),
        ...useSave(),
        
        /**
         * Translate a key using i18n
         * @param {string} key - Translation key
         * @param {string} fallback - Fallback text
         * @returns {string} Translated text
         */
        t(key, fallback = null) {
            return i18n.t(key, fallback);
        }
    },
    
    watch: {
        /**
         * Watch for any changes to mark as unsaved
         */
        formData: {
            handler() {
                // Only mark as changed after initial load
                if (this._isInitialLoad) return;
                this.hasUnsavedChanges = true;
                this.autoSaveStatus = ''; // Reset status
            },
            deep: true
        },
        
        /**
         * Watch city changes to load districts
         */
        'formData.location.city': {
            handler(newCity, oldCity) {
                console.log('👀 City changed from', oldCity, 'to', newCity);
                if (newCity && newCity !== oldCity && newCity !== '') {
                    console.log('👀 Loading districts for city');
                    this.onCityChange();
                } else {
                    console.log('👀 Skipping district load - city empty or unchanged');
                }
            },
            deep: true,
            immediate: false
        }
    },
    
    async mounted() {
        console.log('🦄 Unicorn app mounted!');
        
        // Load translations first
        await i18n.loadModule('unicorn');
        console.log('✅ Translations loaded for language:', i18n.currentLang);
        
        // Load countries
        await this.loadCountries();
        
        // Set default currency
        this.formData.currency = 'Roses';
        
        // Debug logging
        console.log('🔍 Initial form data keys:', Object.keys(this.formData));
        
        // Load existing profile if available
        await this.loadProfile();
        
        // Mark initial load as complete
        this._isInitialLoad = false;
        console.log('✅ Initial load complete');
        
        // ⌨️ Keyboard shortcut: Ctrl/Cmd + S = Save
        document.addEventListener('keydown', (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === 's') {
                e.preventDefault();
                console.log('⌨️ Ctrl+S pressed - Saving!');
                this.saveCurrentSection();
            }
        });
        
        // 🚪 Warn before leaving with unsaved changes
        window.addEventListener('beforeunload', (e) => {
            if (this.hasUnsavedChanges) {
                e.preventDefault();
                e.returnValue = 'You have unsaved changes. Are you sure you want to leave?';
                return e.returnValue;
            }
        });
        
        console.log('🎉 Unicorn app ready!');
    },
    
    beforeUnmount() {
        console.log('🧹 Cleaning up Unicorn app');
    }
}).mount('#unicorn-builder-container');

console.log('✅ Unicorn modular app loaded successfully!');

