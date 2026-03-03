# 📱 SYSTÈME VIDÉO VERTICALE - TIKTOK STYLE

## 🎯 CONCEPT

**Format:** 9:16 (Vertical/Portrait)  
**Exemples:** TikTok, Instagram Reels, YouTube Shorts  
**Résolutions acceptées:**
- 1080×1920 (Full HD - Recommandé)
- 720×1280 (HD)
- 480×854 (SD)

**Pourquoi Vertical ?**
- ✅ 95% du trafic sur mobile
- ✅ Plus immersif (plein écran mobile)
- ✅ Format tendance (TikTok, Reels)
- ✅ Meilleur engagement
- ✅ Plus sexy (focus sur la personne)

---

## 📊 COMPARAISON FORMATS

| Format | Ratio | Résolution | Usage | Adoption |
|--------|-------|------------|-------|----------|
| **Vertical** | 9:16 | 1080×1920 | TikTok, Reels | 🔥 85% |
| Horizontal | 16:9 | 1920×1080 | YouTube, TV | 📺 10% |
| Carré | 1:1 | 1080×1080 | Instagram Feed | 📷 5% |

**Verdict:** Vertical = Standard moderne pour profiles personnels

---

## 🛠️ IMPLÉMENTATION

### 1. Validation JavaScript (Client-Side)

```javascript
function validateVideoOrientation(file) {
    return new Promise((resolve, reject) => {
        const video = document.createElement('video');
        video.preload = 'metadata';
        
        video.onloadedmetadata = function() {
            window.URL.revokeObjectURL(video.src);
            
            const width = this.videoWidth;
            const height = this.videoHeight;
            const aspectRatio = width / height;
            
            console.log(`📐 Video dimensions: ${width}×${height}`);
            console.log(`📊 Aspect ratio: ${aspectRatio.toFixed(2)}`);
            
            // Vertical = height > width
            // Ratio 9:16 = 0.5625
            // On accepte un peu de marge: 0.4 à 0.7
            if (aspectRatio >= 0.4 && aspectRatio <= 0.7) {
                // ✅ VERTICAL
                resolve({
                    valid: true,
                    width: width,
                    height: height,
                    aspectRatio: aspectRatio,
                    orientation: 'vertical'
                });
            } else if (aspectRatio > 0.7 && aspectRatio < 1.3) {
                // ⚠️ CARRÉ (presque carré)
                resolve({
                    valid: false,
                    width: width,
                    height: height,
                    aspectRatio: aspectRatio,
                    orientation: 'square',
                    message: '⚠️ Video is square. Please use vertical format (9:16) like TikTok!'
                });
            } else {
                // ❌ HORIZONTAL
                resolve({
                    valid: false,
                    width: width,
                    height: height,
                    aspectRatio: aspectRatio,
                    orientation: 'horizontal',
                    message: '❌ Video is horizontal. Please use vertical format (9:16) like TikTok!'
                });
            }
        };
        
        video.onerror = function() {
            reject(new Error('Could not load video metadata'));
        };
        
        video.src = URL.createObjectURL(file);
    });
}
```

### 2. UI Guidance (Avant Upload)

```html
<!-- Ajouter dans step_9_video.html -->
<div class="orientation-guide">
    <div class="guide-header">
        <h4>📱 Vertical Video Required</h4>
        <span class="badge-info">Like TikTok/Reels</span>
    </div>
    
    <div class="guide-examples">
        <!-- CORRECT -->
        <div class="example-card correct">
            <div class="example-visual">
                <div class="phone-mockup vertical">
                    <div class="video-mockup"></div>
                </div>
            </div>
            <div class="example-label">
                <i class="fas fa-check-circle"></i>
                <span>Vertical (9:16)</span>
            </div>
            <div class="example-note">
                ✅ 1080×1920<br>
                ✅ Perfect for mobile<br>
                ✅ TikTok/Reels style
            </div>
        </div>
        
        <!-- INCORRECT -->
        <div class="example-card incorrect">
            <div class="example-visual">
                <div class="phone-mockup horizontal">
                    <div class="video-mockup"></div>
                </div>
            </div>
            <div class="example-label">
                <i class="fas fa-times-circle"></i>
                <span>Horizontal (16:9)</span>
            </div>
            <div class="example-note">
                ❌ 1920×1080<br>
                ❌ Not optimized<br>
                ❌ YouTube style
            </div>
        </div>
    </div>
    
    <div class="guide-tips">
        <div class="tip-item">
            <i class="fas fa-lightbulb"></i>
            <span><strong>Tip:</strong> Hold your phone vertically while recording</span>
        </div>
        <div class="tip-item">
            <i class="fas fa-mobile-alt"></i>
            <span><strong>Recommended:</strong> Use your phone's camera app in portrait mode</span>
        </div>
    </div>
</div>
```

