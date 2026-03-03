// Système de persistance pour les services
console.log('💾 Système de persistance des services chargé');

class ServicesPersistence {
    constructor() {
        this.storageKey = 'escort_services_data';
        this.servicesSection = document.getElementById('services');
        this.checkboxes = [];
        
        this.init();
    }
    
    init() {
        console.log('💾 Initialisation du système de persistance des services...');
        
        if (!this.servicesSection) {
            console.error('❌ Section services non trouvée');
            return;
        }
        
        // Récupérer tous les checkboxes de services
        this.checkboxes = this.servicesSection.querySelectorAll('input[type="checkbox"]');
        console.log(`📋 ${this.checkboxes.length} checkboxes de services trouvés`);
        
        // Restaurer les données sauvegardées
        this.restoreServices();
        
        // Écouter les changements pour sauvegarder automatiquement
        this.setupAutoSave();
        
        console.log('✅ Système de persistance des services initialisé');
    }
    
    setupAutoSave() {
        this.checkboxes.forEach(checkbox => {
            checkbox.addEventListener('change', () => {
                this.saveServices();
                console.log('💾 Services sauvegardés automatiquement');
            });
        });
    }
    
    saveServices() {
        const servicesData = {
            timestamp: Date.now(),
            services: {}
        };
        
        this.checkboxes.forEach(checkbox => {
            if (checkbox.name) {
                servicesData.services[checkbox.name] = checkbox.checked;
            }
        });
        
        try {
            localStorage.setItem(this.storageKey, JSON.stringify(servicesData));
            console.log('💾 Services sauvegardés dans localStorage');
        } catch (error) {
            console.error('❌ Erreur lors de la sauvegarde:', error);
        }
    }
    
    restoreServices() {
        try {
            const savedData = localStorage.getItem(this.storageKey);
            if (!savedData) {
                console.log('📋 Aucune donnée sauvegardée trouvée');
                return;
            }
            
            const servicesData = JSON.parse(savedData);
            const now = Date.now();
            const maxAge = 24 * 60 * 60 * 1000; // 24 heures
            
            // Vérifier si les données ne sont pas trop anciennes
            if (now - servicesData.timestamp > maxAge) {
                console.log('📋 Données trop anciennes, suppression...');
                this.clearSavedServices();
                return;
            }
            
            console.log('📋 Restauration des services sauvegardés...');
            
            let restoredCount = 0;
            this.checkboxes.forEach(checkbox => {
                if (checkbox.name && servicesData.services.hasOwnProperty(checkbox.name)) {
                    const shouldBeChecked = servicesData.services[checkbox.name];
                    if (checkbox.checked !== shouldBeChecked) {
                        checkbox.checked = shouldBeChecked;
                        restoredCount++;
                        
                        // Déclencher l'événement change pour mettre à jour l'UI
                        const event = new Event('change', { bubbles: true });
                        checkbox.dispatchEvent(event);
                    }
                }
            });
            
            console.log(`✅ ${restoredCount} services restaurés`);
            
            // Mettre à jour la completion de la section
            this.updateServicesCompletion();
            
        } catch (error) {
            console.error('❌ Erreur lors de la restauration:', error);
            this.clearSavedServices();
        }
    }
    
    clearSavedServices() {
        try {
            localStorage.removeItem(this.storageKey);
            console.log('🗑️ Services sauvegardés supprimés');
        } catch (error) {
            console.error('❌ Erreur lors de la suppression:', error);
        }
    }
    
    updateServicesCompletion() {
        // Déclencher la mise à jour de la completion de la section services
        if (typeof updateCompletionStatus === 'function') {
            updateCompletionStatus();
        }
        
        // Ou mettre à jour manuellement
        const servicesSection = document.getElementById('services');
        if (servicesSection) {
            const checkedServices = servicesSection.querySelectorAll('input[type="checkbox"]:checked');
            const hasLanguages = Array.from(checkedServices).some(cb => 
                cb.name && cb.name.includes('languages_spoken')
            );
            const hasOtherServices = Array.from(checkedServices).some(cb => 
                cb.name && (cb.name.includes('provided_services') || cb.name.includes('services_offered_for'))
            );
            
            const percentage = (hasLanguages || hasOtherServices) ? 100 : 0;
            
            // Mettre à jour le statut
            const statusElement = document.getElementById('services-status');
            const desktopNavItem = document.querySelector('[data-section="services"]');
            
            if (statusElement) {
                if (percentage === 100) {
                    statusElement.textContent = 'FINI';
                    statusElement.classList.add('completed');
                } else {
                    statusElement.textContent = percentage + '% FINI';
                    statusElement.classList.remove('completed');
                }
            }
            
            if (desktopNavItem) {
                if (percentage === 100) {
                    desktopNavItem.classList.add('completed');
                } else {
                    desktopNavItem.classList.remove('completed');
                }
            }
            
            console.log(`📊 Section services: ${checkedServices.length} services sélectionnés (${percentage}%)`);
        }
    }
    
    // Méthodes utilitaires
    getSavedServices() {
        try {
            const savedData = localStorage.getItem(this.storageKey);
            return savedData ? JSON.parse(savedData) : null;
        } catch (error) {
            console.error('❌ Erreur lors de la lecture des données:', error);
            return null;
        }
    }
    
    hasSavedData() {
        return this.getSavedServices() !== null;
    }
    
    getServicesSummary() {
        const savedData = this.getSavedServices();
        if (!savedData) return 'Aucune donnée sauvegardée';
        
        const checkedServices = Object.entries(savedData.services)
            .filter(([key, value]) => value === true)
            .map(([key]) => key);
        
        return {
            totalChecked: checkedServices.length,
            services: checkedServices,
            timestamp: new Date(savedData.timestamp).toLocaleString()
        };
    }
}

// Initialiser le système de persistance
let servicesPersistence;

document.addEventListener('DOMContentLoaded', function() {
    servicesPersistence = new ServicesPersistence();
});

// Exposer globalement
window.servicesPersistence = servicesPersistence;

// Fonctions utilitaires globales
window.saveServices = function() {
    if (servicesPersistence) {
        servicesPersistence.saveServices();
    }
};

window.restoreServices = function() {
    if (servicesPersistence) {
        servicesPersistence.restoreServices();
    }
};

window.clearSavedServices = function() {
    if (servicesPersistence) {
        servicesPersistence.clearSavedServices();
    }
};

window.getServicesSummary = function() {
    if (servicesPersistence) {
        return servicesPersistence.getServicesSummary();
    }
    return null;
};

console.log('✅ Système de persistance des services prêt');
console.log('💡 Les services sont sauvegardés automatiquement');
console.log('💡 Utilisez saveServices() pour sauvegarder manuellement');
console.log('💡 Utilisez restoreServices() pour restaurer manuellement');
console.log('💡 Utilisez clearSavedServices() pour supprimer les données');
console.log('💡 Utilisez getServicesSummary() pour voir les services sauvegardés'); 