/**
 * 🌍 SYSTÈME DE TRADUCTION ENTERPRISE - CÔTÉ CLIENT
 * Pour startup 10M$ - Gestion intelligente des langues
 */

class EnterpriseTranslationSystem {
    constructor() {
        this.currentLanguage = this.detectCurrentLanguage();
        this.translations = {};
        this.cache = new Map();
        this.performanceMetrics = {
            requests: 0,
            cacheHits: 0,
            avgResponseTime: 0
        };
        
        this.init();
    }
    
    init() {
        // Charger les traductions initiales
        this.loadTranslations();
        
        // Écouter les changements de langue
        this.setupLanguageListeners();
        
        // Optimiser les performances
        this.optimizePerformance();
    }
    
    detectCurrentLanguage() {
        // 1. Détection depuis l'URL
        const pathLang = this.getLanguageFromPath();
        if (pathLang) return pathLang;
        
        // 2. Détection depuis les cookies
        const cookieLang = this.getCookie('django_language');
        if (cookieLang) return cookieLang;
        
        // 3. Détection depuis sessionStorage
        const sessionLang = sessionStorage.getItem('preferred_language');
        if (sessionLang) return sessionLang;
        
        // 4. Détection depuis le navigateur
        const browserLang = navigator.language.split('-')[0];
        const supportedLangs = ['en', 'fr', 'es', 'de', 'it', 'ru', 'he'];
        if (supportedLangs.includes(browserLang)) return browserLang;
        
        // 5. Fallback vers anglais
        return 'en';
    }
    
    getLanguageFromPath() {
        const path = window.location.pathname;
        const match = path.match(/^\/([a-z]{2})(?:\/|$)/);
        return match ? match[1] : null;
    }
    
    loadTranslations() {
        // Charger les traductions depuis le serveur
        const script = document.querySelector('script[data-translations]');
        if (script) {
            try {
                this.translations = JSON.parse(script.textContent);
            } catch (e) {
                console.warn('Erreur chargement traductions:', e);
            }
        }
    }
    
    setupLanguageListeners() {
        // Écouter les clics sur les sélecteurs de langue
        document.addEventListener('click', (e) => {
            if (e.target.closest('.lang-option')) {
                e.preventDefault();
                const langCode = e.target.closest('.lang-option').dataset.lang;
                if (langCode) {
                    this.changeLanguage(langCode);
                }
            }
        });
        
        // Écouter les changements d'URL (pour SPA)
        window.addEventListener('popstate', () => {
            const newLang = this.getLanguageFromPath();
            if (newLang && newLang !== this.currentLanguage) {
                this.currentLanguage = newLang;
                this.updatePageLanguage();
            }
        });
    }
    
    changeLanguage(langCode) {
        const startTime = performance.now();
        
        // Sauvegarder la préférence
        this.setCookie('django_language', langCode, 365);
        sessionStorage.setItem('preferred_language', langCode);
        
        // Mettre à jour l'interface immédiatement
        this.currentLanguage = langCode;
        this.updatePageLanguage();
        
        // Rediriger vers la nouvelle URL
        this.redirectToLanguage(langCode);
        
        // Métriques de performance
        const responseTime = performance.now() - startTime;
        this.updatePerformanceMetrics(responseTime);
    }
    
    updatePageLanguage() {
        // Mettre à jour l'attribut lang du document
        document.documentElement.lang = this.currentLanguage;
        
        // Mettre à jour les sélecteurs de langue visuellement
        this.updateLanguageSelectors();
        
        // Traduire les éléments dynamiques
        this.translateDynamicElements();
    }
    
    updateLanguageSelectors() {
        // Mettre à jour les drapeaux et textes des sélecteurs
        const currentLang = this.currentLanguage;
        const langSelectors = document.querySelectorAll('.lang-trigger');
        
        langSelectors.forEach(selector => {
            const flag = selector.querySelector('img');
            const text = selector.querySelector('span');
            
            if (flag && text) {
                const langData = this.getLanguageData(currentLang);
                if (langData) {
                    flag.src = langData.flag;
                    flag.alt = langData.code.toUpperCase();
                    text.textContent = langData.name;
                }
            }
        });
    }
    
    getLanguageData(langCode) {
        const languages = {
            'en': { name: 'English', flag: '/static/images/flags/united-kingdom.png', code: 'en' },
            'fr': { name: 'Français', flag: '/static/images/flags/france.png', code: 'fr' },
            'es': { name: 'Español', flag: '/static/images/flags/spain.png', code: 'es' },
            'de': { name: 'Deutsch', flag: '/static/images/flags/germany.png', code: 'de' },
            'it': { name: 'Italiano', flag: '/static/images/flags/italy.png', code: 'it' },
            'ru': { name: 'Русский', flag: '/static/images/flags/russia.png', code: 'ru' },
            'he': { name: 'עברית', flag: '/static/images/flags/israel.png', code: 'he' }
        };
        return languages[langCode];
    }
    
    translateDynamicElements() {
        // Traduire les éléments qui ne sont pas dans les templates
        const elements = document.querySelectorAll('[data-translate]');
        elements.forEach(element => {
            const key = element.dataset.translate;
            const translation = this.getTranslation(key);
            if (translation) {
                element.textContent = translation;
            }
        });
    }
    
