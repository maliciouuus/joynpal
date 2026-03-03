/**
 * 📞 Contact Information Handler
 */
window.UnicornSections.ContactInfo = {
    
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
        
        if (data.phone && !/^\d{5,15}$/.test(data.phone.replace(/[\s-]/g, ''))) {
            errors.push('Invalid phone number format');
        }
        
        if (data.website && !data.website.match(/^https?:\/\/.+/)) {
            errors.push('Website must start with http:// or https://');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    async save(formData, csrfToken) {
        const data = this.getData(formData);
        
        const response = await fetch('/api/unicorn/sections/contact-info/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save' }));
            throw new Error(error.error || 'Failed to save contact information');
        }
        
        return await response.json();
    }
};

