// 🦄 UNICORN COMPATIBILITY LAYER
// Provides backward compatibility for window.UnicornSections
// This file bridges the gap between old template code and new modular system

import { getCSRFToken } from './services/helpers.js';
import { api } from './services/api.js';

/**
 * Legacy window.UnicornSections for backward compatibility
 * Maps old section names to new API calls
 */
window.UnicornSections = {
    /**
     * Get CSRF token (legacy method)
     * @returns {string} CSRF token
     */
    getCSRFToken() {
        return getCSRFToken();
    },
    
    /**
     * Save section (legacy method)
     * @param {string} sectionName - Section name
     * @param {Object} formData - Form data
     * @returns {Promise<Object>} Save result
     */
    async saveSection(sectionName, formData) {
        // Direct pass-through - api.js handles mapping
        console.log(`🔄 Compat: saveSection("${sectionName}")`);
        
        try {
            return await api.saveSection(sectionName, formData);
        } catch (error) {
            console.error('❌ Compat saveSection error:', error);
            throw error;
        }
    }
};

console.log('✅ Unicorn compatibility layer loaded');

