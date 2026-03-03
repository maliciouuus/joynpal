/**
 * 🎬 CREATOR SECTION - Complete Module
 * 
 * Connected to:
 * - Model: main/models/unicorn/base.py (UnicornEscortProfile - creator fields)
 * - Template: templates/unicorn/sections/creator.html
 * - API: main/views/unicorn_sections_api.py -> save_creator()
 */

window.UnicornSections.Creator = {
    
    getData(formData) {
        return {
            onlyfans: formData.creator_platforms?.onlyfans || '',
            mym: formData.creator_platforms?.mym || '',
            pornhub: formData.creator_platforms?.pornhub || ''
        };
    },
    
    validate(data) {
        const errors = [];
        
        // Validate username format (no spaces, special chars allowed)
        if (data.onlyfans && !data.onlyfans.match(/^[a-zA-Z0-9._-]+$/)) {
            errors.push('OnlyFans username can only contain letters, numbers, dots, underscores and hyphens');
        }
        
        if (data.mym && !data.mym.match(/^[a-zA-Z0-9._-]+$/)) {
            errors.push('MYM.fans username can only contain letters, numbers, dots, underscores and hyphens');
        }
        
        if (data.pornhub && !data.pornhub.match(/^[a-zA-Z0-9._-]+$/)) {
            errors.push('Pornhub username can only contain letters, numbers, dots, underscores and hyphens');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    async save(formData, csrfToken) {
        const data = this.getData(formData);
        
        console.log('💾 Saving creator platforms:', data);
        
        const response = await fetch('/api/unicorn/sections/creator/', {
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
            throw new Error(error.error || 'Failed to save creator platforms');
        }
        
        const result = await response.json();
        console.log('✅ Creator platforms saved:', result);
        return result;
    }
};

console.log('✅ Creator handler loaded');