### 3. Player Vertical (Pour Preview)

```css
/* Video Player Vertical Style */
.video-player-wrapper.vertical {
    max-width: 400px; /* Largeur fixe pour vertical */
    margin: 0 auto;
    background: rgba(0, 0, 0, 0.5);
    border-radius: 20px;
    overflow: hidden;
    box-shadow: 0 10px 40px rgba(255, 20, 147, 0.3);
}

.video-player-wrapper.vertical .video-player {
    width: 100%;
    height: auto;
    aspect-ratio: 9 / 16; /* Force le ratio 9:16 */
    object-fit: cover;
}

/* Phone Mockup pour guidance */
.phone-mockup {
    width: 120px;
    height: 200px;
    border: 3px solid rgba(255, 255, 255, 0.3);
    border-radius: 20px;
    padding: 10px;
    position: relative;
    background: rgba(0, 0, 0, 0.3);
}

.phone-mockup.vertical {
    /* Normal */
}

.phone-mockup.horizontal {
    transform: rotate(90deg);
    opacity: 0.5;
}

.video-mockup {
    width: 100%;
    height: 100%;
    background: linear-gradient(135deg, #ff1493, #8a2be2);
    border-radius: 10px;
}

/* Examples Grid */
.guide-examples {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 20px;
    margin: 20px 0;
}

.example-card {
    background: rgba(255, 255, 255, 0.05);
    border: 2px solid rgba(255, 255, 255, 0.1);
    border-radius: 15px;
    padding: 20px;
    text-align: center;
    transition: all 0.3s ease;
}

.example-card.correct {
    border-color: rgba(76, 175, 80, 0.5);
}

.example-card.incorrect {
    border-color: rgba(244, 67, 54, 0.5);
}

.example-card:hover {
    transform: translateY(-5px);
}

.example-visual {
    margin-bottom: 15px;
    display: flex;
    justify-content: center;
}

.example-label {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    margin-bottom: 10px;
    font-weight: 600;
    font-size: 1.05rem;
}

.example-card.correct .example-label {
    color: #4CAF50;
}

.example-card.incorrect .example-label {
    color: #f44336;
}

.example-note {
    font-size: 0.85rem;
    color: rgba(255, 255, 255, 0.6);
    line-height: 1.6;
}
```

---

## 🎨 FICHIER COMPLET MODIFIÉ

Voici le wizard vidéo modifié avec validation verticale:

