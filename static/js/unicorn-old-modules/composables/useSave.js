// 🦄 UNICORN USE SAVE - Save Management Composable (FIXED)
// Handles manual saving of sections - CORRECTLY formats data for backend

import { api } from '../services/api.js';

/**
 * useSave - Composable for saving data
 * @returns {Object} Save methods
 */
export function useSave() {
    return {
        /**
         * Save current section manually
         */
        async saveCurrentSection() {
            this.isSaving = true;
            this.autoSaveStatus = 'saving';
            this.errorMessage = '';
            this.successMessage = '';
            
            try {
                console.log('💾 Saving section:', this.currentSection);
                console.log('📦 FormData:', this.formData);
                
                // Validate section first
                const errors = this.validateSection(this.currentSection);
                if (errors.length > 0) {
                    this.autoSaveStatus = 'error';
                    this.errorMessage = `❌ Please fix: ${errors.join(', ')}`;
                    this.isSaving = false;
                    return;
                }
                
                // Prepare data based on section
                let dataToSend = {};
                
                switch (this.currentSection) {
                    case 'basic':
                    case 'basic_info':
                        // Send ONLY basic info fields
                        dataToSend = {
                            escort_name: this.formData.escort_name,
                            gender: this.formData.gender,
                            age: this.formData.age,
                            ethnicity: this.formData.ethnicity,
                            nationality: this.formData.nationality,
                            hair_color: this.formData.hair_color,
                            hair_length: this.formData.hair_length,
                            eye_color: this.formData.eye_color,
                            height: this.formData.height,
                            weight: this.formData.weight,
                            bust_type: this.formData.bust_type,
                            pubic_hair: this.formData.pubic_hair,
                            has_tattoos: this.formData.has_tattoos,
                            has_piercings: this.formData.has_piercings,
                            about_me: this.formData.about_me
                        };
                        break;
                    
                    case 'contact':
                    case 'contact_info':
                        // Send contact_info nested object
                        dataToSend = this.formData.contact_info;
                        break;
                    
                    case 'location':
                        // Send location nested object
                        dataToSend = this.formData.location;
                        break;
                    
                    case 'services':
                        // Send all service_ fields
                        dataToSend = {
                            orientation: this.formData.orientation,
                            service_for_men: this.formData.service_for_men,
                            service_for_women: this.formData.service_for_women,
                            service_for_couples: this.formData.service_for_couples,
                            service_for_trans: this.formData.service_for_trans,
                            service_for_gays: this.formData.service_for_gays,
                            service_for_groups: this.formData.service_for_groups,
                            service_oral_with_condom: this.formData.service_oral_with_condom,
                            service_oral_without_condom: this.formData.service_oral_without_condom,
                            service_deep_throat: this.formData.service_deep_throat,
                            service_cum_in_mouth: this.formData.service_cum_in_mouth,
                            service_cum_on_face: this.formData.service_cum_on_face,
                            service_cum_on_body: this.formData.service_cum_on_body,
                            service_swallow: this.formData.service_swallow,
                            service_french_kissing: this.formData.service_french_kissing,
                            service_69_position: this.formData.service_69_position,
                            service_anal_with_condom: this.formData.service_anal_with_condom,
                            service_anal_without_condom: this.formData.service_anal_without_condom,
                            service_anal_rimming: this.formData.service_anal_rimming,
                            service_finger_ass: this.formData.service_finger_ass,
                            service_toys_ass: this.formData.service_toys_ass,
                            service_girlfriend_experience: this.formData.service_girlfriend_experience,
                            service_pornstar_experience: this.formData.service_pornstar_experience,
                            service_roleplay: this.formData.service_roleplay,
                            service_domination: this.formData.service_domination,
                            service_submission: this.formData.service_submission,
                            service_bondage: this.formData.service_bondage,
                            service_spanking: this.formData.service_spanking,
                            service_rough_sex: this.formData.service_rough_sex,
                            service_gentle_lovemaking: this.formData.service_gentle_lovemaking,
                            service_couples: this.formData.service_couples,
                            service_threesome_ffm: this.formData.service_threesome_ffm,
                            service_threesome_mfm: this.formData.service_threesome_mfm,
                            service_group_sex: this.formData.service_group_sex,
                            service_foot_fetish: this.formData.service_foot_fetish,
                            service_lingerie_fetish: this.formData.service_lingerie_fetish,
                            service_high_heels: this.formData.service_high_heels,
                            service_stockings: this.formData.service_stockings,
                            service_leather: this.formData.service_leather,
                            service_latex: this.formData.service_latex,
                            service_uniform_fetish: this.formData.service_uniform_fetish,
                            service_golden_shower_give: this.formData.service_golden_shower_give,
                            service_golden_shower_receive: this.formData.service_golden_shower_receive,
                            service_squirting: this.formData.service_squirting,
                            service_striptease: this.formData.service_striptease,
                            service_lapdance: this.formData.service_lapdance,
                            service_erotic_massage: this.formData.service_erotic_massage,
                            service_sensual_massage: this.formData.service_sensual_massage,
                            service_dancing: this.formData.service_dancing,
                            service_singing: this.formData.service_singing,
                            service_sex_toys: this.formData.service_sex_toys
                        };
                        break;
                    
                    case 'pricing':
                        // Send all pricing fields (convert empty strings to null)
                        dataToSend = {
                            currency: this.formData.currency,
                            service_type_incall: this.formData.service_type_incall,
                            service_type_outcall: this.formData.service_type_outcall,
                            incall_30min: this.formData.incall_30min || null,
                            incall_1hour: this.formData.incall_1hour || null,
                            incall_2hours: this.formData.incall_2hours || null,
                            incall_3hours: this.formData.incall_3hours || null,
                            incall_6hours: this.formData.incall_6hours || null,
                            incall_12hours: this.formData.incall_12hours || null,
                            incall_24hours: this.formData.incall_24hours || null,
                            outcall_30min: this.formData.outcall_30min || null,
                            outcall_1hour: this.formData.outcall_1hour || null,
                            outcall_2hours: this.formData.outcall_2hours || null,
                            outcall_3hours: this.formData.outcall_3hours || null,
                            outcall_6hours: this.formData.outcall_6hours || null,
                            outcall_12hours: this.formData.outcall_12hours || null,
                            outcall_24hours: this.formData.outcall_24hours || null
                        };
                        break;
                    
                    case 'languages':
                        // Send languages nested object
                        dataToSend = this.formData.languages;
                        break;
                    
                    case 'creator':
                        // Send creator_platforms nested object
                        dataToSend = this.formData.creator_platforms;
                        break;
                    
                    default:
                        // For other sections, send everything
                        dataToSend = this.formData;
                }
                
                console.log('📤 Data to send:', dataToSend);
                
                // Call API to save section
                const result = await api.saveSection(this.currentSection, dataToSend);
                
                console.log('✅ Save result:', result);
                
                if (result.success) {
                    this.autoSaveStatus = 'saved';
                    this.hasUnsavedChanges = false;
                    this.successMessage = result.message || '✅ Section saved successfully!';
                    
                    // Mark section as complete if all required fields filled
                    this.markSectionComplete(this.currentSection);
                    
                    // Hide success message after 3 seconds
                    setTimeout(() => {
                        this.autoSaveStatus = '';
                        this.successMessage = '';
                    }, 3000);
                } else {
                    throw new Error(result.message || 'Failed to save section');
                }
            } catch (error) {
                console.error('❌ Save error:', error);
                this.autoSaveStatus = 'error';
                this.errorMessage = '❌ ' + (error.message || 'Failed to save. Please try again.');
                
                // Hide error message after 5 seconds
                setTimeout(() => {
                    this.autoSaveStatus = '';
                }, 5000);
            } finally {
                this.isSaving = false;
            }
        },
        
        /**
         * Load profile data from server
         */
        async loadProfile() {
            try {
                console.log('🔄 Loading profile data...');
                const result = await api.loadProfile();
                
                console.log('📦 API Response COMPLETE:', JSON.stringify(result, null, 2));
                
                if (result.success) {
                    console.log('✅ Profile exists, loading data...');
                    
                    // L'API renvoie: { success, profile: {...}, contact_info: {...}, services: {...}, pricing: {...}, etc. }
                    const profile = result.profile || {};
                    const contact_info = result.contact_info || {};
                    const services = result.services || {};
                    const pricing = result.pricing || {};
                    const languages = result.languages || {};
                    const creator_platforms = result.creator_platforms || {};
                    const location = result.location || {};
                    const media = result.media || {};
                    
                    // Load basic fields from profile
                    this.formData.escort_name = profile.escort_name || '';
                    this.formData.gender = profile.gender || '';
                    this.formData.age = profile.age || 18;
                    this.formData.ethnicity = profile.ethnicity || '';
                    this.formData.nationality = profile.nationality || '';
                    this.formData.hair_color = profile.hair_color || '';
                    this.formData.hair_length = profile.hair_length || '';
                    this.formData.eye_color = profile.eye_color || '';
                    this.formData.height = profile.height || '';
                    this.formData.weight = profile.weight || '';
                    this.formData.bust_type = profile.bust_type || '';
                    this.formData.pubic_hair = profile.pubic_hair || '';
                    this.formData.has_tattoos = profile.has_tattoos || false;
                    this.formData.has_piercings = profile.has_piercings || false;
                    this.formData.about_me = profile.about_me || '';
                    this.formData.verified_id = profile.verified_id || false;
                    this.formData.creator_certified = profile.creator_certified || false;
                    
                    // Load services (TOUS les champs service_)
                    Object.keys(services).forEach(key => {
                        if (key.startsWith('service_') || key === 'orientation') {
                            this.formData[key] = services[key];
                        }
                    });
                    
                    // Load pricing
                    if (pricing.currency) this.formData.currency = pricing.currency;
                    if ('service_type_incall' in pricing) this.formData.service_type_incall = pricing.service_type_incall;
                    if ('service_type_outcall' in pricing) this.formData.service_type_outcall = pricing.service_type_outcall;
                    
                    const pricingFields = ['incall_30min', 'incall_1hour', 'incall_2hours', 'incall_3hours', 'incall_6hours', 'incall_12hours', 'incall_24hours',
                                          'outcall_30min', 'outcall_1hour', 'outcall_2hours', 'outcall_3hours', 'outcall_6hours', 'outcall_12hours', 'outcall_24hours'];
                    pricingFields.forEach(field => {
                        this.formData[field] = pricing[field] || '';
                    });
                    
                    // Load contact_info
                    Object.assign(this.formData.contact_info, contact_info);
                    
                    // Load languages
                    Object.assign(this.formData.languages, languages);
                    
                    // Load creator_platforms
                    Object.assign(this.formData.creator_platforms, creator_platforms);
                    
                    // Load location
                    Object.assign(this.formData.location, location);
                    
                    // Load media
                    if (media.gallery_photos) {
                        this.formData.gallery_photos = media.gallery_photos;
                    }
                    if (media.video) {
                        this.formData.video = media.video;
                    }
                    if (media.verification_photo) {
                        this.formData.verification_photo = media.verification_photo;
                    }
                    
                    console.log('✅ Profile data loaded successfully');
                    console.log('📊 FormData after load:', this.formData);
                } else {
                    console.log('ℹ️ No existing profile, starting fresh');
                }
            } catch (error) {
                console.error('❌ Failed to load profile:', error);
                console.error('❌ Error details:', error.message);
                this.errorMessage = 'Failed to load profile data. Please refresh the page.';
            }
        },
        
        /**
         * Clear messages
         */
        clearMessages() {
            this.successMessage = '';
            this.errorMessage = '';
        },
        
        /**
         * Mark form as changed (unsaved changes)
         */
        markAsChanged() {
            this.hasUnsavedChanges = true;
            this.autoSaveStatus = '';
        },
        
        /**
         * Clear draft from localStorage
         */
        clearDraft() {
            try {
                localStorage.removeItem('unicorn_draft');
                console.log('🗑️ Draft cleared from localStorage');
            } catch (error) {
                console.error('❌ Error clearing draft:', error);
            }
        },
        
        /**
         * Get time since last save (for display)
         * @returns {string} Time string
         */
        getTimeSinceLastSave() {
            if (!this.lastSavedAt) return '';
            
            const seconds = Math.floor((new Date() - this.lastSavedAt) / 1000);
            
            if (seconds < 60) return `${seconds}s ago`;
            if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
            return `${Math.floor(seconds / 3600)}h ago`;
        }
    };
}
