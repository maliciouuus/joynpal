/**
 * 🦄 MANAGE PROFILES - JavaScript avec système de traduction
 * 
 * Utilise le système de traduction modulaire pour internationalisation
 * Usage: t('key') pour obtenir la traduction
 */

// Helper function pour traductions (déjà défini dans translation_script)
function t(key, fallback = '') {
    return window.translations && window.translations[key] || fallback || key;
}

/**
 * Show beautiful startup-style notification
 */
function showNotification(title, message, type = 'info') {
    // Remove existing notification if any
    const existing = document.querySelector('.startup-notification');
    if (existing) {
        existing.remove();
    }
    
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `startup-notification ${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <div class="notification-header">
                <span class="notification-title">${title}</span>
                <button class="notification-close" onclick="this.parentElement.parentElement.parentElement.remove()">×</button>
            </div>
            <div class="notification-message">${message}</div>
            <div class="notification-progress"></div>
        </div>
    `;
    
    // Add to body
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => notification.classList.add('show'), 10);
    
    // Auto remove after 5 seconds (unless it's a redirect)
    if (!message.toLowerCase().includes('redirect')) {
        setTimeout(() => {
            notification.classList.remove('show');
            setTimeout(() => notification.remove(), 300);
        }, 5000);
    }
}

// === TOOLTIPS ===
document.addEventListener('DOMContentLoaded', function() {
    
    // Add tooltips to badges
    addTooltips();
    
    // Initialize upgrade modal
    initializeUpgradeModal();
    
    // Add copy link functionality
    initializeCopyLink();
    
    // Add share functionality
    initializeShare();
    
});

/**
 * Add tooltips to all elements
 */
function addTooltips() {
    // Unicorn badges
    document.querySelectorAll('.profile-badge').forEach(badge => {
        if (badge.textContent.includes('Unicorn')) {
            badge.title = t('unicorn_badge_tooltip');
        } else if (badge.textContent.includes('Legacy')) {
            badge.title = t('legacy_badge_tooltip');
        }
    });
    
    // Subscription badges
    document.querySelectorAll('.subscription-badge').forEach(badge => {
        badge.title = t('subscription_badge_tooltip');
    });
    
    // Status tooltips
    document.querySelectorAll('.profile-stat-value').forEach(stat => {
        const text = stat.textContent.trim();
        if (text.includes('Active') || text.includes('Actif') || text.includes('פעיל')) {
            stat.title = t('status_active_tooltip');
        } else if (text.includes('Inactive') || text.includes('Inactif') || text.includes('לא פעיל')) {
            stat.title = t('status_inactive_tooltip');
        }
    });
}

/**
 * Open upgrade modal
 */
function openUpgradeModal(profileId, currentPlan) {
    const modal = document.getElementById('upgradeModal');
    if (modal) {
        modal.style.display = 'flex';
        modal.dataset.profileId = profileId;
        modal.dataset.currentPlan = currentPlan;
        
        // Highlight current plan
        document.querySelectorAll('.upgrade-plan-card').forEach(card => {
            card.classList.remove('current-plan');
        });
        
        const currentCard = document.querySelector(`.upgrade-plan-card[data-plan="${currentPlan}"]`);
        if (currentCard) {
            currentCard.classList.add('current-plan');
        }
    }
}

/**
 * Close upgrade modal
 */
function closeUpgradeModal() {
    const modal = document.getElementById('upgradeModal');
    if (modal) {
        modal.style.display = 'none';
    }
}

/**
 * Initialize upgrade modal functionality
 */
function initializeUpgradeModal() {
    // Billing toggle
    const billingBtns = document.querySelectorAll('.billing-btn');
    billingBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            // Remove active from all
            billingBtns.forEach(b => b.classList.remove('active'));
            // Add to clicked
            this.classList.add('active');
            
            const cycle = this.dataset.cycle;
            toggleBillingCycle(cycle);
        });
    });
}

/**
 * Toggle billing cycle (monthly/yearly)
 */
