/**
 * 📍 AVAILABILITY SECTION - Complete Module
 * 
 * Connected to:
 * - Model: main/models/unicorn/availability.py (UnicornAvailability)
 * - Form: main/forms/unicorn/availability.py (UnicornAvailabilityForm)
 * - Template: templates/unicorn/sections/availability.html
 * - API: main/views/unicorn_sections_api.py -> save_availability()
 */

window.UnicornSections.Availability = {
    
    getData(formData) {
        return {
            incall: formData.incall || false,
            outcall: formData.outcall || false,
            language_1: formData.language_1 || '',
            language_1_level: formData.language_1_level || '',
            language_2: formData.language_2 || '',
            language_2_level: formData.language_2_level || '',
            language_3: formData.language_3 || '',
            language_3_level: formData.language_3_level || '',
        };
    },
    
    validate(data) {
        const errors = [];
        
        if (!data.incall && !data.outcall) {
            errors.push('Please select at least Incall or Outcall');
        }
        
        if (!data.language_1) {
            errors.push('Please provide at least one language');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    async save(formData, csrfToken) {
        const data = this.getData(formData);
        
        console.log('💾 Saving availability:', data);
        
        const response = await fetch('/api/unicorn/sections/availability/', {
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
            throw new Error(error.error || 'Failed to save availability');
        }
        
        const result = await response.json();
        console.log('✅ Availability saved:', result);
        return result;
    }
};

console.log('✅ Availability handler loaded');

