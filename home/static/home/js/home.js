// Notification Banner Setup
document.addEventListener('DOMContentLoaded', function() {
    // Calculate and set slider height based on header and notification banner
    function setSliderHeight() {
        const header = document.querySelector('header');
        const notificationBanner = document.querySelector('.notification-banner');
        const sliderSection = document.querySelector('.hero-slider-section');
        
        if (sliderSection) {
            let totalHeight = 0;
            
            // Get header height
            if (header) {
                const headerHeight = header.offsetHeight;
                totalHeight += headerHeight;
                document.documentElement.style.setProperty('--header-height', headerHeight + 'px');
            } else {
                document.documentElement.style.setProperty('--header-height', '100px');
            }
            
            // Get notification banner height if present
            if (notificationBanner) {
                const notificationHeight = notificationBanner.offsetHeight;
                totalHeight += notificationHeight;
                document.documentElement.style.setProperty('--notification-height', notificationHeight + 'px');
            } else {
                document.documentElement.style.setProperty('--notification-height', '0px');
            }
            
            // Set slider height to fill remaining viewport
            const sliderHeight = window.innerHeight - totalHeight;
            
            // Respect responsive min-heights based on screen size
            const windowWidth = window.innerWidth;
            let minHeight = 500; // Default min-height
            
            if (windowWidth <= 360) {
                minHeight = 320;
            } else if (windowWidth <= 480) {
                minHeight = 350;
            } else if (windowWidth <= 768) {
                minHeight = 400;
            } else if (windowWidth <= 1023) {
                minHeight = 450;
            }
            
            // Use the larger of calculated height or min-height
            const finalHeight = Math.max(sliderHeight, minHeight);
            sliderSection.style.height = finalHeight + 'px';
        }
    }
    
    // Set initial height
    setSliderHeight();
    
    // Recalculate on window resize
    let resizeTimer;
    window.addEventListener('resize', function() {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(setSliderHeight, 100);
    });
    
    // Recalculate after images load (in case header height changes)
    window.addEventListener('load', setSliderHeight);
    
    const notificationBanner = document.querySelector('.notification-banner');
    if (notificationBanner) {
        const scrollSpeed = parseInt(notificationBanner.getAttribute('data-scroll-speed')) || 60;
        const animationDuration = (180 / scrollSpeed).toFixed(1);
        const notificationText = notificationBanner.querySelector('.notification-text');
        if (notificationText) {
            notificationText.style.animation = `scroll-text ${animationDuration}s linear infinite`;
        }
    }

    // Hero Slider Functionality
    const heroSlider = document.querySelector('.hero-slider');
    if (heroSlider) {
        const slides = heroSlider.querySelectorAll('.hero-slide');
        const dots = heroSlider.querySelectorAll('.slider-dot');
        let currentSlide = 0;
        let slideInterval;
        const interval = parseInt(heroSlider.getAttribute('data-slider-interval')) || 5000;

        function showSlide(index) {
            slides.forEach(slide => slide.classList.remove('active'));
            dots.forEach(dot => dot.classList.remove('active'));

            if (slides[index]) slides[index].classList.add('active');
            if (dots[index]) dots[index].classList.add('active');
            currentSlide = index;
        }

        function nextSlide() {
            if (slides.length === 0) return;
            const next = (currentSlide + 1) % slides.length;
            showSlide(next);
        }

        function startAutoSlide() {
            stopAutoSlide();
            if (interval > 0 && slides.length > 1) {
                slideInterval = setInterval(nextSlide, interval);
            }
        }

        function stopAutoSlide() {
            clearInterval(slideInterval);
        }

        // Dot navigation
        dots.forEach((dot, index) => {
            dot.addEventListener('click', function() {
                stopAutoSlide();
                showSlide(index);
                startAutoSlide();
            });
        });

        // Pause on hover
        if (interval > 0 && slides.length > 1) {
            heroSlider.addEventListener('mouseenter', stopAutoSlide);
            heroSlider.addEventListener('mouseleave', startAutoSlide);
        }

        // Start auto-slide
        if (slides.length > 1 && interval > 0) {
            startAutoSlide();
        }
    }


    // Service Van Slider Functionality
    const serviceVanSlider = document.getElementById('serviceVanSlider');
    if (serviceVanSlider) {
        const vanSlides = serviceVanSlider.querySelectorAll('.service-van-slide');
        let currentVanSlide = 0;
        let vanInterval;

        function showVanSlide(index) {
            if (vanSlides.length === 0) return;
            
            vanSlides.forEach(slide => slide.classList.remove('active'));
            
            if (vanSlides[index]) {
                vanSlides[index].classList.add('active');
            }
            currentVanSlide = index;
        }

        function nextVanSlide() {
            if (vanSlides.length === 0) return;
            const next = (currentVanSlide + 1) % vanSlides.length;
            showVanSlide(next);
        }

        function startVanAutoSlide() {
            if (vanSlides.length > 1) {
                vanInterval = setInterval(nextVanSlide, 1500); // 1 second = 1000ms
            }
        }

        function stopVanAutoSlide() {
            clearInterval(vanInterval);
        }

        // Pause on hover
        if (serviceVanSlider) {
            serviceVanSlider.addEventListener('mouseenter', stopVanAutoSlide);
            serviceVanSlider.addEventListener('mouseleave', startVanAutoSlide);
        }

        // Start auto-slide
        if (vanSlides.length > 1) {
            startVanAutoSlide();
        }
    }

    // Reviews Slider Functionality
    const reviewsSlider = document.getElementById('reviewsSlider');
    if (reviewsSlider) {
        const reviewSlides = reviewsSlider.querySelectorAll('.reviews-slide');
        const reviewDots = reviewsSlider.querySelectorAll('.reviews-slider-dot');
        let currentReviewSlide = 0;
        let reviewInterval;

        function showReviewSlide(index) {
            if (reviewSlides.length === 0) return;

            reviewSlides.forEach(slide => slide.classList.remove('active'));
            reviewDots.forEach(dot => dot.classList.remove('active'));

            if (reviewSlides[index]) reviewSlides[index].classList.add('active');
            if (reviewDots[index]) reviewDots[index].classList.add('active');
            currentReviewSlide = index;
        }

        function nextReviewSlide() {
            if (reviewSlides.length === 0) return;
            const next = (currentReviewSlide + 1) % reviewSlides.length;
            showReviewSlide(next);
        }

        function prevReviewSlide() {
            if (reviewSlides.length === 0) return;
            const prev = currentReviewSlide === 0 ? reviewSlides.length - 1 : currentReviewSlide - 1;
            showReviewSlide(prev);
        }

        function startReviewAutoSlide() {
            stopReviewAutoSlide();
            if (reviewSlides.length > 1) {
                reviewInterval = setInterval(nextReviewSlide, 4000);
            }
        }

        function stopReviewAutoSlide() {
            clearInterval(reviewInterval);
        }

        // Arrow button navigation
        const prevBtn = reviewsSlider.querySelector('.reviews-slider-prev');
        const nextBtn = reviewsSlider.querySelector('.reviews-slider-next');
        if (prevBtn) {
            prevBtn.addEventListener('click', function() {
                stopReviewAutoSlide();
                prevReviewSlide();
                startReviewAutoSlide();
            });
        }
        if (nextBtn) {
            nextBtn.addEventListener('click', function() {
                stopReviewAutoSlide();
                nextReviewSlide();
                startReviewAutoSlide();
            });
        }

        // Dot navigation
        reviewDots.forEach((dot, index) => {
            dot.addEventListener('click', function() {
                stopReviewAutoSlide();
                showReviewSlide(index);
                startReviewAutoSlide();
            });
        });

        // Pause on hover
        reviewsSlider.addEventListener('mouseenter', stopReviewAutoSlide);
        reviewsSlider.addEventListener('mouseleave', startReviewAutoSlide);

        // Start auto-slide
        if (reviewSlides.length > 1) {
            startReviewAutoSlide();
        }
    }

    // Get CSRF token from cookie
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
    
    // Update cart count in header
    function updateCartCount(count) {
        const cartCountBadge = document.querySelector('.cart-icon .cart-count');
        if (cartCountBadge) {
            if (count > 0) {
                cartCountBadge.textContent = count;
                cartCountBadge.style.display = 'flex';
            } else {
                cartCountBadge.textContent = '';
                cartCountBadge.style.display = 'none';
            }
        }
    }
    
    // Add to Cart function (same as products page)
    function addToCart(tyreId, quantity, includeFitting, button, productName) {
        const formData = new FormData();
        formData.append('quantity', quantity);
        formData.append('include_fitting', includeFitting ? 'true' : 'false');
        formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
        
        // Disable button during request
        if (button) {
            button.disabled = true;
            const originalHTML = button.innerHTML;
            button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Adding...';
            
            fetch(`/cart/add/${tyreId}/`, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                },
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Visual feedback
                    button.innerHTML = '<i class="fas fa-check"></i> Added!';
                    button.style.background = 'linear-gradient(135deg, #28a745 0%, #1e7e34 100%)';
                    
                    // Update cart count in header
                    updateCartCount(data.cart_count);
                    
                    // Open cart sidebar automatically
                    if (typeof window.openCartSidebar === 'function') {
                        window.openCartSidebar();
                    }
                    
                    setTimeout(() => {
                        button.innerHTML = originalHTML;
                        button.style.background = '';
                        button.disabled = false;
                    }, 2000);
                } else {
                    alert(data.message || 'Error adding item to cart');
                    button.innerHTML = originalHTML;
                    button.disabled = false;
                }
            })
            .catch(error => {
                console.error('Error adding to cart:', error);
                alert('Error adding item to cart. Please try again.');
                if (button) {
                    button.innerHTML = button.getAttribute('data-original-html') || '<i class="fas fa-shopping-cart"></i> Add to Cart';
                    button.disabled = false;
                }
            });
        }
    }
    
    // Add to Cart Functionality
    const addToCartButtons = document.querySelectorAll('.hot-sales-card .btn-add-to-cart, .hot-sales-card .add-to-cart-btn');
    addToCartButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.stopPropagation(); // Prevent card click event
            const tyreId = this.getAttribute('data-tyre-id');
            const productId = this.getAttribute('data-product-id');
            const productName = this.getAttribute('data-product-name');
            const productPrice = this.getAttribute('data-product-price');
            const selectedQuantity = '1'; /* Always add 1 tyre from hot sales */
            const selectedPrice = this.getAttribute('data-selected-price') || productPrice;
            
            if (tyreId) {
                // Use the add to cart function
                addToCart(tyreId, parseInt(selectedQuantity), false, this, productName);
            } else {
                // Store in sessionStorage for non-tyre products
                let cart = JSON.parse(sessionStorage.getItem('cart') || '[]');
                const existingItem = cart.find(item => item.id === productId);
                
                if (existingItem) {
                    existingItem.quantity += 1;
                } else {
                    cart.push({
                        id: productId,
                        name: productName,
                        price: productPrice,
                        quantity: 1
                    });
                }
                
                sessionStorage.setItem('cart', JSON.stringify(cart));
                
                // Visual feedback
                const originalText = this.innerHTML;
                this.innerHTML = '<i class="fas fa-check"></i> Added!';
                this.style.background = 'linear-gradient(135deg, #28a745 0%, #1e7e34 100%)';
                
                setTimeout(() => {
                    this.innerHTML = originalText;
                    this.style.background = '';
                }, 2000);
            }
        });
    });
});

