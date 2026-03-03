// 🦄 UNICORN VALIDATION RULES - Comprehensive Field Validation
// All validation rules for Unicorn profile fields

import { VALIDATION_RULES as BASE_RULES } from '../core/config.js';

/**
 * Validate a single field against its rules
 * @param {string} fieldName - The field to validate
 * @param {*} value - The value to validate
 * @returns {Object} { valid: boolean, error: string|null }
 */
export function validateField(fieldName, value) {
    const rule = BASE_RULES[fieldName];
    
    if (!rule) {
        // No rule = always valid
        return { valid: true, error: null };
    }
    
    // Required check
    if (rule.required) {
        if (value === null || value === undefined || value === '') {
            return { 
                valid: false, 
                error: rule.message || `${fieldName} is required` 
            };
        }
    }
    
    // If optional and empty, skip other checks
    if (!rule.required && (value === null || value === undefined || value === '')) {
        return { valid: true, error: null };
    }
    
    // Min length check
    if (rule.minLength && value.length < rule.minLength) {
        return { 
            valid: false, 
            error: `Minimum ${rule.minLength} characters required` 
        };
    }
    
    // Max length check
    if (rule.maxLength && value.length > rule.maxLength) {
        return { 
            valid: false, 
            error: `Maximum ${rule.maxLength} characters allowed` 
        };
    }
    
    // Min value check (for numbers)
    if (rule.min !== undefined && value < rule.min) {
        return { 
            valid: false, 
            error: `Minimum value is ${rule.min}` 
        };
    }
    
    // Max value check (for numbers)
    if (rule.max !== undefined && value > rule.max) {
        return { 
            valid: false, 
            error: `Maximum value is ${rule.max}` 
        };
    }
    
    // Pattern check (regex)
    if (rule.pattern && !rule.pattern.test(value)) {
        return { 
            valid: false, 
            error: rule.message || 'Invalid format' 
        };
    }
    
    // All checks passed
    return { valid: true, error: null };
}

/**
 * Validate all basic info fields
 * @param {Object} formData - The form data object
 * @returns {Array<string>} Array of missing/invalid field names
 */
export function validateBasicInfo(formData) {
    const missing = [];
    
    // Required fields
    if (!formData.escort_name || formData.escort_name.trim().length < 2) {
        missing.push('Escort Name (min 2 characters)');
    }
    
    if (!formData.gender) {
        missing.push('Gender');
    }
    
    if (!formData.age || formData.age < 18 || formData.age > 99) {
        missing.push('Age (18-99)');
    }
    
    // Optional but validated if present
    if (formData.height && (formData.height < 140 || formData.height > 220)) {
        missing.push('Height (140-220 cm)');
    }
    
    if (formData.weight && (formData.weight < 40 || formData.weight > 150)) {
        missing.push('Weight (40-150 kg)');
    }
    
    return missing;
}

/**
 * Validate contact info fields
 * @param {Object} contactInfo - The contact info object
 * @returns {Array<string>} Array of invalid field names
 */
export function validateContactInfo(contactInfo) {
    const errors = [];
    
    if (!contactInfo) return errors;
    
    // Phone validation (if provided)
    if (contactInfo.phone) {
        const phonePattern = /^\+?[0-9\s\-()]{10,20}$/;
        if (!phonePattern.test(contactInfo.phone)) {
            errors.push('Phone number format invalid');
        }
    }
    
    // Website validation (if provided)
    if (contactInfo.website) {
        const urlPattern = /^(https?:\/\/)?([\da-z\.-]+)\.([a-z\.]{2,6})([\/\w \.-]*)*\/?$/;
        if (!urlPattern.test(contactInfo.website)) {
            errors.push('Website URL invalid');
        }
    }
    
    // Social media IDs validation
    const socialFields = [
        { field: 'telegram_id', enabled: 'telegram' },
        { field: 'line_id', enabled: 'line' },
        { field: 'wechat_id', enabled: 'wechat' },
        { field: 'snapchat_id', enabled: 'snapchat' }
    ];
    
    socialFields.forEach(({ field, enabled }) => {
        if (contactInfo[enabled] && !contactInfo[field]) {
            errors.push(`${enabled} ID required when ${enabled} is enabled`);
        }
    });
    
    return errors;
}

