/**
 * 🎥 VIDEO PLAYER - TIKTOK STYLE JAVASCRIPT
 */

let currentVideoIndex = 0;
let videoQueue = [];
let isPlaying = true;
let isMuted = true;
let autoplayEnabled = true;
let touchStartY = 0;
let touchStartX = 0;
let isTransitioning = false;

// === INITIALIZATION ===
function initializeVideoPlayer() {
    const video = document.getElementById('mainVideo');
    const progressBar = document.getElementById('progressBar');
    
    if (!video || !progressBar) return;
    
    // Video event listeners
    video.addEventListener('loadedmetadata', updateProgressBar);
    video.addEventListener('timeupdate', updateProgressBar);
    video.addEventListener('ended', onVideoEnded);
    video.addEventListener('canplay', hideLoadingOverlay);
    video.addEventListener('waiting', showLoadingOverlay);
    
    // Initialize controls
    updatePlayButton();
    updateVolumeButton();
    
    // Auto-play first video
    video.play().catch(e => console.log('Autoplay failed:', e));
}

// === SWIPE NAVIGATION ===
function setupSwipeNavigation() {
    const videoPlayer = document.getElementById('videoPlayer');
    
    if (!videoPlayer) return;
    
    // Touch events for swipe
    videoPlayer.addEventListener('touchstart', handleTouchStart, { passive: true });
    videoPlayer.addEventListener('touchmove', handleTouchMove, { passive: true });
    videoPlayer.addEventListener('touchend', handleTouchEnd, { passive: true });
    
    // Mouse events for desktop
    videoPlayer.addEventListener('mousedown', handleMouseDown);
    videoPlayer.addEventListener('mousemove', handleMouseMove);
    videoPlayer.addEventListener('mouseup', handleMouseUp);
    
    // Keyboard navigation
    document.addEventListener('keydown', handleKeyDown);
}

// === TOUCH HANDLERS ===
function handleTouchStart(e) {
    if (isTransitioning) return;
    
    touchStartY = e.touches[0].clientY;
    touchStartX = e.touches[0].clientX;
}

function handleTouchMove(e) {
    if (isTransitioning) return;
    
    const touchCurrentY = e.touches[0].clientY;
    const touchCurrentX = e.touches[0].clientX;
    const deltaY = touchStartY - touchCurrentY;
    const deltaX = touchStartX - touchCurrentX;
    
    // Vertical swipe (main navigation)
    if (Math.abs(deltaY) > Math.abs(deltaX) && Math.abs(deltaY) > 50) {
        e.preventDefault();
        
        if (deltaY > 0) {
            // Swipe up - next video
            nextVideo();
        } else {
            // Swipe down - previous video
            previousVideo();
        }
        
        isTransitioning = true;
        setTimeout(() => {
            isTransitioning = false;
        }, 500);
    }
}

function handleTouchEnd(e) {
    // Touch end logic if needed
}

// === MOUSE HANDLERS (for desktop) ===
let isMouseDown = false;
let mouseStartY = 0;

function handleMouseDown(e) {
    if (isTransitioning) return;
    
    isMouseDown = true;
    mouseStartY = e.clientY;
}

function handleMouseMove(e) {
    if (!isMouseDown || isTransitioning) return;
    
    const deltaY = mouseStartY - e.clientY;
    
    if (Math.abs(deltaY) > 100) {
        e.preventDefault();
        
        if (deltaY > 0) {
            nextVideo();
        } else {
            previousVideo();
        }
        
        isMouseDown = false;
        isTransitioning = true;
        setTimeout(() => {
            isTransitioning = false;
        }, 500);
    }
}

function handleMouseUp(e) {
    isMouseDown = false;
}

// === KEYBOARD NAVIGATION ===
function handleKeyDown(e) {
    if (isTransitioning) return;
    
    switch(e.key) {
        case 'ArrowUp':
            e.preventDefault();
            previousVideo();
            break;
        case 'ArrowDown':
            e.preventDefault();
            nextVideo();
            break;
        case ' ':
            e.preventDefault();
            togglePlayPause();
            break;
        case 'm':
        case 'M':
            toggleMute();
            break;
        case 'Escape':
            goBack();
            break;
    }
}

// === VIDEO NAVIGATION ===
function nextVideo() {
    if (currentVideoIndex < videoQueue.length - 1) {
        currentVideoIndex++;
        loadVideo(currentVideoIndex);
    } else {
        // Load more videos or show end message
        loadMoreVideos();
    }
}

