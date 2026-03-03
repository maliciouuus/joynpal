// Système de validation pour le formulaire escort

// Fonction pour obtenir le token CSRF
function getCSRFToken() {
    let csrftoken = document.querySelector('[name=csrfmiddlewaretoken]');
    if (!csrftoken) {
        console.error('CSRF token not found');
        return null;
    }
    return csrftoken.value;
}

// Configuration globale pour jQuery AJAX
$.ajaxSetup({
    beforeSend: function(xhr, settings) {
        if (!this.crossDomain) {
            xhr.setRequestHeader("X-CSRFToken", getCSRFToken());
        }
    }
});

const formValidation = {
    // Validation de la section Basic Info
    validateBasicInfo: function() {
        const data = {
            escort_name: $('#id_escort_name').val(),
            age: $('#id_age').val(),
            nationality: $('#id_nationality').val(),
            gender: $('#id_gender').val(),
            ethnicity: $('#id_ethnicity').val()
        };
        
        // Vérifier les champs requis
        if (!data.escort_name || !data.age || !data.nationality || !data.gender || !data.ethnicity) {
            return {
                isValid: false,
                errors: ['Please fill in all required fields']
            };
        }
        
        // Sauvegarder dans le draft
        this.saveDraft('basic', data);
        
        return {
            isValid: true,
            data: data
        };
    },

    // Validation de la section Appearance
    validateAppearance: function() {
        const data = {
            height: $('#id_height').val(),
            weight: $('#id_weight').val(),
            hair_color: $('#id_hair_color').val(),
            eye_color: $('#id_eye_color').val(),
            breast: $('#id_breast').val(),
            cup_size: $('#id_cup_size').val()
        };
        
        // Vérifier au moins 3 caractéristiques physiques
        const filledFields = Object.values(data).filter(val => val).length;
        if (filledFields < 3) {
            return {
                isValid: false,
                errors: ['Please fill in at least 3 physical characteristics']
            };
        }
        
        // Sauvegarder dans le draft
        this.saveDraft('appearance', data);
        
        return {
            isValid: true,
            data: data
        };
    },

    // Validation de la section Media
    validateMedia: function() {
        const photos = $('.photo-preview-item').length;
        const video = $('#videoPlayer').attr('src');
        
        // Vérifier le minimum de photos requis
        if (photos < 3) {
            return {
                isValid: false,
                errors: ['Please upload at least 3 photos']
            };
        }
        
        const data = {
            photos_count: photos,
            has_video: !!video
        };
        
        // Sauvegarder dans le draft
        this.saveDraft('media', data);
        
        return {
            isValid: true,
            data: data
        };
    },

    // Validation de la section Services
    validateServices: function() {
        const services = $('input[name="provided_services"]:checked').map(function() {
            return $(this).val();
        }).get();
        
        const languages = $('input[name="languages_spoken"]:checked').map(function() {
            return $(this).val();
        }).get();
        
        // Vérifier au moins un service et une langue
        if (services.length === 0 || languages.length === 0) {
            return {
                isValid: false,
                errors: ['Please select at least one service and one language']
            };
        }
        
        const data = {
            services: services,
            languages: languages
        };
        
        // Sauvegarder dans le draft
        this.saveDraft('services', data);
        
        return {
            isValid: true,
            data: data
        };
    },

    // Validation de la section Contact
    validateContact: function() {
        const data = {
            phone: $('#id_phone_number').val(),
            indicatif: $('#id_indicatif').val(),
            whatsapp: $('#id_whatsapp').is(':checked'),
            telegram: $('#id_telegram').is(':checked'),
            viber: $('#id_viber').is(':checked')
        };
        
        // Vérifier au moins un moyen de contact
        const hasPhone = data.phone && data.indicatif;
        const hasMessenger = data.whatsapp || data.telegram || data.viber;
        
        if (!hasPhone && !hasMessenger) {
            return {
                isValid: false,
                errors: ['Please provide at least one contact method']
            };
        }
        
        // Sauvegarder dans le draft
        this.saveDraft('contact', data);
        
        return {
            isValid: true,
            data: data
        };
    },

    // Validation de la section Location
    validateLocation: function() {
        const data = {
            country: $('#id_country').val(),
            city: $('#id_city').val()
        };
        
        // Vérifier pays et ville
        if (!data.country || !data.city) {
            return {
                isValid: false,
                errors: ['Please select both country and city']
            };
        }
        
        // Sauvegarder dans le draft
        this.saveDraft('location', data);
        
        return {
            isValid: true,
            data: data
        };
    },

    // Validation de la section Pricing
    validatePricing: function() {
        const data = {
            incall_1hour: $('#id_incall_1hour').val(),
            outcall_1hour: $('#id_outcall_1hour').val(),
            currency: $('#id_currency').val()
        };
        
        // Vérifier au moins un tarif
        if (!data.incall_1hour && !data.outcall_1hour) {
            return {
                isValid: false,
                errors: ['Please provide at least one hourly rate']
            };
        }
        
        // Sauvegarder dans le draft
        this.saveDraft('pricing', data);
        
        return {
            isValid: true,
            data: data
        };
    },

    // Sauvegarder les données dans le draft
    saveDraft: function(section, data) {
        const csrftoken = getCSRFToken();
        if (!csrftoken) {
            console.error('Cannot save draft: CSRF token not found');
            return;
        }
        
        $.ajax({
            url: '/api/save-escort-draft/',
            method: 'POST',
            headers: {
                'X-CSRFToken': csrftoken
            },
            data: {
                section: section,
                data: JSON.stringify(data)
            },
            success: function(response) {
                console.log(`✅ ${section} draft saved:`, response);
                // Mettre à jour l'indicateur de progression
                updateSectionStatus(section, true);
            },
            error: function(error) {
                console.error(`❌ Error saving ${section} draft:`, error);
                showError(`Failed to save ${section} draft`);
            }
        });
    },

    // Valider une section spécifique
    validateSection: function(section) {
        switch(section) {
            case 'basic':
                return this.validateBasicInfo();
            case 'appearance':
                return this.validateAppearance();
            case 'media':
                return this.validateMedia();
            case 'services':
                return this.validateServices();
            case 'contact':
                return this.validateContact();
            case 'location':
                return this.validateLocation();
            case 'pricing':
                return this.validatePricing();
            default:
                return { isValid: false, errors: ['Invalid section'] };
        }
    }
};