/**
 * Validate location fields
 * @param {Object} location - The location object
 * @returns {Array<string>} Array of missing field names
 */
export function validateLocation(location) {
    const missing = [];
    
    if (!location) return ['Location data'];
    
    if (!location.country) {
        missing.push('Country');
    }
    
    if (!location.city) {
        missing.push('City');
    }
    
    return missing;
}

/**
 * Validate pricing fields
 * @param {Object} formData - The form data object
 * @returns {Array<string>} Array of invalid/missing prices
 */
export function validatePricing(formData) {
    const errors = [];
    
    // At least one service type must be enabled
    if (!formData.service_type_incall && !formData.service_type_outcall) {
        errors.push('Select at least one service type (Incall or Outcall)');
        return errors;
    }
    
    // If incall enabled, at least one price required
    if (formData.service_type_incall) {
        const incallPrices = [
            formData.incall_30min,
            formData.incall_1hour,
            formData.incall_2hours,
            formData.incall_3hours,
            formData.incall_6hours,
            formData.incall_12hours,
            formData.incall_24hours
        ];
        
        const hasIncallPrice = incallPrices.some(price => 
            price && !isNaN(price) && parseFloat(price) > 0
        );
        
        if (!hasIncallPrice) {
            errors.push('At least one Incall price required');
        }
    }
    
    // If outcall enabled, at least one price required
    if (formData.service_type_outcall) {
        const outcallPrices = [
            formData.outcall_30min,
            formData.outcall_1hour,
            formData.outcall_2hours,
            formData.outcall_3hours,
            formData.outcall_6hours,
            formData.outcall_12hours,
            formData.outcall_24hours
        ];
        
        const hasOutcallPrice = outcallPrices.some(price => 
            price && !isNaN(price) && parseFloat(price) > 0
        );
        
        if (!hasOutcallPrice) {
            errors.push('At least one Outcall price required');
        }
    }
    
    // Validate price format (must be positive numbers)
    const allPriceFields = [
        'incall_30min', 'incall_1hour', 'incall_2hours', 'incall_3hours',
        'incall_6hours', 'incall_12hours', 'incall_24hours',
        'outcall_30min', 'outcall_1hour', 'outcall_2hours', 'outcall_3hours',
        'outcall_6hours', 'outcall_12hours', 'outcall_24hours'
    ];
    
    allPriceFields.forEach(field => {
        const value = formData[field];
        if (value && (isNaN(value) || parseFloat(value) < 0)) {
            errors.push(`${field} must be a positive number`);
        }
    });
    
    return errors;
}

/**
 * Validate languages fields
 * @param {Object} languages - The languages object
 * @returns {Array<string>} Array of validation errors
 */
export function validateLanguages(languages) {
    const errors = [];
    
    if (!languages) return errors;
    
    // If language 1 is set, level 1 is required
    if (languages.language_1 && !languages.language_1_level) {
        errors.push('Language 1 level is required');
    }
    
    // If language 2 is set, level 2 is required
    if (languages.language_2 && !languages.language_2_level) {
        errors.push('Language 2 level is required');
    }
    
    return errors;
}

/**
 * Validate services section
 * @param {Object} formData - The form data object
 * @returns {Array<string>} Array of validation errors
 */
export function validateServices(formData) {
    const errors = [];
    
    // Orientation must be selected
    if (!formData.orientation) {
        errors.push('Please select your orientation');
    }
    
    // At least one target client type must be selected
    const targetClients = [
        formData.service_for_men,
        formData.service_for_women,
        formData.service_for_couples,
        formData.service_for_trans,
        formData.service_for_gays,
        formData.service_for_groups
    ];
    
    if (!targetClients.some(Boolean)) {
        errors.push('Select at least one client type you serve');
    }
    
    return errors;
}

/**
 * Validate file upload
 * @param {File} file - The file to validate
 * @param {string} type - The file type ('photo' or 'video')
 * @returns {Object} { valid: boolean, error: string|null }
 */
