/**
 * 🎯 PREMIUM GALLERY SYSTEM
 * Advanced carousel with premium features for the world's best escort site
 */

class PremiumGallery {
    constructor(options = {}) {
        this.options = {
            autoplay: true,
            autoplayDelay: 5000,
            enableZoom: true,
            enableFullscreen: true,
            enableDownload: true,
            enableShare: true,
            enableKeyboard: true,
            enableMousewheel: true,
            enableThumbnails: true,
            enableLazyLoading: true,
            enablePreloading: true,
            enableAnalytics: true,
            ...options
        };
        
        this.mainSwiper = null;
        this.thumbSwiper = null;
        this.currentIndex = 0;
        this.totalPhotos = 0;
        this.isFullscreen = false;
        this.analytics = {
            views: 0,
            interactions: 0,
            timeSpent: 0,
            startTime: Date.now()
        };
        
        this.init();
    }
    
    init() {
        console.log('🎯 Initializing Premium Gallery System...');
        
        this.setupElements();
        this.initializeSwipers();
        this.setupEventListeners();
        this.setupKeyboardControls();
        this.setupAnalytics();
        this.preloadImages();
        
        console.log('✅ Premium Gallery System initialized');
    }
    
    setupElements() {
        this.galleryContainer = document.querySelector('.premium-gallery');
        this.mainSwiperEl = document.querySelector('.main-swiper');
        this.thumbSwiperEl = document.querySelector('.thumbnail-swiper');
        this.photoCounter = document.querySelector('.photo-counter');
        this.loadingOverlay = document.querySelector('#loading-overlay');
        
        // Count total photos
        this.totalPhotos = document.querySelectorAll('.main-swiper .swiper-slide').length;
        
        if (this.totalPhotos === 0) {
            console.warn('⚠️ No photos found in gallery');
            return;
        }
        
        console.log(`📸 Found ${this.totalPhotos} photos`);
    }
    
    initializeSwipers() {
        // Initialize thumbnail swiper first (if enabled and multiple photos)
        if (this.options.enableThumbnails && this.totalPhotos > 1 && this.thumbSwiperEl) {
            this.thumbSwiper = new Swiper('.thumbnail-swiper', {
                spaceBetween: 10,
                slidesPerView: 'auto',
                freeMode: true,
                watchSlidesProgress: true,
                breakpoints: {
                    320: {
                        slidesPerView: 4,
                        spaceBetween: 8
                    },
                    768: {
                        slidesPerView: 6,
                        spaceBetween: 10
                    },
                    1024: {
                        slidesPerView: 8,
                        spaceBetween: 12
                    }
                }
            });
        }
        
        // Initialize main swiper
        const swiperConfig = {
            spaceBetween: 10,
            loop: this.totalPhotos > 1,
            navigation: {
                nextEl: '.swiper-button-next',
                prevEl: '.swiper-button-prev',
            },
            pagination: {
                el: '.swiper-pagination',
                clickable: true,
                renderBullet: (index, className) => {
                    return `<span class="${className}" data-index="${index}"></span>`;
                }
            },
            effect: 'fade',
            fadeEffect: {
                crossFade: true
            },
            speed: 600,
            preloadImages: this.options.enablePreloading,
            lazy: this.options.enableLazyLoading ? {
                loadPrevNext: true,
                loadPrevNextAmount: 2
            } : false,
            keyboard: this.options.enableKeyboard ? {
                enabled: true,
                onlyInViewport: true
            } : false,
            mousewheel: this.options.enableMousewheel ? {
                invert: false,
                sensitivity: 1
            } : false,
            on: {
                init: () => {
                    this.onSwiperInit();
                },
                slideChange: () => {
                    this.onSlideChange();
                },
                lazyImageLoad: () => {
                    this.onImageLoad();
                },
                transitionStart: () => {
                    this.showLoading();
                },
                transitionEnd: () => {
                    this.hideLoading();
                }
            }
        };
        
        // Add thumbnail sync if available
        if (this.thumbSwiper) {
            swiperConfig.thumbs = {
                swiper: this.thumbSwiper
            };
        }
        
        // Add autoplay if enabled
        if (this.options.autoplay && this.totalPhotos > 1) {
            swiperConfig.autoplay = {
                delay: this.options.autoplayDelay,
                disableOnInteraction: false,
                pauseOnMouseEnter: true
            };
        }
        
        this.mainSwiper = new Swiper('.main-swiper', swiperConfig);
    }
    