    getTranslation(key, fallback = '') {
        // Cache intelligent
        const cacheKey = `${this.currentLanguage}:${key}`;
        if (this.cache.has(cacheKey)) {
            this.performanceMetrics.cacheHits++;
            return this.cache.get(cacheKey);
        }
        
        // Rechercher dans les traductions
        let translation = this.translations[key] || fallback || key;
        
        // Mettre en cache
        this.cache.set(cacheKey, translation);
        this.performanceMetrics.requests++;
        
        return translation;
    }
    
    redirectToLanguage(langCode) {
        const currentPath = window.location.pathname;
        const currentSearch = window.location.search;
        
        // Nettoyer le chemin actuel
        let newPath = this.cleanPathFromLanguage(currentPath);
        
        // Ajouter le nouveau préfixe de langue
        if (langCode === 'en') {
            // Pour l'anglais, pas de préfixe
            window.location.href = newPath + currentSearch;
        } else {
            // Pour les autres langues, ajouter le préfixe
            window.location.href = `/${langCode}${newPath}${currentSearch}`;
        }
    }
    
    cleanPathFromLanguage(path) {
        const langPrefixes = ['en', 'fr', 'es', 'de', 'it', 'ru', 'he'];
        
        for (const prefix of langPrefixes) {
            if (path.startsWith(`/${prefix}/`)) {
                return path.substring(3);
            } else if (path === `/${prefix}`) {
                return '/';
            }
        }
        
        return path;
    }
    
    optimizePerformance() {
        // Pré-charger les traductions des langues populaires
        const popularLangs = ['en', 'fr', 'es', 'ru'];
        popularLangs.forEach(lang => {
            if (lang !== this.currentLanguage) {
                this.preloadLanguage(lang);
            }
        });
        
        // Optimiser le cache
        this.setupCacheOptimization();
    }
    
    preloadLanguage(langCode) {
        // Pré-charger les traductions d'une langue
        fetch(`/api/translations/${langCode}/`)
            .then(response => response.json())
            .then(translations => {
                // Mettre en cache
                Object.keys(translations).forEach(key => {
                    this.cache.set(`${langCode}:${key}`, translations[key]);
                });
            })
            .catch(error => {
                console.warn(`Erreur pré-chargement ${langCode}:`, error);
            });
    }
    
    setupCacheOptimization() {
        // Nettoyer le cache périodiquement
        setInterval(() => {
            if (this.cache.size > 1000) {
                // Garder seulement les 500 entrées les plus récentes
                const entries = Array.from(this.cache.entries());
                this.cache.clear();
                entries.slice(-500).forEach(([key, value]) => {
                    this.cache.set(key, value);
                });
            }
        }, 300000); // Toutes les 5 minutes
    }
    
    updatePerformanceMetrics(responseTime) {
        const total = this.performanceMetrics.requests;
        const currentAvg = this.performanceMetrics.avgResponseTime;
        this.performanceMetrics.avgResponseTime = ((currentAvg * total) + responseTime) / (total + 1);
    }
    
    getPerformanceMetrics() {
        const cacheHitRate = (this.performanceMetrics.cacheHits / Math.max(this.performanceMetrics.requests, 1)) * 100;
        return {
            ...this.performanceMetrics,
            cacheHitRate: cacheHitRate.toFixed(1) + '%'
        };
    }
    
    // Utilitaires pour les cookies
    setCookie(name, value, days) {
        let expires = "";
        if (days) {
            const date = new Date();
            date.setTime(date.getTime() + (days * 24 * 60 * 60 * 1000));
            expires = "; expires=" + date.toUTCString();
        }
        document.cookie = name + "=" + (value || "") + expires + "; path=/; SameSite=Lax";
    }
    
    getCookie(name) {
        const nameEQ = name + "=";
        const ca = document.cookie.split(';');
        for (let i = 0; i < ca.length; i++) {
            let c = ca[i];
            while (c.charAt(0) === ' ') c = c.substring(1, c.length);
            if (c.indexOf(nameEQ) === 0) return c.substring(nameEQ.length, c.length);
        }
        return null;
    }
}

// Fonction globale pour compatibilité
function changeLanguage(langCode) {
    if (window.enterpriseTranslation) {
        window.enterpriseTranslation.changeLanguage(langCode);
    }
}

// Fonction de traduction globale
function t(key, fallback = '') {
    if (window.enterpriseTranslation) {
        return window.enterpriseTranslation.getTranslation(key, fallback);
    }
    return fallback || key;
}

// Initialiser le système au chargement de la page
document.addEventListener('DOMContentLoaded', function() {
    window.enterpriseTranslation = new EnterpriseTranslationSystem();
    
    // Exposer les métriques pour debugging
    if (window.location.search.includes('debug=translations')) {
        setInterval(() => {
            const metrics = window.enterpriseTranslation.getPerformanceMetrics();
            console.log('🌍 Translation Metrics:', metrics);
        }, 10000);
    }
});

// Export pour modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = EnterpriseTranslationSystem;
}