function previousVideo() {
    if (currentVideoIndex > 0) {
        currentVideoIndex--;
        loadVideo(currentVideoIndex);
    }
}

function loadVideo(index) {
    if (isTransitioning || index < 0 || index >= videoQueue.length) return;
    
    isTransitioning = true;
    showLoadingOverlay();
    
    const video = document.getElementById('mainVideo');
    const currentVideo = videoQueue[index];
    
    if (video && currentVideo) {
        video.src = currentVideo.video_url;
        video.load();
        
        // Update UI with new escort info
        updateEscortInfo(currentVideo);
        
        // Auto-play
        if (autoplayEnabled) {
            video.play().catch(e => console.log('Video play failed:', e));
        }
    }
    
    setTimeout(() => {
        isTransitioning = false;
    }, 300);
}

// === CONTROL FUNCTIONS ===
function togglePlayPause() {
    const video = document.getElementById('mainVideo');
    if (!video) return;
    
    if (video.paused) {
        video.play();
        isPlaying = true;
    } else {
        video.pause();
        isPlaying = false;
    }
    
    updatePlayButton();
}

function toggleMute() {
    const video = document.getElementById('mainVideo');
    if (!video) return;
    
    video.muted = !video.muted;
    isMuted = video.muted;
    
    updateVolumeButton();
}

function toggleAutoplay() {
    autoplayEnabled = !autoplayEnabled;
    
    const nextBtn = document.getElementById('nextControl');
    if (nextBtn) {
        nextBtn.classList.toggle('active', autoplayEnabled);
    }
    
    const offBtn = document.getElementById('offControl');
    if (offBtn) {
        offBtn.classList.toggle('active', !autoplayEnabled);
    }
}

// === UI UPDATES ===
function updatePlayButton() {
    const playBtn = document.getElementById('playControl');
    if (!playBtn) return;
    
    const icon = playBtn.querySelector('i');
    if (icon) {
        icon.className = isPlaying ? 'fas fa-pause' : 'fas fa-play';
    }
    
    playBtn.textContent = isPlaying ? 'PAUSE' : 'PLAY';
    playBtn.classList.toggle('active', isPlaying);
}

function updateVolumeButton() {
    const volumeBtn = document.getElementById('volumeBtn');
    if (!volumeBtn) return;
    
    const icon = volumeBtn.querySelector('i');
    if (icon) {
        icon.className = isMuted ? 'fas fa-volume-mute' : 'fas fa-volume-up';
    }
}

function updateProgressBar() {
    const video = document.getElementById('mainVideo');
    const progressBar = document.getElementById('progressBar');
    
    if (!video || !progressBar) return;
    
    const progress = (video.currentTime / video.duration) * 100;
    progressBar.style.width = `${progress}%`;
}

function updateEscortInfo(videoData) {
    // Update escort name
    const nameElement = document.querySelector('.escort-name');
    if (nameElement && videoData.profile) {
        nameElement.textContent = videoData.profile.escort_name.toUpperCase();
    }
    
    // Update location
    const locationElement = document.querySelector('.escort-location');
    if (locationElement && videoData.profile) {
        locationElement.textContent = `${videoData.profile.age} - ${videoData.profile.city}`;
    }
    
    // Update profile image
    const profileImg = document.querySelector('.profile-thumbnail img');
    if (profileImg && videoData.profile.photo) {
        profileImg.src = videoData.profile.photo;
    }
    
    // Update badges
    updateBadges(videoData.profile);
    
    // Update like count
    const likeCount = document.querySelector('.like-count');
    if (likeCount) {
        likeCount.textContent = videoData.likes_count || 0;
    }
}

function updateBadges(profile) {
    const badgesContainer = document.querySelector('.escort-badges');
    if (!badgesContainer) return;
    
    badgesContainer.innerHTML = '';
    
    if (profile.verified_id) {
        const verifiedBadge = document.createElement('span');
        verifiedBadge.className = 'verified-badge';
        verifiedBadge.textContent = '✓ VERIFIED';
        badgesContainer.appendChild(verifiedBadge);
    }
    
    if (profile.creator_certified) {
        const creatorBadge = document.createElement('span');
        creatorBadge.className = 'creator-badge';
        creatorBadge.textContent = '⭐ CREATOR';
        badgesContainer.appendChild(creatorBadge);
    }
}