    setupEventListeners() {
        // Click to zoom/fullscreen
        if (this.mainSwiperEl) {
            this.mainSwiperEl.addEventListener('click', (e) => {
                if (e.target.tagName === 'IMG') {
                    this.openPhotoSwipe(this.currentIndex);
                    this.trackInteraction('photo_click');
                }
            });
        }
        
        // Double click to fullscreen
        if (this.galleryContainer) {
            this.galleryContainer.addEventListener('dblclick', () => {
                this.toggleFullscreen();
                this.trackInteraction('double_click');
            });
        }
        
        // Fullscreen change events
        document.addEventListener('fullscreenchange', () => {
            this.isFullscreen = !!document.fullscreenElement;
            this.updateFullscreenButton();
        });
        
        // Visibility change (for analytics)
        document.addEventListener('visibilitychange', () => {
            if (document.hidden) {
                this.pauseAnalytics();
            } else {
                this.resumeAnalytics();
            }
        });
        
        // Window resize
        window.addEventListener('resize', () => {
            if (this.mainSwiper) {
                this.mainSwiper.update();
            }
            if (this.thumbSwiper) {
                this.thumbSwiper.update();
            }
        });
    }
    
    setupKeyboardControls() {
        if (!this.options.enableKeyboard) return;
        
        document.addEventListener('keydown', (e) => {
            if (!this.galleryContainer || !this.galleryContainer.matches(':hover')) return;
            
            switch (e.key) {
                case 'ArrowLeft':
                    e.preventDefault();
                    this.previousSlide();
                    this.trackInteraction('keyboard_prev');
                    break;
                case 'ArrowRight':
                    e.preventDefault();
                    this.nextSlide();
                    this.trackInteraction('keyboard_next');
                    break;
                case ' ':
                    e.preventDefault();
                    this.toggleAutoplay();
                    this.trackInteraction('keyboard_pause');
                    break;
                case 'f':
                case 'F11':
                    e.preventDefault();
                    this.toggleFullscreen();
                    this.trackInteraction('keyboard_fullscreen');
                    break;
                case 'Escape':
                    if (this.isFullscreen) {
                        this.exitFullscreen();
                        this.trackInteraction('keyboard_exit_fullscreen');
                    }
                    break;
            }
        });
    }
    
    setupAnalytics() {
        if (!this.options.enableAnalytics) return;
        
        // Track initial view
        this.analytics.views++;
        
        // Track time spent
        this.analyticsInterval = setInterval(() => {
            if (!document.hidden) {
                this.analytics.timeSpent = Date.now() - this.analytics.startTime;
            }
        }, 1000);
        
        // Track when user leaves
        window.addEventListener('beforeunload', () => {
            this.sendAnalytics();
        });
    }
    
    preloadImages() {
        if (!this.options.enablePreloading) return;
        
        const images = document.querySelectorAll('.main-swiper .swiper-slide img');
        images.forEach((img, index) => {
            if (index < 3) { // Preload first 3 images
                const preloadImg = new Image();
                preloadImg.src = img.src;
                preloadImg.onload = () => {
                    console.log(`✅ Preloaded image ${index + 1}`);
                };
            }
        });
    }
    
    // Swiper event handlers
    onSwiperInit() {
        this.updatePhotoCounter(1);
        console.log('✅ Main swiper initialized');
    }
    
    onSlideChange() {
        if (!this.mainSwiper) return;
        
        this.currentIndex = this.mainSwiper.realIndex;
        this.updatePhotoCounter(this.currentIndex + 1);
        this.trackInteraction('slide_change');
        
        console.log(`📍 Slide changed: ${this.currentIndex + 1}/${this.totalPhotos}`);
    }
    