```html
{% extends 'unicorn/wizard/base.html' %}
{% load modular_json_translation %}

{% block step_content %}
<!-- Header Stats -->
<div class="video-header">
    <div class="stats-card">
        <div class="stat-icon">📈</div>
        <div class="stat-content">
            <div class="stat-value">15x</div>
            <div class="stat-label">{% tm "more_engagement" "components/unicorn" "More Engagement" %}</div>
        </div>
    </div>
    <div class="stats-card">
        <div class="stat-icon">👁️</div>
        <div class="stat-content">
            <div class="stat-value">+250%</div>
            <div class="stat-label">{% tm "more_views" "components/unicorn" "More Profile Views" %}</div>
        </div>
    </div>
    <div class="stats-card">
        <div class="stat-icon">💰</div>
        <div class="stat-content">
            <div class="stat-value">+180%</div>
            <div class="stat-label">{% tm "more_bookings" "components/unicorn" "More Bookings" %}</div>
        </div>
    </div>
</div>

<!-- ✅ NOUVEAU: Orientation Guide -->
<div class="orientation-guide">
    <div class="guide-header">
        <h4>📱 {% tm "vertical_video_required" "components/unicorn" "Vertical Video Required" %}</h4>
        <span class="badge-info">{% tm "like_tiktok" "components/unicorn" "Like TikTok/Reels" %}</span>
    </div>
    
    <div class="guide-examples">
        <!-- CORRECT -->
        <div class="example-card correct">
            <div class="example-visual">
                <div class="phone-mockup vertical">
                    <div class="video-mockup"></div>
                </div>
            </div>
            <div class="example-label">
                <i class="fas fa-check-circle"></i>
                <span>{% tm "vertical" "components/unicorn" "Vertical (9:16)" %}</span>
            </div>
            <div class="example-note">
                ✅ 1080×1920<br>
                ✅ {% tm "perfect_mobile" "components/unicorn" "Perfect for mobile" %}<br>
                ✅ TikTok/Reels
            </div>
        </div>
        
        <!-- INCORRECT -->
        <div class="example-card incorrect">
            <div class="example-visual">
                <div class="phone-mockup horizontal">
                    <div class="video-mockup"></div>
                </div>
            </div>
            <div class="example-label">
                <i class="fas fa-times-circle"></i>
                <span>{% tm "horizontal" "components/unicorn" "Horizontal (16:9)" %}</span>
            </div>
            <div class="example-note">
                ❌ 1920×1080<br>
                ❌ {% tm "not_optimized" "components/unicorn" "Not optimized" %}<br>
                ❌ YouTube style
            </div>
        </div>
    </div>
    
    <div class="guide-tips">
        <div class="tip-item">
            <i class="fas fa-lightbulb"></i>
            <span><strong>{% tm "tip" "components/unicorn" "Tip" %}:</strong> {% tm "hold_phone_vertical" "components/unicorn" "Hold your phone vertically while recording" %}</span>
        </div>
        <div class="tip-item">
            <i class="fas fa-mobile-alt"></i>
            <span><strong>{% tm "recommended" "components/unicorn" "Recommended" %}:</strong> {% tm "use_phone_camera" "components/unicorn" "Use your phone's camera app in portrait mode" %}</span>
        </div>
    </div>
</div>

<!-- Existing Video Display -->
{% if existing_video %}
<div class="existing-video-section">
    <div class="section-header">
        <h3>📹 {% tm "current_video" "components/unicorn" "Your Current Video" %}</h3>
        <span class="badge badge-success">✓ {% tm "active" "components/unicorn" "Active" %}</span>
    </div>
    <!-- ✅ MODIFIÉ: Player vertical -->
    <div class="video-player-wrapper vertical">
        <video controls class="video-player" poster="/static/images/video-placeholder.jpg">
            <source src="{{ existing_video.supabase_url }}" type="video/mp4">
            Your browser does not support the video tag.
        </video>
        <div class="video-meta">
            <div class="meta-item">
                <i class="fas fa-calendar"></i>
                <span>{{ existing_video.created_at|date:"d M Y" }}</span>
            </div>
            <div class="meta-item">
                <i class="fas fa-file-video"></i>
                <span>{{ existing_video.get_formatted_size }}</span>
            </div>
        </div>
    </div>
</div>
{% endif %}

<!-- Upload Zone -->
<div class="upload-section">
    <div class="section-header">
        <h3>🎬 {% if existing_video %}{% tm "replace_video" "components/unicorn" "Replace Video" %}{% else %}{% tm "upload_video" "components/unicorn" "Upload Video" %}{% endif %}</h3>
        <span class="badge badge-optional">{% tm "optional" "components/unicorn" "Optional" %}</span>
    </div>
    
    <div class="drop-zone" id="drop-zone">
        <div class="drop-zone-content">
            <div class="upload-icon">📱</div>
            <div class="upload-title">{% tm "drag_drop_video" "components/unicorn" "Drag & Drop your vertical video here" %}</div>
            <div class="upload-divider">{% tm "or" "components/unicorn" "or" %}</div>
            <button type="button" class="btn-browse" id="btn-browse">
                <i class="fas fa-folder-open"></i>
                {% tm "browse_files" "components/unicorn" "Browse Files" %}
            </button>
            <input type="file" name="video" id="video-upload" accept="video/*" style="display: none;">
            
            <div class="upload-requirements">
                <div class="req-item">
                    <i class="fas fa-check-circle"></i>
                    <span>📱 {% tm "vertical_9_16" "components/unicorn" "Vertical format (9:16)" %}</span>
                </div>
                <div class="req-item">
                    <i class="fas fa-check-circle"></i>
                    <span>{% tm "max_size_100mb" "components/unicorn" "Max size: 100MB" %}</span>
                </div>
                <div class="req-item">
                    <i class="fas fa-check-circle"></i>
                    <span>{% tm "formats_mp4_webm" "components/unicorn" "Formats: MP4, WebM" %}</span>
                </div>
                <div class="req-item">
                    <i class="fas fa-check-circle"></i>
                    <span>{% tm "max_duration_60s" "components/unicorn" "Max duration: 60 seconds" %}</span>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Upload Progress -->
    <div class="upload-progress" id="upload-progress" style="display: none;">
        <div class="progress-header">
            <span class="progress-title">⏳ {% tm "uploading" "components/unicorn" "Uploading..." %}</span>
            <span class="progress-percentage" id="progress-percentage">0%</span>
        </div>
        <div class="progress-bar-container">
            <div class="progress-bar" id="progress-bar"></div>
        </div>
        <div class="progress-info">
            <span id="upload-status">{% tm "preparing_upload" "components/unicorn" "Preparing upload..." %}</span>
        </div>
    </div>
</div>

<!-- Preview New Video -->
<div id="preview-section" style="display: none;">
    <div class="section-header">
        <h3>👁️ {% tm "preview" "components/unicorn" "Preview" %}</h3>
        <button type="button" class="btn-remove" id="btn-remove-video">
            <i class="fas fa-trash"></i>
            {% tm "remove" "components/unicorn" "Remove" %}
        </button>
    </div>
    <!-- ✅ MODIFIÉ: Player vertical -->
    <div class="video-player-wrapper vertical">
        <video controls class="video-player" id="preview-video"></video>
        <div class="video-meta" id="video-meta">
            <div class="meta-item">
                <i class="fas fa-arrows-alt-v"></i>
                <span id="video-dimensions">--×--</span>
            </div>
            <div class="meta-item">
                <i class="fas fa-video"></i>
                <span id="video-duration">--:--</span>
            </div>
            <div class="meta-item">
                <i class="fas fa-hdd"></i>
                <span id="video-size">-- MB</span>
            </div>
        </div>
    </div>
</div>

<style>
/* ... existing styles ... */

/* ✅ NOUVEAU: Orientation Guide Styles */
.orientation-guide {
    background: rgba(255, 20, 147, 0.1);
    border: 2px solid rgba(255, 20, 147, 0.3);
    border-radius: 20px;
    padding: 25px;
    margin-bottom: 25px;
}

.guide-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}

.guide-header h4 {
    margin: 0;
    font-size: 1.3rem;
    color: #ffffff;
}

.badge-info {
    background: rgba(33, 150, 243, 0.2);
    color: #2196F3;
    padding: 6px 12px;
    border-radius: 15px;
    font-size: 0.85rem;
    border: 1px solid rgba(33, 150, 243, 0.4);
}

.guide-examples {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 20px;
    margin: 20px 0;
}

.example-card {
    background: rgba(255, 255, 255, 0.05);
    border: 2px solid rgba(255, 255, 255, 0.1);
    border-radius: 15px;
    padding: 20px;
    text-align: center;
    transition: all 0.3s ease;
}

.example-card.correct {
    border-color: rgba(76, 175, 80, 0.5);
    background: rgba(76, 175, 80, 0.05);
}

.example-card.incorrect {
    border-color: rgba(244, 67, 54, 0.5);
    background: rgba(244, 67, 54, 0.05);
}

.example-card:hover {
    transform: translateY(-3px);
}

.example-visual {
    margin-bottom: 15px;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 220px;
}

.phone-mockup {
    width: 110px;
    height: 200px;
    border: 3px solid rgba(255, 255, 255, 0.3);
    border-radius: 20px;
    padding: 8px;
    position: relative;
    background: rgba(0, 0, 0, 0.4);
    transition: all 0.3s ease;
}

.example-card.correct .phone-mockup {
    border-color: rgba(76, 175, 80, 0.6);
}

.example-card.incorrect .phone-mockup {
    border-color: rgba(244, 67, 54, 0.6);
}

.phone-mockup.horizontal {
    transform: rotate(90deg);
    opacity: 0.7;
}

.phone-mockup::before {
    content: '';
    position: absolute;
    top: 8px;
    left: 50%;
    transform: translateX(-50%);
    width: 40px;
    height: 4px;
    background: rgba(255, 255, 255, 0.2);
    border-radius: 2px;
}

.video-mockup {
    width: 100%;
    height: 100%;
    background: linear-gradient(135deg, #ff1493, #8a2be2);
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 2rem;
}

.example-card.correct .video-mockup::after {
    content: '✓';
    color: white;
}

.example-card.incorrect .video-mockup::after {
    content: '✗';
    color: white;
}

.example-label {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    margin-bottom: 10px;
    font-weight: 600;
    font-size: 1.05rem;
}

.example-card.correct .example-label {
    color: #4CAF50;
}

.example-card.incorrect .example-label {
    color: #f44336;
}

.example-note {
    font-size: 0.85rem;
    color: rgba(255, 255, 255, 0.7);
    line-height: 1.8;
}

.guide-tips {
    display: flex;
    flex-direction: column;
    gap: 12px;
    margin-top: 20px;
    padding-top: 20px;
    border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.tip-item {
    display: flex;
    align-items: center;
    gap: 10px;
    color: rgba(255, 255, 255, 0.8);
    font-size: 0.95rem;
    background: rgba(255, 255, 255, 0.03);
    padding: 12px;
    border-radius: 10px;
}

.tip-item i {
    color: #FFC107;
    font-size: 1.2rem;
}

/* ✅ MODIFIÉ: Video Player Vertical Style */
.video-player-wrapper.vertical {
    max-width: 400px;
    margin: 0 auto;
    background: rgba(0, 0, 0, 0.5);
    border-radius: 20px;
    overflow: hidden;
    box-shadow: 0 10px 40px rgba(255, 20, 147, 0.3);
}

.video-player-wrapper.vertical .video-player {
    width: 100%;
    height: auto;
    aspect-ratio: 9 / 16;
    object-fit: cover;
}

/* Responsive */
@media (max-width: 768px) {
    .video-header {
        grid-template-columns: 1fr;
    }
    
    .guide-examples {
        grid-template-columns: 1fr;
    }
    
    .phone-mockup {
        width: 90px;
        height: 160px;
    }
    
    .video-player-wrapper.vertical {
        max-width: 100%;
    }
}
</style>

<script>
document.addEventListener('DOMContentLoaded', function() {
    const dropZone = document.getElementById('drop-zone');
    const btnBrowse = document.getElementById('btn-browse');
    const videoUpload = document.getElementById('video-upload');
    const previewSection = document.getElementById('preview-section');
    const previewVideo = document.getElementById('preview-video');
    const uploadProgress = document.getElementById('upload-progress');
    const btnRemove = document.getElementById('btn-remove-video');
    
    // Browse button
    btnBrowse.addEventListener('click', (e) => {
        e.stopPropagation();
        videoUpload.click();
    });
    
    // Drop zone click
    dropZone.addEventListener('click', () => {
        videoUpload.click();
    });
    
    // Drag & Drop
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
    });
    
    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('drag-over');
    });
    
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            videoUpload.files = files;
            handleVideoSelect(files[0]);
        }
    });
    
    // File input change
    videoUpload.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            handleVideoSelect(file);
        }
    });
    
    // Remove video
    btnRemove.addEventListener('click', () => {
        videoUpload.value = '';
        previewSection.style.display = 'none';
        uploadProgress.style.display = 'none';
        URL.revokeObjectURL(previewVideo.src);
    });
    
    // ✅ NOUVEAU: Validation orientation
    async function validateVideoOrientation(file) {
        return new Promise((resolve, reject) => {
            const video = document.createElement('video');
            video.preload = 'metadata';
            
            video.onloadedmetadata = function() {
                URL.revokeObjectURL(video.src);
                
                const width = this.videoWidth;
                const height = this.videoHeight;
                const aspectRatio = width / height;
                
                console.log(`📐 Video dimensions: ${width}×${height}`);
                console.log(`📊 Aspect ratio: ${aspectRatio.toFixed(2)}`);
                
                // Vertical: height > width
                // Ratio 9:16 = 0.5625
                // On accepte une marge: 0.4 à 0.7 (pour différentes variantes verticales)
                if (aspectRatio >= 0.4 && aspectRatio <= 0.7) {
                    // ✅ VERTICAL
                    resolve({
                        valid: true,
                        width: width,
                        height: height,
                        aspectRatio: aspectRatio,
                        orientation: 'vertical'
                    });
                } else if (aspectRatio > 0.7 && aspectRatio < 1.3) {
                    // ⚠️ CARRÉ
                    resolve({
                        valid: false,
                        width: width,
                        height: height,
                        aspectRatio: aspectRatio,
                        orientation: 'square',
                        message: '⚠️ Video is square format.\n\nPlease use vertical format (9:16) like TikTok/Reels!\n\nHold your phone vertically when recording.'
                    });
                } else {
                    // ❌ HORIZONTAL
                    resolve({
                        valid: false,
                        width: width,
                        height: height,
                        aspectRatio: aspectRatio,
                        orientation: 'horizontal',
                        message: '❌ Video is horizontal format.\n\nPlease use vertical format (9:16) like TikTok/Reels!\n\nHold your phone vertically when recording.'
                    });
                }
            };
            
            video.onerror = function() {
                reject(new Error('Could not load video metadata'));
            };
            
            video.src = URL.createObjectURL(file);
        });
    }
    
    async function handleVideoSelect(file) {
        // Validate file type
        if (!file.type.startsWith('video/')) {
            alert('⚠️ Please select a valid video file!');
            return;
        }
        
        // Validate file size (100MB)
        const maxSize = 100 * 1024 * 1024;
        if (file.size > maxSize) {
            alert('⚠️ Video file is too large! Maximum size is 100MB.');
            videoUpload.value = '';
            return;
        }
        
        // ✅ NOUVEAU: Validate orientation FIRST
        try {
            const validation = await validateVideoOrientation(file);
            
            if (!validation.valid) {
                // Show detailed error with orientation info
                const confirmUpload = confirm(
                    validation.message + '\n\n' +
                    `Your video: ${validation.width}×${validation.height} (${validation.orientation})\n` +
                    `Required: Vertical (ex: 1080×1920)\n\n` +
                    'Do you want to upload anyway? (Not recommended)'
                );
                
                if (!confirmUpload) {
                    videoUpload.value = '';
                    return;
                }
            } else {
                console.log('✅ Video orientation is correct (vertical)');
            }
            
            // Show preview
            const videoURL = URL.createObjectURL(file);
            previewVideo.src = videoURL;
            previewSection.style.display = 'block';
            
            // Update meta with dimensions
            const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
            document.getElementById('video-size').textContent = sizeMB + ' MB';
            document.getElementById('video-dimensions').textContent = `${validation.width}×${validation.height}`;
            
            // Get video duration
            previewVideo.addEventListener('loadedmetadata', () => {
                const duration = previewVideo.duration;
                const minutes = Math.floor(duration / 60);
                const seconds = Math.floor(duration % 60);
                document.getElementById('video-duration').textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;
                
                // Validate duration (60 seconds max)
                if (duration > 60) {
                    alert('⚠️ Video is too long! Maximum duration is 60 seconds.');
                    btnRemove.click();
                }
            }, { once: true });
            
            // Simulate upload progress (for visual feedback)
            simulateUploadProgress();
            
        } catch (error) {
            console.error('Error validating video:', error);
            alert('⚠️ Could not validate video orientation. Please try again.');
            videoUpload.value = '';
        }
    }
    
    function simulateUploadProgress() {
        uploadProgress.style.display = 'block';
        const progressBar = document.getElementById('progress-bar');
        const progressPercentage = document.getElementById('progress-percentage');
        const uploadStatus = document.getElementById('upload-status');
        
        let progress = 0;
        const interval = setInterval(() => {
            progress += 5;
            if (progress >= 100) {
                progress = 100;
                clearInterval(interval);
                uploadStatus.textContent = '✅ {% tm "ready_to_save" "components/unicorn" "Ready to save!" %}';
                setTimeout(() => {
                    uploadProgress.style.display = 'none';
                }, 2000);
            }
            progressBar.style.width = progress + '%';
            progressPercentage.textContent = progress + '%';
            
            if (progress < 30) {
                uploadStatus.textContent = '📤 {% tm "uploading_video" "components/unicorn" "Uploading video..." %}';
            } else if (progress < 70) {
                uploadStatus.textContent = '🎬 {% tm "processing_video" "components/unicorn" "Processing video..." %}';
            } else if (progress < 100) {
                uploadStatus.textContent = '✨ {% tm "finalizing" "components/unicorn" "Finalizing..." %}';
            }
        }, 50);
    }
});
</script>
{% endblock %}
```

