/**
 * 👤 Basic Information Section
 * Handles saving and validation for basic profile info
 */

export const basicInfoSection = {
    name: 'basic_info',
    
    /**
     * Get data for this section
     */
    getData(formData) {
        return {
            escort_name: formData.escort_name,
            gender: formData.gender,
            age: formData.age,
            ethnicity: formData.ethnicity,
            nationality: formData.nationality,
            eye_color: formData.eye_color,
            bust_type: formData.bust_type,
            pubic_hair: formData.pubic_hair,
            has_tattoos: formData.has_tattoos,
            has_piercings: formData.has_piercings,
            country: formData.country,
            city: formData.city,
            about_me: formData.about_me
        };
    },
    
    /**
     * Validate section data
     */
    validate(data) {
        const errors = [];
        
        if (!data.escort_name || data.escort_name.trim().length < 3) {
            errors.push('Name must be at least 3 characters');
        }
        
        if (!data.gender) {
            errors.push('Please select a gender');
        }
        
        if (!data.age || data.age < 18 || data.age > 99) {
            errors.push('Age must be between 18 and 99');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    /**
     * Save section to server
     */
    async save(data, csrfToken) {
        const response = await fetch('/api/unicorn/sections/basic-info/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ error: 'Failed to save basic information' }));
            throw new Error(errorData.error || 'Failed to save basic information');
        }
        
        return await response.json();
    }
};