// Gestionnaire d'événements pour la navigation entre sections
function handleSectionNavigation(currentSection, nextSection) {
    const validation = formValidation.validateSection(currentSection);
    
    if (validation.isValid) {
        showSection(nextSection);
        updateProgress();
    } else {
        showErrors(validation.errors);
    }
}

// Mettre à jour la barre de progression
function updateProgress() {
    const totalSections = 7; // Nombre total de sections
    const completedSections = $('.section-nav-item.completed').length;
    const progress = (completedSections / totalSections) * 100;
    
    $('.progress-bar').css('width', progress + '%');
}

// Afficher les erreurs
function showErrors(errors) {
    const errorContainer = $('#error-container');
    errorContainer.empty();
    
    errors.forEach(error => {
        errorContainer.append(`<div class="alert alert-danger">${error}</div>`);
    });
    
    errorContainer.show();
}

// Initialisation
$(document).ready(function() {
    // Vérifier que le token CSRF est présent
    const csrftoken = getCSRFToken();
    if (!csrftoken) {
        console.error('CSRF token not found in the page');
        showError('Security token not found. Please refresh the page.');
        return;
    }

    // Gestionnaire pour le bouton Next
    $('#nextBtn').click(function() {
        const currentSection = $('.form-section.active').attr('id');
        const nextSection = sections[sections.indexOf(currentSection) + 1];
        handleSectionNavigation(currentSection, nextSection);
    });
    
    // Gestionnaire pour le bouton Previous
    $('#prevBtn').click(function() {
        const currentSection = $('.form-section.active').attr('id');
        const prevSection = sections[sections.indexOf(currentSection) - 1];
        showSection(prevSection);
    });
    
    // Gestionnaire pour la soumission du formulaire
    $('#escortForm').submit(function(e) {
        e.preventDefault();
        
        // Valider toutes les sections
        let allValid = true;
        let errors = [];
        
        sections.forEach(section => {
            const validation = formValidation.validateSection(section);
            if (!validation.isValid) {
                allValid = false;
                errors = errors.concat(validation.errors);
            }
        });
        
        if (allValid) {
            // Vérifier que le token CSRF est présent dans le formulaire
            if (!this.querySelector('[name=csrfmiddlewaretoken]')) {
                const csrfInput = document.createElement('input');
                csrfInput.type = 'hidden';
                csrfInput.name = 'csrfmiddlewaretoken';
                csrfInput.value = csrftoken;
                this.appendChild(csrfInput);
            }
            
            // Soumettre le formulaire avec le token CSRF
            const formData = new FormData(this);
            formData.append('csrfmiddlewaretoken', csrftoken);
            
            $.ajax({
                url: this.action,
                method: 'POST',
                data: formData,
                processData: false,
                contentType: false,
                headers: {
                    'X-CSRFToken': csrftoken
                },
                success: function(response) {
                    window.location.href = response.redirect || '/private-area/manage-profiles/';
                },
                error: function(error) {
                    console.error('Form submission error:', error);
                    showErrors(['An error occurred while submitting the form. Please try again.']);
                }
            });
        } else {
            showErrors(errors);
        }
    });
}); 