// === LOADING STATES ===
function showLoadingOverlay() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.classList.add('show');
    }
}

function hideLoadingOverlay() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.classList.remove('show');
    }
}

// === EVENT HANDLERS ===
function onVideoEnded() {
    if (autoplayEnabled) {
        nextVideo();
    }
}

// === GLOBAL FUNCTIONS ===
function goBack() {
    window.history.back();
}

function goToProfile(slug) {
    if (!slug) {
        // 🔗 SEO: Rediriger vers /videos/ si le slug est manquant (broken link)
        window.location.href = '/videos/';
        return;
    }
    window.location.href = `/escort/${slug}/`;
}

async function shareVideo() {
    const currentVideo = videoQueue[currentVideoIndex];
    if (!currentVideo) return;
    
    if (navigator.share) {
        try {
            await navigator.share({
                title: `Regardez ${currentVideo.profile.escort_name} sur FuckNRoses`,
                url: `${window.location.origin}/video/${currentVideo.id}/`
            });
        } catch (error) {
            console.log('Share failed:', error);
        }
    } else {
        // Fallback: copy to clipboard
        navigator.clipboard.writeText(`${window.location.origin}/video/${currentVideo.id}/`);
        showNotification('Lien copié dans le presse-papiers !');
    }
}

async function toggleLike() {
    const currentVideo = videoQueue[currentVideoIndex];
    if (!currentVideo) return;
    
    try {
        const response = await fetch(`/api/videos/${currentVideo.id}/like/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            const likeBtn = document.getElementById('likeBtn');
            const likeCount = document.querySelector('.like-count');
            
            if (likeBtn) {
                const icon = likeBtn.querySelector('i');
                if (icon) {
                    icon.className = data.liked ? 'fas fa-heart' : 'far fa-heart';
                }
                likeBtn.classList.toggle('active', data.liked);
            }
            
            if (likeCount) {
                likeCount.textContent = data.likes_count;
            }
        }
    } catch (error) {
        console.error('Like toggle failed:', error);
    }
}

async function loadMoreVideos() {
    try {
        showLoadingOverlay();
        
        const response = await fetch(`/api/videos/?offset=${videoQueue.length}`);
        const data = await response.json();
        
        if (data.videos && data.videos.length > 0) {
            videoQueue = [...videoQueue, ...data.videos];
        }
    } catch (error) {
        console.error('Error loading more videos:', error);
    } finally {
        hideLoadingOverlay();
    }
}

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

// === SETUP TOUCH CONTROLS ===
function setupTouchControls() {
    // Add touch control overlay
    const videoPlayer = document.getElementById('videoPlayer');
    if (videoPlayer) {
        const touchControls = document.createElement('div');
        touchControls.className = 'touch-controls';
        touchControls.innerHTML = `
            <div class="touch-area-top" onclick="previousVideo()"></div>
            <div class="touch-area-bottom" onclick="nextVideo()"></div>
            <div class="touch-area-center" onclick="togglePlayPause()"></div>
        `;
        videoPlayer.appendChild(touchControls);
    }
}

// === INITIALIZE ON LOAD ===
document.addEventListener('DOMContentLoaded', function() {
    // Get video queue from global variable
    if (typeof videoQueue !== 'undefined' && videoQueue.length > 0) {
        window.videoQueue = videoQueue;
    }
    
    // Initialize player
    initializeVideoPlayer();
    setupSwipeNavigation();
    setupTouchControls();
    
    // Setup control button event listeners
    const playControlBtn = document.getElementById('playControl');
    if (playControlBtn) {
        playControlBtn.addEventListener('click', togglePlayPause);
    }
    
    const nextControlBtn = document.getElementById('nextControl');
    if (nextControlBtn) {
        nextControlBtn.addEventListener('click', nextVideo);
    }
    
    const offControlBtn = document.getElementById('offControl');
    if (offControlBtn) {
        offControlBtn.addEventListener('click', toggleAutoplay);
    }
    
    const volumeBtn = document.getElementById('volumeBtn');
    if (volumeBtn) {
        volumeBtn.addEventListener('click', toggleMute);
    }
    
    const likeBtn = document.getElementById('likeBtn');
    if (likeBtn) {
        likeBtn.addEventListener('click', toggleLike);
    }
});
