// 🦄 UNICORN CONFIG - Configuration & Constants
// All static configuration data for the Unicorn profile builder

export const SECTIONS_CONFIG = [
    {
        id: 'basic',
        title: 'Basic Information',
        icon: '👤',
        description: 'Your personal information and main details',
        completed: false
    },
    {
        id: 'media',
        title: 'Media Gallery',
        icon: '📸',
        description: 'Upload your photos and videos to showcase your beauty',
        completed: false
    },
    {
        id: 'contact',
        title: 'Contact Information',
        icon: '📞',
        description: 'How clients can reach you',
        completed: false
    },
    {
        id: 'location',
        title: 'Location',
        icon: '📍',
        description: 'Where you are located',
        completed: false
    },
    {
        id: 'services',
        title: 'Services Offered',
        icon: '🎯',
        description: 'What services do you provide?',
        completed: false
    },
    {
        id: 'pricing',
        title: 'Pricing & Rates',
        icon: '💰',
        description: 'Set your rates for different durations',
        completed: false
    },
    {
        id: 'languages',
        title: 'Languages',
        icon: '🗣️',
        description: 'Languages you speak with clients',
        completed: false
    },
    {
        id: 'creator',
        title: 'Creator Platforms',
        icon: '🎬',
        description: 'Add your creator profiles to get verified',
        completed: false
    },
    {
        id: 'video',
        title: 'Video Profile',
        icon: '🎥',
        description: 'Upload a video of yourself to boost your profile',
        completed: false
    },
    {
        id: 'verification',
        title: 'Profile Verification',
        icon: '✅',
        description: 'Verify your profile with ID card',
        completed: false
    },
];

export const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

export const BIRTH_YEARS = Array.from({length: 55}, (_, i) => 1970 + i);

export const PRICING_DURATIONS = [
    { key: '30min', label: '30 min' },
    { key: '1hour', label: '1 hour' },
    { key: '2hours', label: '2 hours' },
    { key: '3hours', label: '3 hours' },
    { key: '6hours', label: '6 hours' },
    { key: '12hours', label: '12 hours' },
    { key: '24hours', label: '24 hours' }
];

// Districts by city (for Israel - can be extended)
export const CITY_DISTRICTS = {
    'Tel Aviv': ['City Center', 'North Tel Aviv', 'South Tel Aviv', 'Jaffa', 'Neve Tzedek', 'Florentin', 'Rothschild Boulevard', 'Dizengoff', 'Ramat Aviv'],
    'Jerusalem': ['City Center', 'Old City', 'West Jerusalem', 'East Jerusalem', 'Talpiot', 'German Colony', 'Nachlaot', 'Rehavia', 'Mea Shearim'],
    'Haifa': ['Hadar', 'Carmel Center', 'German Colony', 'Bat Galim', 'Neve Sha\'anan', 'Kiryat Haim', 'Kiryat Motzkin'],
    'Beer Sheva': ['Old City', 'Ramot', 'Neve Noy', 'Dalet', 'Gimmel', 'Bet', 'Alef'],
    'Netanya': ['City Center', 'Kiryat Hasharon', 'Ramat Poleg', 'Ir Yamim', 'Kiryat Nordau'],
    'Ashdod': ['City Center', 'Marina', 'Rova Gimmel', 'Rova Dalet', 'Rova Hey', 'Rova Vav'],
    'Petah Tikva': ['City Center', 'Kiryat Aryeh', 'Segula', 'Neve Oz', 'Kfar Ganim'],
    'Rishon LeZion': ['City Center', 'West Rishon', 'East Rishon', 'Neve Eliezer', 'Shikunei Dan'],
    'Herzliya': ['Herzliya Pituach', 'City Center', 'Neve Amal', 'Neve Israel', 'Nof Yam'],
    'Ramat Gan': ['City Center', 'Diamond Exchange', 'Ramat Chen', 'Neve Yehoshua', 'Tel Binyamin'],
    'Eilat': ['City Center', 'North Beach', 'Marina', 'Neve Midbar', 'Shikun Gimmel']
};

// Validation rules for form fields
export const VALIDATION_RULES = {
    escort_name: {
        required: true,
        minLength: 2,
        maxLength: 50,
        message: 'Name must be 2-50 characters'
    },
    age: {
        required: true,
        min: 18,
        max: 99,
        message: 'Age must be between 18 and 99'
    },
    gender: {
        required: true,
        message: 'Please select a gender'
    },
    height: {
        required: false,
        min: 140,
        max: 220,
        message: 'Height must be between 140-220 cm'
    },
    weight: {
        required: false,
        min: 40,
        max: 150,
        message: 'Weight must be between 40-150 kg'
    },
    phone: {
        required: false,
        pattern: /^\+?[0-9\s\-()]+$/,
        minLength: 10,
        maxLength: 20,
        message: 'Invalid phone number format'
    },
    website: {
        required: false,
        pattern: /^(https?:\/\/)?([\da-z\.-]+)\.([a-z\.]{2,6})([\/\w \.-]*)*\/?$/,
        message: 'Invalid website URL'
    },
    email: {
        required: false,
        pattern: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
        message: 'Invalid email address'
    },
    price_30min: {
        required: false,
        min: 0,
        max: 100000,
        message: 'Price must be a positive number'
    },
    // Add more validation rules as needed
};

// Image validation constraints
export const IMAGE_CONSTRAINTS = {
    minWidth: 800,
    minHeight: 600,
    maxFileSize: 10 * 1024 * 1024, // 10MB
    acceptedFormats: ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']
};

// Video validation constraints
export const VIDEO_CONSTRAINTS = {
    maxDuration: 60, // seconds
    maxFileSize: 100 * 1024 * 1024, // 100MB
    acceptedFormats: ['video/mp4', 'video/webm', 'video/quicktime']
};

// API endpoints
export const API_ENDPOINTS = {
    profile: '/api/unicorn/profile/',
    sections: '/api/unicorn/sections/',
    media: '/api/unicorn/media/',
    mediaReorder: '/api/unicorn/media/reorder/',
    countries: '/api/countries/',
    cities: '/api/cities/',
    districts: '/api/districts/'
};

// Default currency
export const DEFAULT_CURRENCY = 'Roses';

// Progress colors
export const PROGRESS_COLORS = {
    complete: '#10b981',    // Green
    inProgress: '#f59e0b',  // Orange
    notStarted: '#ef4444'   // Red
};

