/**
 * 💰 PRICING SECTION - Complete Module
 * 
 * Connected to:
 * - Model: main/models/unicorn/pricing.py (UnicornPricing)
 * - Form: main/forms/unicorn/pricing.py (UnicornPricingForm)
 * - Template: templates/unicorn/sections/pricing.html
 * - API: main/views/unicorn_sections_api.py -> save_pricing()
 */

window.UnicornSections.Pricing = {
    
    getData(formData) {
        return {
            // Service Types
            service_type_incall: formData.service_type_incall || false,
            service_type_outcall: formData.service_type_outcall || false,
            
            // Currency
            currency: formData.currency || 'Roses',
            
            // Incall Rates
            incall_30min: formData.incall_30min || null,
            incall_1hour: formData.incall_1hour || null,
            incall_2hours: formData.incall_2hours || null,
            incall_3hours: formData.incall_3hours || null,
            incall_6hours: formData.incall_6hours || null,
            incall_12hours: formData.incall_12hours || null,
            incall_24hours: formData.incall_24hours || null,
            
            // Outcall Rates
            outcall_30min: formData.outcall_30min || null,
            outcall_1hour: formData.outcall_1hour || null,
            outcall_2hours: formData.outcall_2hours || null,
            outcall_3hours: formData.outcall_3hours || null,
            outcall_6hours: formData.outcall_6hours || null,
            outcall_12hours: formData.outcall_12hours || null,
            outcall_24hours: formData.outcall_24hours || null,
        };
    },
    
    validate(data) {
        const errors = [];
        
        const hasRate = Object.keys(data).some(key => 
            key !== 'currency' && data[key] && parseFloat(data[key]) > 0
        );
        
        if (!hasRate) {
            errors.push('Please provide at least one rate');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    async save(formData, csrfToken) {
        const data = this.getData(formData);
        
        console.log('💾 Saving pricing:', data);
        
        const response = await fetch('/api/unicorn/sections/pricing/', {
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
            throw new Error(error.error || 'Failed to save pricing');
        }
        
        const result = await response.json();
        console.log('✅ Pricing saved:', result);
        return result;
    }
};

console.log('✅ Pricing handler loaded');