export function validateFile(file, type) {
    if (!file) {
        return { valid: false, error: 'No file provided' };
    }
    
    const constraints = {
        photo: {
            maxSize: 10 * 1024 * 1024, // 10MB
            types: ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'],
            extensions: ['jpg', 'jpeg', 'png', 'webp']
        },
        video: {
            maxSize: 100 * 1024 * 1024, // 100MB
            types: ['video/mp4', 'video/webm', 'video/quicktime'],
            extensions: ['mp4', 'webm', 'mov']
        },
        verification: {
            maxSize: 10 * 1024 * 1024, // 10MB
            types: ['image/jpeg', 'image/jpg', 'image/png'],
            extensions: ['jpg', 'jpeg', 'png']
        }
    };
    
    const constraint = constraints[type];
    
    if (!constraint) {
        return { valid: false, error: `Unknown file type: ${type}` };
    }
    
    // Check file size
    if (file.size > constraint.maxSize) {
        const maxMB = constraint.maxSize / 1024 / 1024;
        return { 
            valid: false, 
            error: `File too large. Maximum ${maxMB}MB allowed` 
        };
    }
    
    // Check MIME type
    if (!constraint.types.includes(file.type)) {
        return { 
            valid: false, 
            error: `Invalid file type. Allowed: ${constraint.extensions.join(', ')}` 
        };
    }
    
    // Check file extension
    const ext = file.name.split('.').pop().toLowerCase();
    if (!constraint.extensions.includes(ext)) {
        return { 
            valid: false, 
            error: `Invalid file extension. Allowed: ${constraint.extensions.join(', ')}` 
        };
    }
    
    return { valid: true, error: null };
}

/**
 * Validate image dimensions
 * @param {File} file - The image file
 * @param {number} minWidth - Minimum width in pixels
 * @param {number} minHeight - Minimum height in pixels
 * @returns {Promise<Object>} { valid: boolean, error: string|null, width: number, height: number }
 */
export function validateImageDimensions(file, minWidth = 800, minHeight = 600) {
    return new Promise((resolve) => {
        const img = new Image();
        const url = URL.createObjectURL(file);
        
        img.onload = () => {
            URL.revokeObjectURL(url);
            
            if (img.width < minWidth || img.height < minHeight) {
                resolve({
                    valid: false,
                    error: `Image too small. Minimum ${minWidth}x${minHeight}px required (yours: ${img.width}x${img.height}px)`,
                    width: img.width,
                    height: img.height
                });
            } else {
                resolve({
                    valid: true,
                    error: null,
                    width: img.width,
                    height: img.height
                });
            }
        };
        
        img.onerror = () => {
            URL.revokeObjectURL(url);
            resolve({
                valid: false,
                error: 'Failed to load image',
                width: 0,
                height: 0
            });
        };
        
        img.src = url;
    });
}

/**
 * Validate video duration
 * @param {File} file - The video file
 * @param {number} maxDuration - Maximum duration in seconds
 * @returns {Promise<Object>} { valid: boolean, error: string|null, duration: number }
 */
export function validateVideoDuration(file, maxDuration = 60) {
    return new Promise((resolve) => {
        const video = document.createElement('video');
        const url = URL.createObjectURL(file);
        
        video.onloadedmetadata = () => {
            URL.revokeObjectURL(url);
            
            if (video.duration > maxDuration) {
                resolve({
                    valid: false,
                    error: `Video too long. Maximum ${maxDuration}s allowed (yours: ${Math.round(video.duration)}s)`,
                    duration: video.duration
                });
            } else {
                resolve({
                    valid: true,
                    error: null,
                    duration: video.duration
                });
            }
        };
        
        video.onerror = () => {
            URL.revokeObjectURL(url);
            resolve({
                valid: false,
                error: 'Failed to load video',
                duration: 0
            });
        };
        
        video.src = url;
    });
}

/**
 * Get all validation errors for a section
 * @param {string} sectionId - The section ID
 * @param {Object} formData - The complete form data
 * @returns {Array<string>} Array of error messages
 */
export function validateSection(sectionId, formData) {
    const validators = {
        'basic': () => validateBasicInfo(formData),
        'contact': () => validateContactInfo(formData.contact_info),
        'location': () => validateLocation(formData.location),
        'pricing': () => validatePricing(formData),
        'languages': () => validateLanguages(formData.languages),
        'services': () => validateServices(formData),
        // Media, video, verification, creator are optional
        'media': () => [],
        'video': () => [],
        'verification': () => [],
        'creator': () => []
    };
    
    const validator = validators[sectionId];
    return validator ? validator() : [];
}

