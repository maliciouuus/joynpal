// 🦄 UNICORN SECTION APP - Startup Billionaire Level
// Vue.js app pour les sections individuelles

const { createApp } = Vue;

createApp({
    data() {
        return {
            currentSection: '{{ section_name }}',
            saving: false,
            successMessage: '',
            errorMessage: '',
            sections: [
                {
                    id: 'basic',
                    title: 'Basic Information',
                    icon: '👤',
                    description: 'Your personal information and main details',
                    completed: false,
                    url: '/private-area/unicorn/basic/'
                },
                {
                    id: 'contact',
                    title: 'Contact Information',
                    icon: '📞',
                    description: 'How clients can reach you',
                    completed: false,
                    url: '/private-area/unicorn/contact/'
                },
                {
                    id: 'appearance',
                    title: 'Physical Appearance',
                    icon: '💄',
                    description: 'Your physical characteristics',
                    completed: false,
                    url: '/private-area/unicorn/appearance/'
                },
                {
                    id: 'services',
                    title: 'Services Offered',
                    icon: '🎯',
                    description: 'What services do you provide?',
                    completed: false,
                    url: '/private-area/unicorn/services/'
                },
                {
                    id: 'creator',
                    title: 'Creator Platforms',
                    icon: '🎬',
                    description: 'Your creator profiles and platforms',
                    completed: false,
                    url: '/private-area/unicorn/creator/'
                },
                {
                    id: 'pricing',
                    title: 'Pricing & Rates',
                    icon: '💰',
                    description: 'Set your rates for different durations',
                    completed: false,
                    url: '/private-area/unicorn/pricing/'
                },
                {
                    id: 'availability',
                    title: 'Availability & Languages',
                    icon: '📍',
                    description: 'When and how clients can contact you',
                    completed: false,
                    url: '/private-area/unicorn/availability/'
                }
            ],
            formData: {
                // Basic Info
                escort_name: '',
                gender: '',
                birth_day: '',
                birth_month: '',
                birth_year: '',
                ethnicity: '',
                nationality: '',
                eye_color: '',
                bust_type: '',
                waist: '',
                hips: '',
                pubic_hair: '',
                has_tattoos: false,
                has_piercings: false,
                country: 'Israel',
                city: 'Tel Aviv',
                about_me: '',
                
                // Contact Info
                country_code: '+972',
                phone_number: '',
                whatsapp: false,
                viber: false,
                telegram: false,
                line: false,
                wechat: false,
                whatsapp_id: '',
                telegram_id: '',
                website: '',
                instagram: '',
                
                // Appearance
                hair_color: '',
                hair_length: '',
                height: '',
                weight: '',
                build: '',
                smoker: '',
                drinking: '',
                
                // Services - All available options
                service_oral_with_condom: false,
                service_oral_without_condom: false,
                service_deep_throat: false,
                service_cum_in_mouth: false,
                service_cum_on_face: false,
                service_cum_on_body: false,
                service_swallow: false,
                service_french_kissing: false,
                service_69_position: false,
                service_anal_with_condom: false,
                service_anal_without_condom: false,
                service_anal_rimming: false,
                service_finger_ass: false,
                service_toys_ass: false,
                service_girlfriend_experience: false,
                service_pornstar_experience: false,
                service_roleplay: false,
                service_domination: false,
                service_submission: false,
                service_bondage: false,
                service_spanking: false,
                service_rough_sex: false,
                service_gentle_lovemaking: false,
                service_couples: false,
                service_threesome_ffm: false,
                service_threesome_mfm: false,
                service_group_sex: false,
                service_foot_fetish: false,
                service_lingerie_fetish: false,
                service_high_heels: false,
                service_stockings: false,
                service_leather: false,
                service_latex: false,
                service_uniform_fetish: false,
                service_golden_shower_give: false,
                service_golden_shower_receive: false,
                service_squirting: false,
                service_striptease: false,
                service_lapdance: false,
                service_erotic_massage: false,
                service_sensual_massage: false,
                service_dancing: false,
                service_singing: false,
                service_sex_toys: false,
                
                // Creator Platforms
                showCreatorPlatforms: false,
                onlyfans_url: '',
                mym_url: '',
                pornhub_url: '',
                chaturbate_url: '',
                cam4_url: '',
                livejasmin_url: '',
                
                // Pricing
                currency: 'Roses',
                incall_30min: '',
                incall_1hour: '',
                incall_2hours: '',
                incall_3hours: '',
                incall_6hours: '',
                incall_12hours: '',
                incall_24hours: '',
                outcall_30min: '',
                outcall_1hour: '',
                outcall_2hours: '',
                outcall_3hours: '',
                outcall_6hours: '',
                outcall_12hours: '',
                outcall_24hours: '',
                
                // Availability
                incall: false,
                outcall: false,
                language_1: '',
                language_1_level: '',
                language_2: '',
                language_2_level: ''
            }
        }
    },
    computed: {
        currentSectionIndex() {
            return this.sections.findIndex(s => s.id === this.currentSection);
        },
        currentSectionData() {
            return this.sections[this.currentSectionIndex] || {};
        },
        progressPercentage() {
            const completedSections = this.sections.filter(s => s.completed).length;
            return Math.round((completedSections / this.sections.length) * 100);
        },
        isFormValid() {
            return this.formData.escort_name && this.formData.gender;
        }
    },
    methods: {
        switchSection(sectionId) {
            // Rediriger vers l'URL de la section
            const section = this.sections.find(s => s.id === sectionId);
            if (section) {
                window.location.href = section.url;
            }
        },
        
        async saveCurrentSection() {
            this.saving = true;
            this.clearMessages();
            
            try {
                const response = await fetch('/api/unicorn/profile/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': this.getCSRFToken()
                    },
                    body: JSON.stringify(this.formData)
                });
                
                const data = await response.json();
                
                if (data.success) {
                    this.successMessage = `${this.currentSectionData.title} saved successfully!`;
                    this.markSectionComplete(this.currentSection);
                    
                    // Auto-hide success message after 3 seconds
                    setTimeout(() => {
                        this.clearMessages();
                    }, 3000);
                } else {
                    this.errorMessage = data.message || 'Error saving section';
                }
            } catch (error) {
                this.errorMessage = 'Error saving section: ' + error.message;
            } finally {
                this.saving = false;
            }
        },
        
        async nextSection() {
            // Sauvegarder d'abord la section actuelle
            await this.saveCurrentSection();
            
            // Attendre un peu pour que l'utilisateur voie le message de succès
            setTimeout(() => {
                const nextIndex = this.currentSectionIndex + 1;
                if (nextIndex < this.sections.length) {
                    const nextSection = this.sections[nextIndex];
                    window.location.href = nextSection.url;
                }
            }, 1000);
        },
        
        previousSection() {
            const prevIndex = this.currentSectionIndex - 1;
            if (prevIndex >= 0) {
                const prevSection = this.sections[prevIndex];
                window.location.href = prevSection.url;
            }
        },
        
        async saveProfile() {
            this.saving = true;
            this.clearMessages();
            
            try {
                const response = await fetch('/api/unicorn/profile/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': this.getCSRFToken()
                    },
                    body: JSON.stringify(this.formData)
                });
                
                const data = await response.json();
                
                if (data.success) {
                    this.successMessage = '🎉 Profile completed successfully!';
                    this.markSectionComplete(this.currentSection);
                    
                    // Rediriger vers la page de gestion des profils après 2 secondes
                    setTimeout(() => {
                        window.location.href = '/private-area/unicorn/';
                    }, 2000);
                } else {
                    this.errorMessage = data.message || 'Error saving profile';
                }
            } catch (error) {
                this.errorMessage = 'Error saving profile: ' + error.message;
            } finally {
                this.saving = false;
            }
        },
        
        markSectionComplete(sectionId) {
            const section = this.sections.find(s => s.id === sectionId);
            if (section) {
                section.completed = true;
            }
        },
        
        clearMessages() {
            this.successMessage = '';
            this.errorMessage = '';
        },
        
        getCSRFToken() {
            return document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
        },
        
        async loadProfileData() {
            try {
                const response = await fetch('/api/unicorn/profile/');
                const data = await response.json();
                
                if (data.success) {
                    // Charger les données du profil
                    Object.assign(this.formData, data.profile);
                    
                    // Charger les données des sections
                    if (data.contact_info) {
                        Object.assign(this.formData, data.contact_info);
                    }
                    if (data.appearance) {
                        Object.assign(this.formData, data.appearance);
                    }
                    if (data.services) {
                        Object.assign(this.formData, data.services);
                    }
                    if (data.creator) {
                        Object.assign(this.formData, data.creator);
                    }
                    if (data.pricing) {
                        Object.assign(this.formData, data.pricing);
                    }
                    if (data.availability) {
                        Object.assign(this.formData, data.availability);
                    }
                    
                    // Marquer les sections comme complétées
                    this.sections.forEach(section => {
                        section.completed = this.isSectionComplete(section.id);
                    });
                }
            } catch (error) {
                console.error('Error loading profile data:', error);
            }
        },
        
        isSectionComplete(sectionId) {
            switch (sectionId) {
                case 'basic':
                    return this.formData.escort_name && this.formData.gender;
                case 'contact':
                    return this.formData.country_code && this.formData.phone_number;
                case 'appearance':
                    return this.formData.hair_color || this.formData.height;
                case 'services':
                    return Object.keys(this.formData).some(key => 
                        key.startsWith('service_') && this.formData[key] === true
                    );
                case 'creator':
                    return this.formData.onlyfans_url || this.formData.mym_url || this.formData.pornhub_url;
                case 'pricing':
                    return this.formData.incall_1hour || this.formData.outcall_1hour;
                case 'availability':
                    return this.formData.incall || this.formData.outcall;
                default:
                    return false;
            }
        }
    },
    
    async mounted() {
        await this.loadProfileData();
        
        // Marquer la section actuelle comme active
        this.markSectionComplete(this.currentSection);
    }
}).mount('#unicorn-section-container');