---

## 🎯 RÉSUMÉ DES MODIFICATIONS

### 1. UI/UX
- ✅ Guide visuel montrant vertical vs horizontal
- ✅ Badge "Like TikTok/Reels"
- ✅ Icône 📱 au lieu de 🎥
- ✅ Player vidéo centré et format vertical

### 2. Validation
- ✅ Check ratio d'aspect (0.4 à 0.7 = vertical)
- ✅ Dimensions affichées (ex: 1080×1920)
- ✅ Message d'erreur clair si horizontal
- ✅ Option de forcer l'upload (mais déconseillé)

### 3. Expérience Utilisateur
- ✅ Message avant upload
- ✅ Feedback instantané
- ✅ Preview verticale adaptée
- ✅ Conseils pratiques

---

## 📊 TESTING

**Vidéos de test:**
- ✅ Vertical (1080×1920) → Accepté
- ✅ Vertical (720×1280) → Accepté  
- ⚠️ Carré (1080×1080) → Avertissement + Option forcer
- ❌ Horizontal (1920×1080) → Avertissement + Option forcer

---

## 💡 OPTIONS STRICTES vs FLEXIBLES

### Option 1: STRICT (Recommandé)
```javascript
// Refuser catégoriquement les vidéos non-verticales
if (!validation.valid) {
    alert(validation.message);
    videoUpload.value = '';
    return;  // Pas d'option "upload quand même"
}
```

### Option 2: FLEXIBLE (Actuel)
```javascript
// Permettre upload mais avec avertissement fort
if (!validation.valid) {
    const confirmUpload = confirm(validation.message + '\n\nUpload anyway?');
    if (!confirmUpload) {
        videoUpload.value = '';
        return;
    }
}
```

**Mon conseil:** Option 2 (flexible) pour commencer, Option 1 (strict) quand tu as assez de contenu.

