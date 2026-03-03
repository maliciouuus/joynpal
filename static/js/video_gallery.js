/**
 * 🎥 VIDEO GALLERY - TIKTOK STYLE JAVASCRIPT
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // === VIDEO PREVIEW HOVER EFFECTS ===
    const videoCards = document.querySelectorAll('.video-card');
    
    videoCards.forEach(card => {
        const video = card.querySelector('.video-preview');
        const playButton = card.querySelector('.play-button');
        
        // Hover to play preview
        card.addEventListener('mouseenter', function() {
            if (video) {
                video.currentTime = 0;
                video.play().catch(e => console.log('Preview play failed:', e));
            }
        });
        
        card.addEventListener('mouseleave', function() {
            if (video) {
                video.pause();
                video.currentTime = 0;
            }
        });
        
        // Click to play full video
        card.addEventListener('click', function() {
            const videoId = this.dataset.videoId;
            const escortId = this.dataset.escortId;
            playVideo(videoId, escortId);
        });
    });
    
    // === FILTERS (Style Agencies) ===
    setupFilters();
    
    // === LOAD MORE FUNCTIONALITY ===
    const loadMoreBtn = document.getElementById('loadMoreBtn');
    if (loadMoreBtn) {
        loadMoreBtn.addEventListener('click', function() {
            loadMoreVideos();
        });
    }
    
    // === LAZY LOADING ===
    const observerOptions = {
        root: null,
        rootMargin: '50px',
        threshold: 0.1
    };
    
    const videoObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const video = entry.target.querySelector('.video-preview');
                if (video && !video.dataset.loaded) {
                    video.dataset.loaded = 'true';
                    // Video will load when needed (on hover)
                }
            }
        });
    }, observerOptions);
    
    videoCards.forEach(card => {
        videoObserver.observe(card);
    });
});

// === GLOBAL FUNCTIONS ===

/**
 * Setup filters (Style Agencies)
 */
function setupFilters() {
    const countryFilter = document.getElementById('country-filter');
    const cityFilter = document.getElementById('city-filter');
    
    if (countryFilter) {
        countryFilter.addEventListener('change', function() {
            // Reset city filter when country changes
            if (cityFilter) {
                cityFilter.selectedIndex = 0;
            }
            filterVideos();
        });
    }
    
    if (cityFilter) {
        cityFilter.addEventListener('change', function() {
            filterVideos();
        });
    }
}

/**
 * Filter videos (Style Agencies)
 */
function filterVideos() {
    const country = document.getElementById('country-filter')?.value;
    const city = document.getElementById('city-filter')?.value;
    
    const url = new URL(window.location.href);
    if (country) url.searchParams.set('country', country);
    else url.searchParams.delete('country');
    
    if (city) url.searchParams.set('city', city);
    else url.searchParams.delete('city');
    
    // Reset to first page when filtering
    url.searchParams.delete('page');
    
    window.location.href = url.toString();
}

/**
 * Play video in fullscreen player
 */
function playVideo(videoId, escortId) {
    // Redirect to video player
    window.location.href = `/video/${videoId}/?escort=${escortId}`;
}

/**
 * Go to escort profile (using slug)
 */
function goToProfile(slug) {
    window.location.href = `/escort/${slug}/`;
}

/**
 * Load more videos via AJAX
 */
async function loadMoreVideos() {
    const loadMoreBtn = document.getElementById('loadMoreBtn');
    const videoGrid = document.querySelector('.video-grid');
    
    if (!loadMoreBtn || !videoGrid) return;
    
    try {
        loadMoreBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Chargement...';
        loadMoreBtn.disabled = true;
        
        // Get current page number
        const currentPage = parseInt(loadMoreBtn.dataset.page || '1');
        const nextPage = currentPage + 1;
        
        // Fetch more videos
        const response = await fetch(`/api/videos/?page=${nextPage}`);
        const data = await response.json();
        
        if (data.videos && data.videos.length > 0) {
            // Add new videos to grid
            const newVideosHTML = data.videos.map(video => createVideoCardHTML(video)).join('');
            videoGrid.insertAdjacentHTML('beforeend', newVideosHTML);
            
            // Update page number
            loadMoreBtn.dataset.page = nextPage;
            
            // Check if there are more videos
            if (!data.has_more) {
                loadMoreBtn.style.display = 'none';
            }
        } else {
            loadMoreBtn.style.display = 'none';
        }
        
    } catch (error) {
        console.error('Error loading more videos:', error);
        loadMoreBtn.innerHTML = '<i class="fas fa-exclamation-triangle"></i> Erreur de chargement';
    } finally {
        loadMoreBtn.innerHTML = '<i class="fas fa-plus"></i> Charger plus de vidéos';
        loadMoreBtn.disabled = false;
    }
}

/**
 * Create video card HTML
 */
function createVideoCardHTML(video) {
    return `
        <div class="video-card" data-video-id="${video.id}" data-escort-id="${video.profile.id}">
            <div class="video-thumbnail">
                <video class="video-preview" muted loop preload="metadata">
                    <source src="${video.video_url}" type="video/mp4">
                </video>
                
                <div class="play-button-overlay">
                    <div class="play-button">
                        <i class="fas fa-play"></i>
                    </div>
                </div>
                
                ${video.duration ? `<div class="duration-badge">${Math.round(video.duration)}s</div>` : ''}
                
                <div class="escort-badge">ESCORT</div>
                
                ${video.profile.subscription && video.profile.subscription.plan_name === 'VIP' ? 
                    '<div class="premium-badge vip">⭐ VIP</div>' : 
                    video.profile.subscription && video.profile.subscription.plan_name === 'PREMIUM' ?
                    '<div class="premium-badge premium">👑 PREMIUM</div>' : ''
                }
            </div>
            
            <div class="video-card-info">
                <div class="escort-info">
                    <h3 class="escort-name">${video.profile.escort_name.toUpperCase()}</h3>
                    <p class="escort-details">${video.profile.age} - ${video.profile.city}</p>
                </div>
                
                <div class="card-actions">
                    ${video.profile.slug ? 
                        `<button class="profile-btn" onclick="goToProfile('${video.profile.slug}')">PROFIL</button>` :
                        `<a href="/videos/" class="profile-btn">PROFIL</a>`
                    }
                    <button class="play-btn" onclick="playVideo(${video.id}, ${video.profile.id})">
                        <i class="fas fa-play"></i> PLAY
                    </button>
                </div>
            </div>
        </div>
    `;
}

/**
 * Share video
 */
function shareVideo(videoId) {
    if (navigator.share) {
        navigator.share({
            title: 'Regardez cette vidéo sur FuckNRoses',
            url: `${window.location.origin}/video/${videoId}/`
        });
    } else {
        // Fallback: copy to clipboard
        navigator.clipboard.writeText(`${window.location.origin}/video/${videoId}/`);
        showNotification('Lien copié dans le presse-papiers !');
    }
}

/**
 * Show notification
 */
function showNotification(message) {
    const notification = document.createElement('div');
    notification.className = 'notification';
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: linear-gradient(135deg, #FE94D3, #8C1ED6);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 10px;
        z-index: 10000;
        font-weight: 600;
        box-shadow: 0 8px 25px rgba(254, 148, 211, 0.4);
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}