function toggleBillingCycle(cycle) {
    const monthlyPrices = document.querySelectorAll('.monthly-price, .monthly-period');
    const yearlyPrices = document.querySelectorAll('.yearly-price, .yearly-period');
    
    if (cycle === 'monthly') {
        monthlyPrices.forEach(el => el.style.display = 'inline');
        yearlyPrices.forEach(el => el.style.display = 'none');
    } else {
        monthlyPrices.forEach(el => el.style.display = 'none');
        yearlyPrices.forEach(el => el.style.display = 'inline');
    }
}

// 🔒 Variable globale pour empêcher les doubles clics
let isUpgrading = false;

/**
 * Select plan
 */
function selectPlan(planType, planId) {
    // 🛡️ PROTECTION CONTRE LES DOUBLES CLICS
    if (isUpgrading) {
        console.log('⚠️ Upgrade already in progress, ignoring click');
        return;
    }
    
    const modal = document.getElementById('upgradeModal');
    const profileId = modal.dataset.profileId;
    const billingCycle = document.querySelector('.billing-btn.active').dataset.cycle;
    
    // Validate required fields
    if (!profileId || !planId || !billingCycle) {
        console.error('Missing required fields:', { profileId, planId, billingCycle });
        showNotification('❌ Error', 'Missing required information. Please refresh the page.', 'error');
        return;
    }
    
    // 🔒 MARQUER COMME EN COURS
    isUpgrading = true;
    
    // Show loading (no confirmation needed - direct upgrade)
    const btn = event.target;
    const originalText = btn.textContent;
    btn.disabled = true;
    btn.style.opacity = '0.6';
    btn.style.cursor = 'not-allowed';
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
    
    // 🔒 DÉSACTIVER TOUS LES AUTRES BOUTONS AUSSI
    document.querySelectorAll('.upgrade-plan-btn').forEach(b => {
        b.disabled = true;
        b.style.opacity = '0.6';
        b.style.cursor = 'not-allowed';
    });
    
    // Debug: Log data being sent
    const requestData = {
        profile_id: profileId,
        plan_id: planId,
        billing_cycle: billingCycle
    };
    console.log('Sending upgrade request:', requestData);
    
    // API call
    fetch('/api/profile/upgrade/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        },
        body: JSON.stringify(requestData)
    })
    .then(response => {
        console.log('Response status:', response.status);
        return response.json();
    })
    .then(data => {
        console.log('API Response:', data);
        if (data.success) {
            // Success - show beautiful notification
            showNotification('✅ Upgrade Successful!', data.message || 'Your profile has been upgraded successfully!', 'success');
            setTimeout(() => location.reload(), 1500);
        } else {
            // Check for insufficient funds
            const message = data.message || '';
            console.log('Error message:', message);
            
            // If insufficient funds, show beautiful message and redirect
            if (message.toLowerCase().includes('insufficient') || message.toLowerCase().includes('balance')) {
                console.log('💰 Insufficient funds detected');
                
                // Show beautiful notification
                showNotification(
                    '💰 Insufficient Balance',
                    'You need more funds to upgrade your profile. Redirecting you to add funds...',
                    'warning'
                );
                
                // Redirect after 2 seconds
                setTimeout(() => {
                    window.location.href = '/private-area/my-wallet/';
                }, 2000);
                return;
            }
            
            // Show error for other cases
            console.log('❌ Other error:', message);
            showNotification('❌ Upgrade Failed', message || 'Something went wrong. Please try again.', 'error');
            
            // 🔓 RÉINITIALISER LE FLAG
            isUpgrading = false;
            
            // Réactiver les boutons
            btn.disabled = false;
            btn.style.opacity = '1';
            btn.style.cursor = 'pointer';
            btn.textContent = originalText;
            
            document.querySelectorAll('.upgrade-plan-btn').forEach(b => {
                b.disabled = false;
                b.style.opacity = '1';
                b.style.cursor = 'pointer';
            });
        }
    })
    .catch(error => {
        console.error('❌ Fetch error:', error);
        showNotification('❌ Error', 'An error occurred. Please try again.', 'error');
        
        // 🔓 RÉINITIALISER LE FLAG
        isUpgrading = false;
        
        // Réactiver les boutons
        btn.disabled = false;
        btn.style.opacity = '1';
        btn.style.cursor = 'pointer';
        btn.textContent = originalText;
        
        document.querySelectorAll('.upgrade-plan-btn').forEach(b => {
            b.disabled = false;
            b.style.opacity = '1';
            b.style.cursor = 'pointer';
        });
    });
}

