/**
 * 🎯 Sections Loader - Non-module version
 * Loads all section handlers individually
 */

// Helper function to get CSRF token
function getCSRFToken() {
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
    
    if (!cookieValue) {
        const csrfInput = document.querySelector('[name=csrfmiddlewaretoken]');
        if (csrfInput) {
            cookieValue = csrfInput.value;
        }
    }
    
    return cookieValue;
}

// Global sections object
window.UnicornSections = {
    getCSRFToken: getCSRFToken,
    
    async saveSection(sectionName, formData) {
        const handlers = {
            'basic_info': 'BasicInfo',
            'contact_info': 'ContactInfo',
            'media': 'MediaSection',
            'appearance': 'Appearance',
            'services': 'Services',
            'pricing': 'Pricing',
            'availability': 'Availability',
            'languages': 'Languages',
            'creator': 'Creator',
            'location': 'Location',
        };
        
        const handlerName = handlers[sectionName];
        if (!handlerName || !window.UnicornSections[handlerName]) {
            throw new Error(`Unknown section: ${sectionName}`);
        }
        
        const handler = window.UnicornSections[handlerName];
        return await handler.save(formData, getCSRFToken());
    }
};

