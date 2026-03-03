/**
 * 📍 Availability Section
 * Handles saving and validation for availability and languages
 */

export const availabilitySection = {
    name: 'availability',
    
    getData(formData) {
        return {
            incall: formData.incall,
            outcall: formData.outcall,
            language_1: formData.language_1,
            language_1_level: formData.language_1_level,
            language_2: formData.language_2,
            language_2_level: formData.language_2_level,
            language_3: formData.language_3,
            language_3_level: formData.language_3_level
        };
    },
    
    validate(data) {
        const errors = [];
        
        // At least one availability type must be selected
        if (!data.incall && !data.outcall) {
            errors.push('Please select at least one availability type (Incall or Outcall)');
        }
        
        // At least one language must be provided
        if (!data.language_1) {
            errors.push('Please provide at least one language');
        }
        
        // If language is provided, level must be provided too
        if (data.language_1 && !data.language_1_level) {
            errors.push('Please select proficiency level for language 1');
        }
        
        if (data.language_2 && !data.language_2_level) {
            errors.push('Please select proficiency level for language 2');
        }
        
        if (data.language_3 && !data.language_3_level) {
            errors.push('Please select proficiency level for language 3');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    async save(data, csrfToken) {
        const response = await fetch('/api/unicorn/sections/availability/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify({ availability: data })
        });
        
        if (!response.ok) {
            throw new Error('Failed to save availability');
        }
        
        return await response.json();
    }
};

