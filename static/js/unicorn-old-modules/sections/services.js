/**
 * 🎯 Services Section
 * Handles saving and validation for services offered
 */

export const servicesSection = {
    name: 'services',
    
    getData(formData) {
        // Get all service fields (they start with 'service_')
        const services = {};
        for (const key in formData) {
            if (key.startsWith('service_')) {
                services[key] = formData[key];
            }
        }
        return services;
    },
    
    validate(data) {
        const errors = [];
        
        // Check if at least one service is selected
        const hasService = Object.values(data).some(value => value === true);
        
        if (!hasService) {
            errors.push('Please select at least one service');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    async save(data, csrfToken) {
        const response = await fetch('/api/unicorn/sections/services/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify(data)  // Send services directly at root level
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Failed to save services' }));
            throw new Error(errorData.detail || errorData.error || 'Failed to save services');
        }
        
        return await response.json();
    }
};

