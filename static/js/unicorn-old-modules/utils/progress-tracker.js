// 🦄 UNICORN PROGRESS TRACKER - Progress Calculation Utility

/**
 * ProgressTracker - Calculate completion progress for sections
 */
export class ProgressTracker {
    constructor(sections) {
        this.sections = sections;
    }
    
    /**
     * Calculate overall progress
     * @param {Object} formData - Complete form data
     * @returns {number} Percentage (0-100)
     */
    calculateOverallProgress(formData) {
        const completedSections = this.sections.filter(s => s.completed).length;
        return Math.round((completedSections / this.sections.length) * 100);
    }
    
    /**
     * Get required fields for a section
     * @param {string} sectionId - Section ID
     * @returns {Array<string>} Array of required field paths
     */
    getRequiredFields(sectionId) {
        const fieldMap = {
            'basic': ['escort_name', 'gender', 'age'],
            'contact': ['contact_info.phone'],
            'location': ['location.country', 'location.city'],
            'pricing': ['service_type_incall', 'service_type_outcall'],
            'services': ['orientation'],
            'languages': [],
            'media': [],
            'video': [],
            'verification': [],
            'creator': []
        };
        
        return fieldMap[sectionId] || [];
    }
    
    /**
     * Check if a field is filled
     * @param {string} fieldPath - Dot notation path (e.g., 'contact_info.phone')
     * @param {Object} formData - Form data object
     * @returns {boolean}
     */
    isFieldFilled(fieldPath, formData) {
        const value = fieldPath.split('.').reduce((obj, key) => obj?.[key], formData);
        return value !== null && value !== undefined && value !== '';
    }
    
    /**
     * Get progress color based on percentage
     * @param {number} percentage - Progress percentage (0-100)
     * @returns {string} Color hex code
     */
    getProgressColor(percentage) {
        if (percentage === 100) return '#10b981'; // Green
        if (percentage >= 50) return '#f59e0b';   // Orange
        return '#ef4444';                          // Red
    }
}

export default ProgressTracker;

