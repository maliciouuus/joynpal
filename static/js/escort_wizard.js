// Gestion du formulaire wizard
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('wizard-form');
    if (!form) return;

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        try {
            const formData = new FormData(form);
            
            // Récupérer l'URL du formulaire
            const url = form.getAttribute('action') || window.location.pathname;
            
            // Envoyer les données
            const response = await fetch(url, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': getCookie('csrftoken')
                }
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            // Vérifier si la réponse est du JSON
            const contentType = response.headers.get("content-type");
            if (contentType && contentType.indexOf("application/json") !== -1) {
                const data = await response.json();
                
                if (data.status === 'success') {
                    if (data.redirect) {
                        window.location.href = data.redirect;
                    }
                } else {
                    showError(data.message || 'Une erreur est survenue');
                }
            } else {
                // Si ce n'est pas du JSON, c'est probablement le HTML de la prochaine étape
                const html = await response.text();
                document.documentElement.innerHTML = html;
            }

        } catch (error) {
            console.error('Form submission error:', error);
            showError('Une erreur est survenue lors de la soumission du formulaire');
        }
    });
});

// Fonction utilitaire pour récupérer un cookie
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

// Afficher une erreur
function showError(message) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'alert alert-danger alert-dismissible fade show';
    errorDiv.role = 'alert';
    errorDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    const form = document.getElementById('wizard-form');
    form.insertBefore(errorDiv, form.firstChild);
}