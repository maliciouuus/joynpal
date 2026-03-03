/**
 * 🎯 Section Manager
 * Centralized management for all profile sections
 */

import { basicInfoSection } from './sections/basic_info.js';
import { contactInfoSection } from './sections/contact_info.js';
import { appearanceSection } from './sections/appearance.js';
import { servicesSection } from './sections/services.js';
import { pricingSection } from './sections/pricing.js';
import { availabilitySection } from './sections/availability.js';
import { creatorSection } from './sections/creator.js';

export class SectionManager {
    constructor() {
        this.sections = {
            'basic_info': basicInfoSection,
            'contact_info': contactInfoSection,
            'appearance': appearanceSection,
            'services': servicesSection,
            'pricing': pricingSection,
            'availability': availabilitySection,
            'creator': creatorSection
        };
    }
    
    /**
     * Get CSRF token from cookie
     */
    getCSRFToken() {
        const name = 'csrftoken';
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    
    /**
     * Save a specific section
     */
    async saveSection(sectionName, formData) {
        const section = this.sections[sectionName];
        
        if (!section) {
            throw new Error(`Section ${sectionName} not found`);
        }
        
        // Get section data
        const data = section.getData(formData);
        
        // Validate
        const validation = section.validate(data);
        if (!validation.valid) {
            throw new Error(validation.errors.join(', '));
        }
        
        // Save
        const csrfToken = this.getCSRFToken();
        return await section.save(data, csrfToken);
    }
    
    /**
     * Check if a section is valid
     */
    isSectionValid(sectionName, formData) {
        const section = this.sections[sectionName];
        
        if (!section) {
            return false;
        }
        
        const data = section.getData(formData);
        const validation = section.validate(data);
        
        return validation.valid;
    }
    
    /**
     * Get all sections
     */
    getAllSections() {
        return Object.keys(this.sections);
    }
}

