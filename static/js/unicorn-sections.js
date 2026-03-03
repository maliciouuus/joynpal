/**
 * 🎯 Unicorn Sections - Non-module version
 * Section handlers without ES6 modules for compatibility
 */

// Section handlers object
window.UnicornSections = {
    
    // Get CSRF token from cookie or hidden input
    getCSRFToken() {
        // Try to get from cookie first
        const name = 'csrftoken';
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        
        // If not found in cookie, try to get from hidden input
        if (!cookieValue) {
            const csrfInput = document.querySelector('[name=csrfmiddlewaretoken]');
            if (csrfInput) {
                cookieValue = csrfInput.value;
            }
        }
        
        return cookieValue;
    },
    
    // Save section
    async saveSection(sectionName, formData) {
        const handlers = {
            'basic': () => this.saveBasicInfo(formData),
            'basic_info': () => this.saveBasicInfo(formData),
            'contact': () => this.saveContactInfo(formData),
            'contact_info': () => this.saveContactInfo(formData),
            'appearance': () => this.saveAppearance(formData),
            'services': () => this.saveServices(formData),
            'pricing': () => this.savePricing(formData),
            'location': () => this.saveLocation(formData),
            'availability': () => this.saveAvailability(formData),
            'languages': () => this.saveLanguages(formData),
            'creator': () => this.saveCreator(formData),
        };
        
        const handler = handlers[sectionName];
        if (!handler) {
            throw new Error(`Unknown section: ${sectionName}`);
        }
        
        return await handler();
    },
    
    // Basic Info
    async saveBasicInfo(formData) {
        const data = {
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
        
        const response = await fetch('/api/unicorn/sections/basic-info/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save' }));
            throw new Error(error.error || 'Failed to save basic info');
        }
        
        return await response.json();
    },
    
    // Contact Info
    async saveContactInfo(formData) {
        const data = {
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
        
        const response = await fetch('/api/unicorn/sections/contact-info/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save' }));
            throw new Error(error.error || 'Failed to save contact info');
        }
        
        return await response.json();
    },
    
    // Appearance
    async saveAppearance(formData) {
        const data = {
            height: formData.height,
            weight: formData.weight,
            bust_size: formData.bust_size,
            hair_color: formData.hair_color,
            hair_length: formData.hair_length,
            build: formData.build,
            smoker: formData.smoker,
            drinking: formData.drinking
        };
        
        const response = await fetch('/api/unicorn/sections/appearance/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save' }));
            throw new Error(error.error || 'Failed to save appearance');
        }
        
        return await response.json();
    },
    
    // Services
    async saveServices(formData) {
        const data = {};
        for (const key in formData) {
            if (key.startsWith('service_')) {
                data[key] = formData[key];
            }
        }
        
        const response = await fetch('/api/unicorn/sections/services/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save' }));
            throw new Error(error.error || 'Failed to save services');
        }
        
        return await response.json();
    },
    
    // Pricing
    async savePricing(formData) {
        const data = {
            incall_30min: formData.incall_30min,
            incall_1hour: formData.incall_1hour,
            incall_2hours: formData.incall_2hours,
            incall_3hours: formData.incall_3hours,
            incall_6hours: formData.incall_6hours,
            incall_12hours: formData.incall_12hours,
            incall_24hours: formData.incall_24hours,
            outcall_30min: formData.outcall_30min,
            outcall_1hour: formData.outcall_1hour,
            outcall_2hours: formData.outcall_2hours,
            outcall_3hours: formData.outcall_3hours,
            outcall_6hours: formData.outcall_6hours,
            outcall_12hours: formData.outcall_12hours,
            outcall_24hours: formData.outcall_24hours,
            currency: 'Roses'
        };
        
        const response = await fetch('/api/unicorn/sections/pricing/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save' }));
            throw new Error(error.error || 'Failed to save pricing');
        }
        
        return await response.json();
    },
    
    // Location
    async saveLocation(formData) {
        const data = {
            country: formData.location?.country || '',
            city: formData.location?.city || '',
            district_1: formData.location?.district_1 || '',
            district_2: formData.location?.district_2 || ''
        };
        
        console.log('📍 Saving location data:', data);
        
        const response = await fetch('/api/unicorn/sections/location/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save' }));
            console.error('❌ Location save failed:', error);
            throw new Error(error.error || 'Failed to save location');
        }
        
        const result = await response.json();
        console.log('✅ Location saved:', result);
        return result;
    },
    
    // Availability
    async saveAvailability(formData) {
        const data = {
            incall: formData.incall,
            outcall: formData.outcall,
            language_1: formData.language_1,
            language_1_level: formData.language_1_level,
            language_2: formData.language_2,
            language_2_level: formData.language_2_level,
            language_3: formData.language_3,
            language_3_level: formData.language_3_level
        };
        
        const response = await fetch('/api/unicorn/sections/availability/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save' }));
            throw new Error(error.error || 'Failed to save availability');
        }
        
        return await response.json();
    },
    
    // Languages
    async saveLanguages(formData) {
        const data = {
            language_1: formData.languages?.language_1 || '',
            language_1_level: formData.languages?.language_1_level || '',
            language_2: formData.languages?.language_2 || '',
            language_2_level: formData.languages?.language_2_level || ''
        };
        
        const response = await fetch('/api/unicorn/sections/languages/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save' }));
            throw new Error(error.error || 'Failed to save languages');
        }
        
        return await response.json();
    },
    
    // Creator
    async saveCreator(formData) {
        const data = {
            onlyfans: formData.creator_platforms.onlyfans,
            mym: formData.creator_platforms.mym,
            pornhub: formData.creator_platforms.pornhub
        };
        
        const response = await fetch('/api/unicorn/sections/creator/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save' }));
            throw new Error(error.error || 'Failed to save creator platforms');
        }
        
        return await response.json();
    }
};

