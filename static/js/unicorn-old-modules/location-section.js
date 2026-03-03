/**
 * 📍 LOCATION SECTION - Complete Module
 * 
 * Connected to:
 * - Model: main/models/unicorn/location.py (UnicornLocation)
 * - Template: templates/unicorn/sections/location.html
 * - API: main/views/unicorn_sections_api.py -> save_location()
 */

window.UnicornSections.Location = {
    
    getData(formData) {
        return {
            country: formData.location?.country || 'Israel',
            city: formData.location?.city || '',
            district_1: formData.location?.district_1 || '',
            district_2: formData.location?.district_2 || ''
        };
    },
    
    validate(data) {
        const errors = [];
        
        if (!data.city) {
            errors.push('City is required');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    async save(formData, csrfToken) {
        const data = this.getData(formData);
        
        console.log('📍 Saving location:', data);
        console.log('📍 FormData.location:', formData.location);
        console.log('📍 SelectedDistricts:', formData.selectedDistricts);
        
        // Debug: Check if we have the right data
        if (!data.country) {
            console.warn('⚠️ No country selected');
        }
        if (!data.city) {
            console.warn('⚠️ No city selected');
        }
        
        const response = await fetch('/api/unicorn/sections/location/', {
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
            throw new Error(error.error || 'Failed to save location');
        }
        
        const result = await response.json();
        console.log('✅ Location saved:', result);
        return result;
    }
};

console.log('✅ Location handler loaded');
