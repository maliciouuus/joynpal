// 🦄 UNICORN USE VALIDATION - Validation Composable
// Real-time validation for all form fields

import { validateSection, validateField, validateBasicInfo, validateContactInfo, validateLocation, validatePricing, validateLanguages, validateServices } from '../services/validation-rules.js';
import { getNestedValue } from '../services/helpers.js';

/**
 * useValidation - Composable for form validation
 * @returns {Object} Validation methods
 */
export function useValidation() {
    return {
        /**
         * Validate entire section
         * @param {string} sectionName - Section ID
         * @returns {Array<string>} Array of error messages
         */
        validateSection(sectionName) {
            const errors = validateSection(sectionName, this.formData);
            
            if (errors.length > 0) {
                this.errorMessage = `❌ Please fix: ${errors.join(', ')}`;
                return errors;
            }
            
            return [];
        },
        
        /**
         * Validate basic info fields
         * @returns {Array<string>} Missing fields
         */
        validateBasicFields() {
            return validateBasicInfo(this.formData);
        },
        
        /**
         * Validate contact info fields
         * @returns {Array<string>} Invalid fields
         */
        validateContactFields() {
            return validateContactInfo(this.formData.contact_info);
        },
        
        /**
         * Validate location fields
         * @returns {Array<string>} Missing fields
         */
        validateLocationFields() {
            return validateLocation(this.formData.location);
        },
        
        /**
         * Validate pricing fields
         * @returns {Array<string>} Invalid/missing prices
         */
        validatePricingFields() {
            return validatePricing(this.formData);
        },
        
        /**
         * Validate languages fields
         * @returns {Array<string>} Validation errors
         */
        validateLanguagesFields() {
            return validateLanguages(this.formData.languages);
        },
        
        /**
         * Validate services fields
         * @returns {Array<string>} Validation errors
         */
        validateServicesFields() {
            return validateServices(this.formData);
        },
        
        /**
         * Validate single field
         * @param {string} fieldName - Field name (can use dot notation)
         * @param {*} value - Field value
         * @returns {Object} { valid: boolean, error: string|null }
         */
        validateField(fieldName, value) {
            const result = validateField(fieldName, value);
            
            if (!result.valid) {
                // Store error in validationErrors
                this.validationErrors[fieldName] = result.error;
            } else {
                // Clear error
                delete this.validationErrors[fieldName];
            }
            
            return result;
        },
        
        /**
         * Get field validation state (for CSS classes)
         * @param {string} fieldName - Field name
         * @returns {string} 'valid', 'invalid', or ''
         */
        getFieldValidationState(fieldName) {
            const value = getNestedValue(this.formData, fieldName);
            
            // If field is empty, no validation state
            if (value === null || value === undefined || value === '') {
                return '';
            }
            
            const result = validateField(fieldName, value);
            return result.valid ? 'valid' : 'invalid';
        },
        
        /**
         * Check if field has error
         * @param {string} fieldName - Field name
         * @returns {boolean}
         */
        hasFieldError(fieldName) {
            return !!this.validationErrors[fieldName];
        },
        
        /**
         * Get field error message
         * @param {string} fieldName - Field name
         * @returns {string|null}
         */
        getFieldError(fieldName) {
            return this.validationErrors[fieldName] || null;
        },
        
        /**
         * Check if field is valid
         * @param {string} fieldName - Field name
         * @returns {boolean}
         */
        isFieldValid(fieldName) {
            const value = getNestedValue(this.formData, fieldName);
            if (value === null || value === undefined || value === '') {
                return false;
            }
            
            const result = validateField(fieldName, value);
            return result.valid;
        }
    };
}

