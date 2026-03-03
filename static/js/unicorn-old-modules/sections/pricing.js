/**
 * 💰 Pricing Section
 * Handles saving and validation for rates
 */

export const pricingSection = {
    name: 'pricing',
    
    getData(formData) {
        return {
            // Service Types
            service_type_incall: formData.service_type_incall || false,
            service_type_outcall: formData.service_type_outcall || false,
            
            // Currency
            currency: formData.currency || 'Roses',
            
            // Incall Rates
            incall_30min: formData.incall_30min,
            incall_1hour: formData.incall_1hour,
            incall_2hours: formData.incall_2hours,
            incall_3hours: formData.incall_3hours,
            incall_6hours: formData.incall_6hours,
            incall_12hours: formData.incall_12hours,
            incall_24hours: formData.incall_24hours,
            
            // Outcall Rates
            outcall_30min: formData.outcall_30min,
            outcall_1hour: formData.outcall_1hour,
            outcall_2hours: formData.outcall_2hours,
            outcall_3hours: formData.outcall_3hours,
            outcall_6hours: formData.outcall_6hours,
            outcall_12hours: formData.outcall_12hours,
            outcall_24hours: formData.outcall_24hours
        };
    },
    
    validate(data) {
        const errors = [];
        
        // Check if at least one rate is provided
        const hasRate = Object.keys(data).some(key => 
            key !== 'currency' && data[key] && parseFloat(data[key]) > 0
        );
        
        if (!hasRate) {
            errors.push('Please provide at least one rate');
        }
        
        // Validate that rates are positive numbers
        for (const key in data) {
            if (key !== 'currency' && data[key]) {
                const value = parseFloat(data[key]);
                if (isNaN(value) || value < 0) {
                    errors.push(`Invalid rate for ${key.replace(/_/g, ' ')}`);
                }
            }
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    async save(data, csrfToken) {
        console.log('💰 Saving pricing data:', data);
        const response = await fetch('/api/unicorn/sections/pricing/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            console.error('❌ Failed to save pricing:', errorData);
            throw new Error('Failed to save pricing');
        }
        
        const result = await response.json();
        console.log('✅ Pricing saved:', result);
        return result;
    }
};

