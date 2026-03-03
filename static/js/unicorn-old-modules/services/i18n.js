// 🦄 UNICORN I18N - Internationalization Service
// Connects to Django's modular translation system (tm)

/**
 * I18N Service - Handles translations for Vue.js
 */
class I18NService {
    constructor() {
        this.currentLang = 'en';
        this.translations = {};
        this.modules = [];
        this.fallbackLang = 'en';
    }
    
    /**
     * Initialize i18n with current language from DOM
     */
    init() {
        // Detect language from HTML lang attribute
        const htmlLang = document.documentElement.lang || 'en';
        this.currentLang = this.normalizeLangCode(htmlLang);
        
        // Detect from URL path
        const pathLang = window.location.pathname.split('/')[1];
        if (pathLang && pathLang.length === 2) {
            this.currentLang = this.normalizeLangCode(pathLang);
        }
        
        console.log(`🌍 I18N initialized with language: ${this.currentLang}`);
    }
    
    /**
     * Normalize language code (en-US → en, he-IL → he)
     */
    normalizeLangCode(lang) {
        if (!lang) return 'en';
        return lang.split('-')[0].toLowerCase();
    }
    
    /**
     * Load translation module
     * @param {string} modulePath - e.g., 'components/unicorn_form'
     */
    async loadModule(modulePath) {
        if (this.modules.includes(modulePath)) {
            console.log(`✅ Module already loaded: ${modulePath}`);
            return;
        }
        
        try {
            const response = await fetch(`/translations/components/${modulePath}/${this.currentLang}.json`);
            
            if (!response.ok) {
                console.warn(`⚠️ Translation not found for ${modulePath} in ${this.currentLang}, using fallback`);
                
                // Try fallback language
                if (this.currentLang !== this.fallbackLang) {
                    const fallbackResponse = await fetch(`/translations/components/${modulePath}/${this.fallbackLang}.json`);
                    if (fallbackResponse.ok) {
                        const data = await fallbackResponse.json();
                        Object.assign(this.translations, data);
                        console.log(`✅ Loaded fallback translations for ${modulePath}`);
                    }
                }
                return;
            }
            
            const data = await response.json();
            Object.assign(this.translations, data);
            this.modules.push(modulePath);
            
            console.log(`✅ Loaded ${Object.keys(data).length} translations from ${modulePath}`);
        } catch (error) {
            console.error(`❌ Failed to load translations for ${modulePath}:`, error);
        }
    }
    
    /**
     * Load multiple modules at once
     * @param {Array<string>} modulePaths - Array of module paths
     */
    async loadModules(modulePaths) {
        const promises = modulePaths.map(path => this.loadModule(path));
        await Promise.all(promises);
    }
    
    /**
     * Translate a key
     * @param {string} key - Translation key
     * @param {string} fallback - Fallback text if not found
     * @returns {string} Translated text
     */
    t(key, fallback = null) {
        const translation = this.translations[key];
        
        if (translation) {
            return translation;
        }
        
        // Log missing translations
        console.warn(`⚠️ Missing translation: "${key}" for language: ${this.currentLang}`);
        
        return fallback || key;
    }
    
    /**
     * Get current language
     * @returns {string} Current language code
     */
    getLang() {
        return this.currentLang;
    }
    
    /**
     * Set language (and reload translations)
     * @param {string} lang - Language code
     */
    async setLang(lang) {
        const normalizedLang = this.normalizeLangCode(lang);
        
        if (normalizedLang === this.currentLang) {
            return;
        }
        
        this.currentLang = normalizedLang;
        this.translations = {};
        this.modules = [];
        
        console.log(`🌍 Language changed to: ${this.currentLang}`);
        
        // Reload all previously loaded modules
        // Note: caller should reload modules after lang change
    }
}

// Export singleton instance
export const i18n = new I18NService();

// Auto-initialize
i18n.init();

export default I18NService;

