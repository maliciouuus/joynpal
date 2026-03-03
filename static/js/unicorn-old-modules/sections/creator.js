/**
 * 🎬 Creator Platforms Section
 * Handles saving and validation for creator profiles
 */

export const creatorSection = {
    name: 'creator',
    
    getData(formData) {
        return {
            onlyfans: formData.creator_platforms.onlyfans,
            mym: formData.creator_platforms.mym,
            pornhub: formData.creator_platforms.pornhub
        };
    },
    
    validate(data) {
        const errors = [];
        
        // Validate URL format if provided
        if (data.onlyfans && !data.onlyfans.match(/^https?:\/\/.+/)) {
            errors.push('OnlyFans URL must start with http:// or https://');
        }
        
        if (data.mym && !data.mym.match(/^https?:\/\/.+/)) {
            errors.push('MYM.fans URL must start with http:// or https://');
        }
        
        if (data.pornhub && !data.pornhub.match(/^https?:\/\/.+/)) {
            errors.push('Pornhub URL must start with http:// or https://');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    async save(data, csrfToken) {
        const response = await fetch('/api/unicorn/sections/creator/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify({ creator_platforms: data })
        });
        
        if (!response.ok) {
            throw new Error('Failed to save creator platforms');
        }
        
        return await response.json();
    }
};