    onImageLoad() {
        console.log('🖼️ Image loaded');
    }
    
    // UI Updates
    updatePhotoCounter(current) {
        if (this.photoCounter) {
            const currentEl = this.photoCounter.querySelector('#current-photo');
            const totalEl = this.photoCounter.querySelector('#total-photos');
            
            if (currentEl) currentEl.textContent = current;
            if (totalEl) totalEl.textContent = this.totalPhotos;
        }
    }
    
    updateFullscreenButton() {
        const fullscreenBtn = document.querySelector('.control-btn[onclick="toggleFullscreen()"] i');
        if (fullscreenBtn) {
            fullscreenBtn.className = this.isFullscreen ? 'fas fa-compress' : 'fas fa-expand';
        }
    }
    
    showLoading() {
        if (this.loadingOverlay) {
            this.loadingOverlay.classList.add('active');
        }
    }
    
    hideLoading() {
        if (this.loadingOverlay) {
            this.loadingOverlay.classList.remove('active');
        }
    }
    
    // Navigation methods
    nextSlide() {
        if (this.mainSwiper) {
            this.mainSwiper.slideNext();
        }
    }
    
    previousSlide() {
        if (this.mainSwiper) {
            this.mainSwiper.slidePrev();
        }
    }
    
    goToSlide(index) {
        if (this.mainSwiper) {
            this.mainSwiper.slideTo(index);
        }
    }
    
    toggleAutoplay() {
        if (this.mainSwiper && this.mainSwiper.autoplay) {
            if (this.mainSwiper.autoplay.running) {
                this.mainSwiper.autoplay.stop();
                console.log('⏸️ Autoplay paused');
            } else {
                this.mainSwiper.autoplay.start();
                console.log('▶️ Autoplay resumed');
            }
        }
    }
    
    // Fullscreen methods
    toggleFullscreen() {
        if (this.isFullscreen) {
            this.exitFullscreen();
        } else {
            this.enterFullscreen();
        }
    }
    
    enterFullscreen() {
        if (this.galleryContainer && this.galleryContainer.requestFullscreen) {
            this.galleryContainer.requestFullscreen();
        }
    }
    
    exitFullscreen() {
        if (document.exitFullscreen) {
            document.exitFullscreen();
        }
    }
    
    // PhotoSwipe integration
    openPhotoSwipe(index = 0) {
        const items = [];
        const slides = document.querySelectorAll('.main-swiper .swiper-slide');
        
        slides.forEach(slide => {
            const img = slide.querySelector('img');
            if (img && img.src) {
                items.push({
                    src: img.src,
                    w: 1200,
                    h: 800,
                    title: slide.dataset.caption || 'Premium Photo'
                });
            }
        });
        
        if (items.length === 0) return;
        
        const pswpElement = document.querySelector('.pswp');
        if (!pswpElement) {
            console.warn('⚠️ PhotoSwipe element not found');
            return;
        }
        
        const options = {
            index: index,
            bgOpacity: 0.9,
            showHideOpacity: true,
            loop: true,
            pinchToClose: true,
            closeOnScroll: false,
            history: false,
            focus: true,
            showAnimationDuration: 300,
            hideAnimationDuration: 300,
            getThumbBoundsFn: (index) => {
                const thumbnail = document.querySelector(`.thumbnail-swiper .swiper-slide:nth-child(${index + 1}) img`);
                if (thumbnail) {
                    const rect = thumbnail.getBoundingClientRect();
                    return {x: rect.left, y: rect.top, w: rect.width};
                }
                return {x: 0, y: 0, w: 0};
            }
        };
        
        const gallery = new PhotoSwipe(pswpElement, PhotoSwipeUI_Default, items, options);
        
        gallery.listen('afterChange', () => {
            this.goToSlide(gallery.getCurrentIndex());
        });
        
        gallery.init();
        this.trackInteraction('photoswipe_open');
        
        console.log('🔍 PhotoSwipe opened');
    }
    
