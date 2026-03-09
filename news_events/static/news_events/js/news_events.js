// News & Events Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize any interactive features for the news/events page
    
    // Add smooth scroll behavior for better UX
    const newsEventSections = document.querySelectorAll('.news-event-section');
    
    // Optional: Add intersection observer for fade-in animations
    if ('IntersectionObserver' in window) {
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver(function(entries) {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }
            });
        }, observerOptions);

        newsEventSections.forEach(section => {
            section.style.opacity = '0';
            section.style.transform = 'translateY(20px)';
            section.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
            observer.observe(section);
        });
    }

    // Arrow navigation for media gallery
    const newsEventGalleries = document.querySelectorAll('.news-event-media-gallery');
    
    newsEventGalleries.forEach(gallery => {
        const mainMediaWrapper = gallery.querySelector('.main-media-wrapper');
        const mediaDataItems = Array.from(gallery.querySelectorAll('.media-data'));
        const prevBtn = gallery.querySelector('.media-nav-prev');
        const nextBtn = gallery.querySelector('.media-nav-next');
        
        if (mediaDataItems.length <= 1) {
            if (prevBtn) prevBtn.style.display = 'none';
            if (nextBtn) nextBtn.style.display = 'none';
            return;
        }
        
        let currentIndex = 0;
        
        function showMedia(index) {
            if (index < 0) index = mediaDataItems.length - 1;
            if (index >= mediaDataItems.length) index = 0;
            currentIndex = index;
            
            const item = mediaDataItems[currentIndex];
            const mediaType = item.dataset.type;
            const imageUrl = item.dataset.image || '';
            const videoUrl = item.dataset.videoUrl || '';
            const videoFile = item.dataset.videoFile || '';
            const mediaText = item.dataset.text || '';
            
            if (!mainMediaWrapper) return;
            
            const currentVideo = mainMediaWrapper.querySelector('.video-file');
            if (currentVideo) currentVideo.pause();
            
            mainMediaWrapper.innerHTML = '';
            mainMediaWrapper.setAttribute('data-media-id', item.dataset.id);
            mainMediaWrapper.setAttribute('data-media-type', mediaType);
            
            if (mediaType === 'image' && imageUrl) {
                const img = document.createElement('img');
                img.src = imageUrl;
                img.alt = 'News/Event image';
                img.className = 'main-media-content';
                mainMediaWrapper.appendChild(img);
                if (mediaText) {
                    const overlay = document.createElement('div');
                    overlay.className = 'main-media-text-overlay';
                    const p = document.createElement('p');
                    p.textContent = mediaText;
                    overlay.appendChild(p);
                    mainMediaWrapper.appendChild(overlay);
                }
            } else if (mediaType === 'video') {
                if (videoUrl) {
                    const videoContainer = document.createElement('div');
                    videoContainer.className = 'video-container';
                    const iframe = document.createElement('iframe');
                    iframe.src = videoUrl;
                    iframe.frameBorder = '0';
                    iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
                    iframe.allowFullscreen = true;
                    iframe.className = 'main-media-content video-embed';
                    videoContainer.appendChild(iframe);
                    mainMediaWrapper.appendChild(videoContainer);
                } else if (videoFile) {
                    const videoEl = document.createElement('video');
                    videoEl.controls = true;
                    videoEl.className = 'main-media-content video-file';
                    const source = document.createElement('source');
                    source.src = videoFile;
                    source.type = 'video/mp4';
                    videoEl.appendChild(source);
                    videoEl.appendChild(document.createTextNode('Your browser does not support the video tag.'));
                    mainMediaWrapper.appendChild(videoEl);
                }
                if (mediaText) {
                    const overlay = document.createElement('div');
                    overlay.className = 'main-media-text-overlay';
                    const p = document.createElement('p');
                    p.textContent = mediaText;
                    overlay.appendChild(p);
                    mainMediaWrapper.appendChild(overlay);
                }
            }
        }
        
        if (prevBtn) prevBtn.addEventListener('click', () => showMedia(currentIndex - 1));
        if (nextBtn) nextBtn.addEventListener('click', () => showMedia(currentIndex + 1));
    });

    // Handle video play/pause - use delegation for dynamically added videos
    document.addEventListener('play', function(e) {
        if (e.target.tagName === 'VIDEO' && e.target.classList.contains('video-file')) {
            document.querySelectorAll('.video-file').forEach(other => {
                if (other !== e.target && !other.paused) other.pause();
            });
        }
    }, true);

    // Lazy load images if not already handled by browser
    if ('loading' in HTMLImageElement.prototype) {
        // Browser supports native lazy loading
        const images = document.querySelectorAll('img[loading="lazy"]');
        images.forEach(img => {
            img.src = img.src; // Trigger load
        });
    } else {
        // Fallback for browsers without native lazy loading
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src || img.src;
                    img.classList.remove('lazy');
                    observer.unobserve(img);
                }
            });
        });

        document.querySelectorAll('img.lazy').forEach(img => {
            imageObserver.observe(img);
        });
    }
});

