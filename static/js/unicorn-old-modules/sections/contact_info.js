/**
 * 📞 Contact Information Section
 * Handles saving and validation for contact details
 */

export const contactInfoSection = {
    name: 'contact_info',
    
    getData(formData) {
        return {
            country_code: formData.contact_info.country_code,
            phone: formData.contact_info.phone,
            whatsapp: formData.contact_info.whatsapp,
            whatsapp_id: formData.contact_info.whatsapp_id,
            viber: formData.contact_info.viber,
            telegram: formData.contact_info.telegram,
            telegram_id: formData.contact_info.telegram_id,
            line: formData.contact_info.line,
            line_id: formData.contact_info.line_id,
            wechat: formData.contact_info.wechat,
            wechat_id: formData.contact_info.wechat_id,
            snapchat: formData.contact_info.snapchat,
            snapchat_id: formData.contact_info.snapchat_id,
            website: formData.contact_info.website
        };
    },
    
    validate(data) {
        const errors = [];
        
        // At least one contact method should be provided
        const hasContact = data.phone || data.whatsapp || data.telegram || 
                          data.viber || data.line || data.wechat || data.snapchat;
        
        if (!hasContact) {
            errors.push('Please provide at least one contact method');
        }
        
        // Validate phone format if provided
        if (data.phone && !/^\d{5,15}$/.test(data.phone.replace(/[\s-]/g, ''))) {
            errors.push('Invalid phone number format');
        }
        
        // Validate website URL if provided
        if (data.website && !data.website.match(/^https?:\/\/.+/)) {
            errors.push('Website must be a valid URL starting with http:// or https://');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    async save(data, csrfToken) {
        const response = await fetch('/api/unicorn/sections/contact-info/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify(data)  // Send directly
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Failed to save contact information' }));
            throw new Error(errorData.detail || errorData.error || 'Failed to save contact information');
        }
        
        return await response.json();
    }
};

