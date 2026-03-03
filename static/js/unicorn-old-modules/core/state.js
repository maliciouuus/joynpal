// 🦄 UNICORN STATE - Initial Application State
// Creates the initial state for the Unicorn profile builder

import { SECTIONS_CONFIG, MONTHS, BIRTH_YEARS, PRICING_DURATIONS, CITY_DISTRICTS, DEFAULT_CURRENCY } from './config.js';

export function createInitialState() {
    return {
        // UI State
        isSaving: false,
        isAutoSaving: false,
        autoSaveStatus: '', // 'saving', 'saved', 'error'
        lastSavedAt: null,
        hasUnsavedChanges: false,
        autoSaveTimer: null,
        _isInitialLoad: true, // Flag to prevent marking as changed during initial load
        showCreatorPlatforms: false,
        currentSection: 'basic',
        
        // Drag & Drop state
        draggedIndex: null,
        dragOverIndex: null,
        
        // Configuration
        sections: [...SECTIONS_CONFIG], // Clone to avoid mutation
        months: MONTHS,
        birthYears: BIRTH_YEARS,
        pricingDurations: PRICING_DURATIONS,
        cityDistricts: CITY_DISTRICTS,
        
        // Location data
        availableCountries: [],
        availableCities: [],
        availableDistricts: [],
        selectedDistricts: [],
        
        // Form Data
        formData: {
            // Basic Info
            escort_name: '',
            gender: '',
            age: 18,
            ethnicity: '',
            nationality: '',
            hair_color: '',
            hair_length: '',
            eye_color: '',
            height: '',
            weight: '',
            bust_type: '',
            pubic_hair: '',
            has_tattoos: false,
            has_piercings: false,
            about_me: '',
            verified_id: false,
            creator_certified: false,
            
            // Media Gallery
            gallery_photos: [],
            video: null,
            verification_photo: null,
            
            // Upload Progress
            uploadProgress: {
                show: false,
                fileName: '',
                percentage: 0,
                status: ''
            },
            
            // Contact Info (nested object)
            contact_info: {
                country_code: '+972',
                phone: '',
                whatsapp: false,
                viber: false,
                telegram: false,
                line: false,
                wechat: false,
                snapchat: false,
                telegram_id: '',
                line_id: '',
                wechat_id: '',
                snapchat_id: '',
                website: ''
            },
            
            // Location (nested object)
            location: {
                country: 'Israel',
                city: '',
                district_1: '',
                district_2: ''
            },
            
            // 🎯 ORIENTATION & TARGET CLIENTS
            orientation: '',
            service_for_men: true,
            service_for_women: false,
            service_for_couples: false,
            service_for_trans: false,
            service_for_gays: false,
            service_for_groups: false,
            
            // 💋 ORAL SERVICES (9)
            service_oral_with_condom: false,
            service_oral_without_condom: false,
            service_deep_throat: false,
            service_cum_in_mouth: false,
            service_cum_on_face: false,
            service_cum_on_body: false,
            service_swallow: false,
            service_french_kissing: false,
            service_69_position: false,
            
            // 🍑 ANAL SERVICES (5)
            service_anal_with_condom: false,
            service_anal_without_condom: false,
            service_anal_rimming: false,
            service_finger_ass: false,
            service_toys_ass: false,
            
            // 🎭 ROLE PLAY & EXPERIENCES (3)
            service_girlfriend_experience: false,
            service_pornstar_experience: false,
            service_roleplay: false,
            
            // 🔞 SPECIALTY SERVICES (6)
            service_domination: false,
            service_submission: false,
            service_bondage: false,
            service_spanking: false,
            service_rough_sex: false,
            service_gentle_lovemaking: false,
            
            // 👥 GROUP SERVICES (4)
            service_couples: false,
            service_threesome_ffm: false,
            service_threesome_mfm: false,
            service_group_sex: false,
            
            // 🎨 FETISH & SPECIAL INTERESTS (7)
            service_foot_fetish: false,
            service_lingerie_fetish: false,
            service_high_heels: false,
            service_stockings: false,
            service_leather: false,
            service_latex: false,
            service_uniform_fetish: false,
            
            // 💦 WATER SPORTS (3)
            service_golden_shower_give: false,
            service_golden_shower_receive: false,
            service_squirting: false,
            
            // 🎪 SHOW & PERFORMANCE (6)
            service_striptease: false,
            service_lapdance: false,
            service_erotic_massage: false,
            service_sensual_massage: false,
            service_dancing: false,
            service_singing: false,
            
            // 🔧 TOYS & ACCESSORIES (1)
            service_sex_toys: false,
            
            // Creator Platforms (nested object)
            creator_platforms: {
                onlyfans: '',
                mym: '',
                pornhub: ''
            },
            
            // Pricing
            currency: DEFAULT_CURRENCY,
            service_type_incall: true,
            service_type_outcall: true,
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
            
            // Languages
            languages: {
                language_1: '',
                language_1_level: '',
                language_2: '',
                language_2_level: ''
            }
        },
        
        // 🗣️ Language Choices
        languageChoices: {
            '': 'Select Language',
            'english': 'English',
            'spanish': 'Spanish',
            'french': 'French',
            'german': 'German',
            'italian': 'Italian',
            'portuguese': 'Portuguese',
            'russian': 'Russian',
            'chinese': 'Chinese',
            'japanese': 'Japanese',
            'korean': 'Korean',
            'arabic': 'Arabic',
            'hebrew': 'Hebrew',
            'hindi': 'Hindi',
            'thai': 'Thai',
            'vietnamese': 'Vietnamese',
            'indonesian': 'Indonesian',
            'malay': 'Malay',
            'tagalog': 'Tagalog (Filipino)',
            'dutch': 'Dutch',
            'swedish': 'Swedish',
            'norwegian': 'Norwegian',
            'danish': 'Danish',
            'finnish': 'Finnish',
            'polish': 'Polish',
            'czech': 'Czech',
            'hungarian': 'Hungarian',
            'romanian': 'Romanian',
            'bulgarian': 'Bulgarian',
            'croatian': 'Croatian',
            'serbian': 'Serbian',
            'slovak': 'Slovak',
            'slovenian': 'Slovenian',
            'lithuanian': 'Lithuanian',
            'latvian': 'Latvian',
            'estonian': 'Estonian',
            'greek': 'Greek',
            'turkish': 'Turkish',
            'persian': 'Persian (Farsi)',
            'urdu': 'Urdu',
            'bengali': 'Bengali',
            'punjabi': 'Punjabi',
            'gujarati': 'Gujarati',
            'marathi': 'Marathi',
            'tamil': 'Tamil',
            'telugu': 'Telugu',
            'kannada': 'Kannada',
            'malayalam': 'Malayalam',
            'swahili': 'Swahili',
            'amharic': 'Amharic',
            'hausa': 'Hausa',
            'yoruba': 'Yoruba',
            'igbo': 'Igbo',
            'zulu': 'Zulu',
            'afrikaans': 'Afrikaans',
            'other': 'Other'
        },
        
        levelChoices: {
            '': 'Select Level',
            'native': 'Native',
            'fluent': 'Fluent',
            'intermediate': 'Intermediate',
            'basic': 'Basic'
        },
        
        // Validation
        validationErrors: {},
        
        // Messages
        successMessage: '',
        errorMessage: ''
    };
}

