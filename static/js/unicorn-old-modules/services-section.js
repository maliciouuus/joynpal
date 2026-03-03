/**
 * 🎯 SERVICES SECTION - Complete Module
 * 
 * Connected to:
 * - Model: main/models/unicorn/services.py (UnicornServices)
 * - Form: main/forms/unicorn/services.py (UnicornServicesForm)
 * - Template: templates/unicorn/sections/services.html
 * - API: main/views/unicorn_sections_api.py -> save_services()
 */

window.UnicornSections.Services = {
    
    /**
     * Extract services data from form
     * Maps to UnicornServices model fields
     */
    getData(formData) {
        return {
            // 🎯 ORIENTATION & TARGET CLIENTS
            orientation: formData.orientation || '',
            service_for_men: formData.service_for_men || false,
            service_for_women: formData.service_for_women || false,
            service_for_couples: formData.service_for_couples || false,
            service_for_trans: formData.service_for_trans || false,
            service_for_gays: formData.service_for_gays || false,
            service_for_groups: formData.service_for_groups || false,
            
            // 💋 ORAL SERVICES
            service_oral_with_condom: formData.service_oral_with_condom || false,
            service_oral_without_condom: formData.service_oral_without_condom || false,
            service_deep_throat: formData.service_deep_throat || false,
            service_cum_in_mouth: formData.service_cum_in_mouth || false,
            service_cum_on_face: formData.service_cum_on_face || false,
            service_cum_on_body: formData.service_cum_on_body || false,
            service_swallow: formData.service_swallow || false,
            service_french_kissing: formData.service_french_kissing || false,
            service_69_position: formData.service_69_position || false,
            
            // 🍑 ANAL SERVICES
            service_anal_with_condom: formData.service_anal_with_condom || false,
            service_anal_without_condom: formData.service_anal_without_condom || false,
            service_anal_rimming: formData.service_anal_rimming || false,
            service_finger_ass: formData.service_finger_ass || false,
            service_toys_ass: formData.service_toys_ass || false,
            
            // 🎭 ROLE PLAY & EXPERIENCES
            service_girlfriend_experience: formData.service_girlfriend_experience || false,
            service_pornstar_experience: formData.service_pornstar_experience || false,
            service_roleplay: formData.service_roleplay || false,
            
            // 🔞 SPECIALTY SERVICES
            service_domination: formData.service_domination || false,
            service_submission: formData.service_submission || false,
            service_bondage: formData.service_bondage || false,
            service_spanking: formData.service_spanking || false,
            service_rough_sex: formData.service_rough_sex || false,
            service_gentle_lovemaking: formData.service_gentle_lovemaking || false,
            
            // 👥 GROUP SERVICES
            service_couples: formData.service_couples || false,
            service_threesome_ffm: formData.service_threesome_ffm || false,
            service_threesome_mfm: formData.service_threesome_mfm || false,
            service_group_sex: formData.service_group_sex || false,
            
            // 🎨 FETISH & SPECIAL INTERESTS
            service_foot_fetish: formData.service_foot_fetish || false,
            service_lingerie_fetish: formData.service_lingerie_fetish || false,
            service_high_heels: formData.service_high_heels || false,
            service_stockings: formData.service_stockings || false,
            service_leather: formData.service_leather || false,
            service_latex: formData.service_latex || false,
            service_uniform_fetish: formData.service_uniform_fetish || false,
            
            // 💦 WATER SPORTS
            service_golden_shower_give: formData.service_golden_shower_give || false,
            service_golden_shower_receive: formData.service_golden_shower_receive || false,
            service_squirting: formData.service_squirting || false,
            
            // 🎪 SHOW & PERFORMANCE
            service_striptease: formData.service_striptease || false,
            service_lapdance: formData.service_lapdance || false,
            service_erotic_massage: formData.service_erotic_massage || false,
            service_sensual_massage: formData.service_sensual_massage || false,
            service_dancing: formData.service_dancing || false,
            service_singing: formData.service_singing || false,
            
            // 🔧 TOYS & ACCESSORIES
            service_sex_toys: formData.service_sex_toys || false,
        };
    },
    
    /**
     * Validate services data
     */
    validate(data) {
        const errors = [];
        
        // At least one service should be selected
        const hasService = Object.values(data).some(value => value === true);
        
        if (!hasService) {
            errors.push('Please select at least one service');
        }
        
        return {
            valid: errors.length === 0,
            errors
        };
    },
    
    /**
     * Save to API endpoint
     * Endpoint: POST /api/unicorn/sections/services/
     * Saves to UnicornServices model
     */
    async save(formData, csrfToken) {
        const data = this.getData(formData);
        
        console.log('💾 Saving services:', data);
        
        const response = await fetch('/api/unicorn/sections/services/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({ error: 'Failed to save services' }));
            console.error('❌ Save failed:', error);
            throw new Error(error.error || 'Failed to save services');
        }
        
        const result = await response.json();
        console.log('✅ Services saved:', result);
        return result;
    }
};

console.log('✅ Services handler loaded');

