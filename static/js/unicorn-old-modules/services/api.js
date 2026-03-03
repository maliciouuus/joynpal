// 🦄 UNICORN API - Centralized API Client
// All API calls for the Unicorn profile builder

import { getCSRFToken } from './helpers.js';

/**
 * Base API configuration
 */
const API_BASE = '/api/unicorn';
const DEFAULT_TIMEOUT = 10000; // 10 seconds

/**
 * UnicornAPI - Centralized API client with error handling
 */
export class UnicornAPI {
    constructor() {
        this.baseURL = API_BASE;
        this.timeout = DEFAULT_TIMEOUT;
    }
    
    /**
     * Make an API request with error handling and retry logic
     * @param {string} endpoint - API endpoint
     * @param {Object} options - Fetch options
     * @param {number} retries - Number of retries (default: 3)
     * @returns {Promise<Object>} Response data
     */
    async request(endpoint, options = {}, retries = 3) {
        const controller = new AbortController();
        const timeout = setTimeout(() => controller.abort(), this.timeout);
        
        const url = endpoint.startsWith('http') ? endpoint : `${this.baseURL}${endpoint}`;
        
        for (let attempt = 1; attempt <= retries; attempt++) {
            try {
                const response = await fetch(url, {
                    ...options,
                    signal: controller.signal,
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCSRFToken(),
                        ...options.headers
                    }
                });
                
                clearTimeout(timeout);
                
                // Handle non-JSON responses
                const contentType = response.headers.get('content-type');
                if (!contentType || !contentType.includes('application/json')) {
                    throw new Error('Server returned non-JSON response');
                }
                
                const data = await response.json();
                
                if (!response.ok) {
                    throw new Error(data.message || data.error || `HTTP ${response.status}`);
                }
                
                return data;
                
            } catch (error) {
                if (attempt === retries) {
                    // Last attempt failed
                    if (error.name === 'AbortError') {
                        throw new Error('Request timeout. Please check your connection.');
                    }
                    throw error;
                }
                
                // Retry with exponential backoff
                console.warn(`⚠️ Attempt ${attempt} failed, retrying...`);
                await new Promise(r => setTimeout(r, 1000 * attempt));
            }
        }
    }
    
    /**
     * Load profile data
     * @param {number} profileId - Profile ID (optional)
     * @returns {Promise<Object>} Profile data
     */
    async loadProfile(profileId = null) {
        const endpoint = profileId ? `/profile/?id=${profileId}` : '/profile/';
        return this.request(endpoint, { method: 'GET' });
    }
    
    /**
     * Save section data
     * @param {string} sectionId - Section ID (basic, contact, location, etc.)
     * @param {Object} data - Section data
     * @returns {Promise<Object>} Save response
     */
    async saveSection(sectionId, data) {
        const endpoints = {
            'basic': '/sections/basic-info/',
            'basic_info': '/sections/basic-info/',
            'contact': '/sections/contact-info/',
            'contact_info': '/sections/contact-info/',
            'location': '/sections/location/',
            'services': '/sections/services/',
            'pricing': '/sections/pricing/',
            'languages': '/sections/languages/',
            'creator': '/sections/creator/',
            'availability': '/sections/availability/',
            'media': '/media/',
            'video': '/media/',
            'verification': '/media/'
        };
        
        const endpoint = endpoints[sectionId];
        
        if (!endpoint) {
            throw new Error(`Unknown section: ${sectionId}`);
        }
        
        console.log(`💾 API: Saving section "${sectionId}" to ${this.baseURL}${endpoint}`);
        
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    /**
     * Upload media file (photo or video)
     * @param {File} file - The file to upload
     * @param {string} mediaType - Type: 'photo' or 'video'
     * @param {string} photoType - For photos: 'profile' or 'gallery'
     * @param {Function} onProgress - Progress callback (optional)
     * @returns {Promise<Object>} Upload response
     */
    async uploadMedia(file, mediaType, photoType = 'gallery', onProgress = null) {
        return new Promise((resolve, reject) => {
            const formData = new FormData();
            formData.append('file', file);
            formData.append('media_type', mediaType);
            if (mediaType === 'photo') {
                formData.append('photo_type', photoType);
            }
            
            const xhr = new XMLHttpRequest();
            
            // Progress tracking
            if (onProgress) {
                xhr.upload.addEventListener('progress', (e) => {
                    if (e.lengthComputable) {
                        const percentage = Math.round((e.loaded / e.total) * 100);
                        onProgress(percentage);
                    }
                });
            }
            
            // Success
            xhr.addEventListener('load', () => {
                if (xhr.status === 200) {
                    try {
                        const result = JSON.parse(xhr.responseText);
                        resolve(result);
                    } catch (error) {
                        reject(new Error('Invalid JSON response'));
                    }
                } else {
                    try {
                        const error = JSON.parse(xhr.responseText);
                        reject(new Error(error.message || `Upload failed: ${xhr.status}`));
                    } catch {
                        reject(new Error(`Upload failed: ${xhr.status}`));
                    }
                }
            });
            
            // Error
            xhr.addEventListener('error', () => {
                reject(new Error('Network error during upload'));
            });
            
            // Abort
            xhr.addEventListener('abort', () => {
                reject(new Error('Upload cancelled'));
            });
            
            xhr.open('POST', `${this.baseURL}/media/`);
            xhr.setRequestHeader('X-CSRFToken', getCSRFToken());
            xhr.send(formData);
        });
    }
    
    /**
     * Delete media
     * @param {number} mediaId - Media ID
     * @returns {Promise<Object>} Delete response
     */
    async deleteMedia(mediaId) {
        return this.request(`/media/${mediaId}/`, {
            method: 'DELETE'
        });
    }
    
    /**
     * Reorder photos
     * @param {Array<number>} photoIds - Array of photo IDs in new order
     * @returns {Promise<Object>} Reorder response
     */
    async reorderPhotos(photoIds) {
        return this.request('/media/reorder/', {
            method: 'POST',
            body: JSON.stringify({ photo_ids: photoIds })
        });
    }
    
    /**
     * Load countries
     * @returns {Promise<Array>} List of countries
     */
    async loadCountries() {
        return this.request('/api/countries/', { method: 'GET' });
    }
    
    /**
     * Load cities for a country
     * @param {number} countryId - Country ID
     * @returns {Promise<Array>} List of cities
     */
    async loadCities(countryId) {
        return this.request(`/api/cities/?country=${countryId}`, { method: 'GET' });
    }
    
    /**
     * Load districts for a city
     * @param {number} cityId - City ID
     * @returns {Promise<Array>} List of districts
     */
    async loadDistricts(cityId) {
        return this.request(`/api/districts/?city=${cityId}`, { method: 'GET' });
    }
    
    /**
     * Save draft (for auto-save)
     * @param {Object} draftData - Draft data
     * @returns {Promise<Object>} Save response
     */
    async saveDraft(draftData) {
        return this.request('/draft/', {
            method: 'POST',
            body: JSON.stringify(draftData)
        });
    }
    
    /**
     * Load draft
     * @returns {Promise<Object>} Draft data
     */
    async loadDraft() {
        return this.request('/draft/', { method: 'GET' });
    }
    
    /**
     * Delete draft
     * @returns {Promise<Object>} Delete response
     */
    async deleteDraft() {
        return this.request('/draft/', { method: 'DELETE' });
    }
}

// Export singleton instance
export const api = new UnicornAPI();

// Export class for testing
export default UnicornAPI;