    // Download functionality
    downloadCurrentImage() {
        const currentSlide = document.querySelector('.main-swiper .swiper-slide-active');
        const img = currentSlide?.querySelector('img');
        
        if (img) {
            const link = document.createElement('a');
            link.href = img.src;
            link.download = `premium-photo-${this.currentIndex + 1}-${Date.now()}.jpg`;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            
            this.trackInteraction('download');
            console.log('💾 Image downloaded');
        }
    }
    
    // Share functionality
    shareCurrentImage() {
        const currentSlide = document.querySelector('.main-swiper .swiper-slide-active');
        const img = currentSlide?.querySelector('img');
        
        if (!img) return;
        
        if (navigator.share) {
            navigator.share({
                title: 'Premium Photo',
                text: 'Check out this premium photo!',
                url: img.src
            }).then(() => {
                this.trackInteraction('share_native');
                console.log('📤 Image shared via native API');
            });
        } else {
            // Fallback: copy to clipboard
            navigator.clipboard.writeText(img.src).then(() => {
                this.showNotification('Image URL copied to clipboard!');
                this.trackInteraction('share_clipboard');
                console.log('📋 Image URL copied to clipboard');
            });
        }
    }
    
    // Notification system
    showNotification(message, type = 'info', duration = 3000) {
        const notification = document.createElement('div');
        notification.className = `premium-notification premium-notification--${type}`;
        notification.textContent = message;
        
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: rgba(0, 0, 0, 0.9);
            color: white;
            padding: 12px 20px;
            border-radius: 8px;
            z-index: 10000;
            font-size: 14px;
            font-weight: 500;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(254, 148, 211, 0.3);
            animation: slideInRight 0.3s ease;
        `;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.style.animation = 'slideOutRight 0.3s ease';
            setTimeout(() => {
                document.body.removeChild(notification);
            }, 300);
        }, duration);
    }
    
    // Analytics
    trackInteraction(action) {
        if (!this.options.enableAnalytics) return;
        
        this.analytics.interactions++;
        
        // Send to analytics service (implement as needed)
        console.log(`📊 Analytics: ${action}`, {
            currentIndex: this.currentIndex,
            totalPhotos: this.totalPhotos,
            timeSpent: this.analytics.timeSpent,
            interactions: this.analytics.interactions
        });
    }
    
    pauseAnalytics() {
        if (this.analyticsInterval) {
            clearInterval(this.analyticsInterval);
        }
    }
    
    resumeAnalytics() {
        this.setupAnalytics();
    }
    
    sendAnalytics() {
        if (!this.options.enableAnalytics) return;
        
        const data = {
            ...this.analytics,
            timeSpent: Date.now() - this.analytics.startTime,
            totalPhotos: this.totalPhotos,
            finalIndex: this.currentIndex
        };
        
        // Send to server (implement as needed)
        console.log('📊 Final analytics:', data);
    }
    
    // Cleanup
    destroy() {
        if (this.mainSwiper) {
            this.mainSwiper.destroy(true, true);
        }
        if (this.thumbSwiper) {
            this.thumbSwiper.destroy(true, true);
        }
        if (this.analyticsInterval) {
            clearInterval(this.analyticsInterval);
        }
        
        console.log('🗑️ Premium Gallery destroyed');
    }
}

// Global functions for backward compatibility
window.toggleFullscreen = function() {
    if (window.premiumGallery) {
        window.premiumGallery.toggleFullscreen();
    }
};

window.downloadImage = function() {
    if (window.premiumGallery) {
        window.premiumGallery.downloadCurrentImage();
    }
};

window.shareImage = function() {
    if (window.premiumGallery) {
        window.premiumGallery.shareCurrentImage();
    }
};

// Auto-initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    // Check if we're on a premium gallery page
    if (document.querySelector('.premium-gallery')) {
        window.premiumGallery = new PremiumGallery({
            autoplay: true,
            autoplayDelay: 5000,
            enableZoom: true,
            enableFullscreen: true,
            enableDownload: true,
            enableShare: true,
            enableKeyboard: true,
            enableMousewheel: true,
            enableThumbnails: true,
            enableLazyLoading: true,
            enablePreloading: true,
            enableAnalytics: true
        });
    }
});

// CSS animations (inject into page)
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style); 