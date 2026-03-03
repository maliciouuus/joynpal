/**
 * 🎯 Services Handler
 */
window.UnicornSections.Services = {
    
    getData(formData) {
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
        
        const hasService = Object.values(data).some(value => value === true);
        
        if (!hasService) {
            errors.push('Please select at least one service');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    async save(formData, csrfToken) {
        const data = this.getData(formData);
        
        const response = await fetch('/api/unicorn/sections/services/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save' }));
            throw new Error(error.error || 'Failed to save services');
        }
        
        return await response.json();
    }
};