/**
 * Copy profile link
 */
function initializeCopyLink() {
    document.querySelectorAll('[data-action="copy-link"]').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const profileId = this.dataset.profileId;
            const link = `${window.location.origin}/escort/${profileId}/`;
            
            navigator.clipboard.writeText(link).then(() => {
                // Show success feedback
                const originalText = this.innerHTML;
                this.innerHTML = '<i class="fas fa-check"></i> ' + t('copied', 'Copied!');
                this.style.color = '#10b981';
                
                setTimeout(() => {
                    this.innerHTML = originalText;
                    this.style.color = '';
                }, 2000);
            }).catch(err => {
                alert(t('copy_failed', 'Failed to copy link'));
            });
        });
    });
}

/**
 * Share profile
 */
function initializeShare() {
    document.querySelectorAll('[data-action="share"]').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const profileId = this.dataset.profileId;
            const profileName = this.dataset.profileName;
            const link = `${window.location.origin}/escort/${profileId}/`;
            
            if (navigator.share) {
                // Web Share API (mobile)
                navigator.share({
                    title: profileName,
                    text: t('check_out_profile', 'Check out this profile'),
                    url: link
                }).catch(err => console.log('Share cancelled'));
            } else {
                // Fallback: Copy link
                navigator.clipboard.writeText(link).then(() => {
                    alert(t('link_copied', 'Link copied to clipboard!'));
                });
            }
        });
    });
}

/**
 * Get CSRF token
 */
function getCsrfToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]')?.value || 
           document.querySelector('meta[name="csrf-token"]')?.content ||
           '';
}

/**
 * Go to profile preview
 */
function previewProfile(profileId) {
    window.open(`/escort/${profileId}/`, '_blank');
}

/**
 * Go to edit profile
 */
function editProfile(profileId) {
    window.location.href = `/private-area/unicorn/?edit=${profileId}`;
}

/**
 * Toggle profile status (active/inactive)
 */
function toggleProfileStatus(profileId) {
    const confirmMsg = t('confirm_toggle_status', 'Toggle profile visibility?');
    if (!confirm(confirmMsg)) {
        return;
    }
    
    // ⚠️ DEPRECATED: Endpoint /api/profile/${profileId}/toggle-status/ n'existe plus
    // TODO: Implémenter toggle-status dans UnicornAPIView ou créer endpoint dédié
    // Pour l'instant, utiliser directement l'API Unicorn ou supprimer cette fonctionnalité
    console.warn('toggleProfileStatus: Endpoint non disponible, utiliser UnicornAPIView');
    alert('Cette fonctionnalité n\'est pas encore disponible. Veuillez utiliser le dashboard.');
    return;
    
    /* ANCIEN CODE - DÉSACTIVÉ
    fetch(`/api/profile/${profileId}/toggle-status/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            location.reload();
        } else {
            alert(t('toggle_failed', data.message || 'Failed to toggle status'));
        }
    })
    .catch(error => {
        alert(t('error_occurred', 'An error occurred. Please try again.'));
    });
    */
}

/**
 * Delete profile (with confirmation)
 */
function deleteProfile(profileId, profileName) {
    const confirmMsg = t('confirm_delete', `Are you sure you want to delete ${profileName}? This action cannot be undone.`);
    if (!confirm(confirmMsg)) {
        return;
    }
    
    // Double confirmation for safety
    const finalConfirm = t('final_confirm_delete', 'Type DELETE to confirm:');
    const userInput = prompt(finalConfirm);
    
    if (userInput !== 'DELETE') {
        alert(t('delete_cancelled', 'Deletion cancelled'));
        return;
    }
    
    fetch(`/api/profile/${profileId}/delete/`, {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(t('profile_deleted', 'Profile deleted successfully'));
            location.reload();
        } else {
            alert(t('delete_failed', data.message || 'Failed to delete profile'));
        }
    })
    .catch(error => {
        alert(t('error_occurred', 'An error occurred. Please try again.'));
    });
}

console.log('✅ Manage Profiles JS loaded with translation system');

