// 🦄 UNICORN USE LOCATION - Location Management Composable
// Handles countries, cities, districts selection

import { api } from '../services/api.js';

/**
 * useLocation - Composable for location management
 * @returns {Object} Location management methods
 */
export function useLocation() {
    return {
        /**
         * Load all available countries
         */
        async loadCountries() {
            try {
                console.log('🌍 Loading countries...');
                const data = await api.loadCountries();
                
                if (data.success) {
                    this.availableCountries = data.countries;
                    console.log('✅ Loaded', data.countries.length, 'countries');
                    
                    // If country already selected, load its cities
                    if (this.formData.location.country) {
                        await this.onCountryChange();
                    }
                } else {
                    console.error('❌ Error loading countries:', data.error);
                }
            } catch (error) {
                console.error('❌ Failed to load countries:', error);
            }
        },
        
        /**
         * Handle country change event
         */
        async onCountryChange() {
            console.log('🌍 Country changed to:', this.formData.location.country);
            
            // Reset cities and districts
            this.availableCities = [];
            this.availableDistricts = [];
            this.selectedDistricts = [];
            this.formData.location.city = '';
            this.formData.location.district_1 = '';
            this.formData.location.district_2 = '';
            
            if (!this.formData.location.country) return;
            
            // Load cities for this country
            try {
                const data = await api.loadCities(this.formData.location.country);
                
                if (data.success) {
                    this.availableCities = data.cities;
                    console.log('✅ Loaded', data.cities.length, 'cities');
                } else {
                    console.error('❌ Error loading cities:', data.error);
                }
            } catch (error) {
                console.error('❌ Failed to load cities:', error);
            }
        },
        
        /**
         * Handle city change event
         */
        async onCityChange() {
            console.log('🏙️ City changed to:', this.formData.location.city);
            
            // Reset districts
            this.availableDistricts = [];
            this.selectedDistricts = [];
            this.formData.location.district_1 = '';
            this.formData.location.district_2 = '';
            
            if (!this.formData.location.city || !this.formData.location.country) return;
            
            // Load districts for this city
            try {
                const data = await api.loadDistricts(this.formData.location.city);
                
                if (data.success) {
                    this.availableDistricts = data.districts;
                    console.log('✅ Loaded', data.districts.length, 'districts');
                } else {
                    console.error('❌ Error loading districts:', data.error);
                }
            } catch (error) {
                console.error('❌ Failed to load districts:', error);
            }
        },
        
        /**
         * Toggle district selection (max 2)
         * @param {Object} district - District object
         */
        toggleDistrict(district) {
            if (this.isDistrictSelected(district)) {
                this.removeDistrict(district);
            } else if (this.selectedDistricts.length < 2) {
                this.selectedDistricts.push(district);
                this.updateDistrictFields();
            }
        },
        
        /**
         * Remove district from selection
         * @param {Object} district - District object
         */
        removeDistrict(district) {
            const index = this.selectedDistricts.indexOf(district);
            if (index > -1) {
                this.selectedDistricts.splice(index, 1);
                this.updateDistrictFields();
            }
        },
        
        /**
         * Check if district is selected
         * @param {Object} district - District object
         * @returns {boolean}
         */
        isDistrictSelected(district) {
            return this.selectedDistricts.includes(district);
        },
        
        /**
         * Update form data with selected districts
         */
        updateDistrictFields() {
            this.formData.location.district_1 = this.selectedDistricts[0] || '';
            this.formData.location.district_2 = this.selectedDistricts[1] || '';
        },
        
        /**
         * Get district name from code
         * @param {string} districtCode - District code
         * @returns {string} District name
         */
        getDistrictName(districtCode) {
            const district = this.availableDistricts.find(d => d.code === districtCode);
            return district ? district.name : districtCode;
        }
    };
}

