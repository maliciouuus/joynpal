// 🦄 UNICORN USE SECTIONS - Section Navigation & Progress Composable

/**
 * useSections - Composable for section management
 * @returns {Object} Section management methods
 */
export function useSections() {
    return {
        /**
         * Switch to a different section
         * @param {string} sectionId - Section ID
         */
        switchSection(sectionId) {
            this.currentSection = sectionId;
            console.log('📍 Switched to section:', sectionId);
            
            // Scroll to top
            window.scrollTo({ top: 0, behavior: 'smooth' });
        },
        
        /**
         * Navigate to next section
         */
        nextSection() {
            const currentIndex = this.sections.findIndex(s => s.id === this.currentSection);
            if (currentIndex < this.sections.length - 1) {
                this.switchSection(this.sections[currentIndex + 1].id);
            }
        },
        
        /**
         * Navigate to previous section
         */
        previousSection() {
            const currentIndex = this.sections.findIndex(s => s.id === this.currentSection);
            if (currentIndex > 0) {
                this.switchSection(this.sections[currentIndex - 1].id);
            }
        },
        
        /**
         * Mark section as complete
         * @param {string} sectionId - Section ID
         */
        markSectionComplete(sectionId) {
            const section = this.sections.find(s => s.id === sectionId);
            if (section && this.isSectionComplete(sectionId)) {
                section.completed = true;
                console.log('✅ Section marked as complete:', sectionId);
            }
        },
        
        /**
         * Check if section is complete
         * @param {string} sectionId - Section ID
         * @returns {boolean}
         */
        isSectionComplete(sectionId) {
            const progress = this.getSectionProgress(sectionId);
            return progress.percentage === 100;
        },
        
        /**
         * Get section progress
         * @param {string} sectionId - Section ID
         * @returns {Object} { filled, total, percentage }
         */
        getSectionProgress(sectionId) {
            const requiredFields = this.getRequiredFieldsForSection(sectionId);
            
            if (requiredFields.length === 0) {
                return { filled: 0, total: 0, percentage: 100 };
            }
            
            let filled = 0;
            requiredFields.forEach(field => {
                const value = this.getNestedValue(this.formData, field);
                if (value !== null && value !== undefined && value !== '') {
                    filled++;
                }
            });
            
            const percentage = Math.round((filled / requiredFields.length) * 100);
            
            return { filled, total: requiredFields.length, percentage };
        },
        
        /**
         * Get required fields for a section
         * @param {string} sectionId - Section ID
         * @returns {Array<string>} Array of field names
         */
        getRequiredFieldsForSection(sectionId) {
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
        },
        
        /**
         * Get section progress indicator (emoji)
         * @param {string} sectionId - Section ID
         * @returns {string} Emoji indicator
         */
        getSectionProgressIndicator(sectionId) {
            const progress = this.getSectionProgress(sectionId);
            
            if (progress.percentage === 100) return '✅';
            if (progress.percentage >= 50) return '🔶';
            if (progress.percentage > 0) return '🔸';
            return '⚪';
        },
        
        /**
         * Get progress color based on percentage
         * @param {number} percentage - Progress percentage (0-100)
         * @returns {string} Color hex code
         */
        getProgressColor(percentage) {
            if (percentage === 100) return '#10b981'; // Green
            if (percentage >= 50) return '#f59e0b';   // Orange
            return '#ef4444';                          // Red
        },
        
        /**
         * Get nested value from formData
         * @param {string} path - Dot notation path
         * @returns {*} Value
         */
        getNestedValue(obj, path) {
            return path.split('.').reduce((acc, part) => acc?.[part], obj);
        }
    };
}

