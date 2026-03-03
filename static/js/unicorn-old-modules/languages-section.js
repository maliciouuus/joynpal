/**
 * 🗣️ LANGUAGES SECTION - Complete Module
 * 
 * Connected to:
 * - Model: main/models/unicorn/languages.py (UnicornLanguages)
 * - Template: templates/unicorn/sections/languages.html
 * - API: main/views/unicorn_sections_api.py -> save_languages()
 */

window.UnicornSections.Languages = {
    
    getData(formData) {
        return {
            language_1: formData.languages?.language_1 || '',
            language_1_level: formData.languages?.language_1_level || '',
            language_2: formData.languages?.language_2 || '',
            language_2_level: formData.languages?.language_2_level || ''
        };
    },
    
    validate(data) {
        const errors = [];
        
        // At least one language should be selected
        if (!data.language_1 && !data.language_2) {
            errors.push('Please select at least one language');
        }
        
        // If language is selected, level should also be selected
        if (data.language_1 && !data.language_1_level) {
            errors.push('Please select proficiency level for primary language');
        }
        
        if (data.language_2 && !data.language_2_level) {
            errors.push('Please select proficiency level for secondary language');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    async save(formData, csrfToken) {
        const data = this.getData(formData);
        
        console.log('🗣️ Saving languages:', data);
        
        const response = await fetch('/api/unicorn/sections/languages/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save' }));
            console.error('❌ Save failed:', error);
            throw new Error(error.error || 'Failed to save languages');
        }
        
        const result = await response.json();
        console.log('✅ Languages saved:', result);
        return result;
    }
};

console.log('✅ Languages handler loaded');
