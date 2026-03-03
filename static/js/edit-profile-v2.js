// === SECTION LOADING ===
function loadSection(sectionName) {
    // Get escort ID from URL
    const urlParams = new URLSearchParams(window.location.search);
    const escortId = window.location.pathname.split('/').filter(Boolean).pop();
    
    // Show loading state
    const formContainer = document.getElementById('formContainer');
    formContainer.innerHTML = '<div class="loading">Loading section</div>';
    formContainer.classList.add('active');

    // Remove active class from all cards
    document.querySelectorAll('.section-card').forEach(card => {
        card.classList.remove('active');
    });

    // Add active class to clicked card
    document.querySelector(`.section-card[onclick="loadSection('${sectionName}')"]`).classList.add('active');

    // Fetch form content
    fetch(`/private-area/load-section/${sectionName}/?escort_id=${escortId}`)
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.text();
        })
        .then(html => {
            formContainer.innerHTML = html;
            
            // Initialize form validation
            initializeFormValidation();
            
            // Scroll to form if not in view
            if (!isElementInViewport(formContainer)) {
                formContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        })
        .catch(error => {
            formContainer.innerHTML = `
                <div class="error">
                    <i class="fas fa-exclamation-circle"></i>
                    Error loading form: ${error.message}
                    <button onclick="loadSection('${sectionName}')" class="btn btn-sm btn-outline-primary mt-2">
                        <i class="fas fa-sync"></i> Try Again
                    </button>
                </div>
            `;
        });
}

// === FORM VALIDATION ===
function initializeFormValidation() {
    const form = document.querySelector('.section-form form');
    if (!form) return;

    form.addEventListener('submit', function(e) {
        e.preventDefault();
        
        if (validateForm(form)) {
            saveForm(form);
        }
    });
}

function validateForm(form) {
    let isValid = true;
    
    // Reset validation state
    form.querySelectorAll('.is-invalid').forEach(el => {
        el.classList.remove('is-invalid');
    });
    
    // Validate required fields
    form.querySelectorAll('[required]').forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            isValid = false;
        }
    });
    
    // Validate specific fields based on type
    form.querySelectorAll('[data-validate]').forEach(field => {
        const validationType = field.dataset.validate;
        const value = field.value.trim();
        
        switch (validationType) {
            case 'age':
                if (!validateAge(value)) {
                    field.classList.add('is-invalid');
                    isValid = false;
                }
                break;
            case 'email':
                if (!validateEmail(value)) {
                    field.classList.add('is-invalid');
                    isValid = false;
                }
                break;
            case 'phone':
                if (!validatePhone(value)) {
                    field.classList.add('is-invalid');
                    isValid = false;
                }
                break;
        }
    });
    
    return isValid;
}

// === FORM SUBMISSION ===
function saveForm(form) {
    const submitBtn = form.querySelector('[type="submit"]');
    const originalBtnText = submitBtn.innerHTML;
    const sectionName = form.dataset.section;
    
    // Show loading state
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Saving...';
    
    // Get form data
    const formData = new FormData(form);
    formData.append('escort_id', window.location.pathname.split('/').filter(Boolean).pop());
    
    // Send request
    fetch(`/private-area/save-section/${sectionName}/`, {
        method: 'POST',
        body: formData,
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('Success', data.message, 'success');
            updateSectionStatus(sectionName, data.section_status);
            updateProgress(data.completion_percentage);
        } else {
            showToast('Error', data.message, 'error');
            if (data.errors) {
                displayFormErrors(form, data.errors);
            }
        }
    })
    .catch(error => {
        showToast('Error', 'Failed to save changes. Please try again.', 'error');
    })
    .finally(() => {
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalBtnText;
    });
}

// === HELPERS ===
function isElementInViewport(el) {
    const rect = el.getBoundingClientRect();
    return (
        rect.top >= 0 &&
        rect.left >= 0 &&
        rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
        rect.right <= (window.innerWidth || document.documentElement.clientWidth)
    );
}

function validateAge(value) {
    const age = parseInt(value);
    return !isNaN(age) && age >= 18 && age <= 99;
}

function validateEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function validatePhone(phone) {
    return /^\+?[\d\s-]{8,}$/.test(phone);
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function showToast(title, message, type) {
    // You can implement this using your preferred toast library
    // For example, using Bootstrap's toast component
    console.log(`${title}: ${message} (${type})`);
}

function updateSectionStatus(sectionName, status) {
    const card = document.querySelector(`.section-card[onclick="loadSection('${sectionName}')"]`);
    const statusIcon = card.querySelector('.status-icon');
    const statusText = card.querySelector('.section-status span');
    
    statusIcon.className = `status-icon ${status}`;
    statusIcon.innerHTML = status === 'completed' ? 
        '<i class="fas fa-check"></i>' : 
        (status === 'pending' ? '<i class="fas fa-clock"></i>' : '<i class="fas fa-exclamation"></i>');
    
    statusText.textContent = status.charAt(0).toUpperCase() + status.slice(1);
}

function updateProgress(percentage) {
    const progressFill = document.querySelector('.progress-fill');
    const progressText = document.querySelector('.progress-percentage');
    
    progressFill.style.width = `${percentage}%`;
    progressText.textContent = `${Math.round(percentage)}%`;
}

function displayFormErrors(form, errors) {
    Object.entries(errors).forEach(([fieldName, errorMessages]) => {
        const field = form.querySelector(`[name="${fieldName}"]`);
        if (field) {
            field.classList.add('is-invalid');
            
            // Create or update error message
            let feedback = field.nextElementSibling;
            if (!feedback || !feedback.classList.contains('invalid-feedback')) {
                feedback = document.createElement('div');
                feedback.className = 'invalid-feedback';
                field.parentNode.insertBefore(feedback, field.nextSibling);
            }
            feedback.textContent = errorMessages[0]; // Show first error message
        }
    });
} 