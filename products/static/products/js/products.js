// Products Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const filterForm = document.getElementById('filterForm');
    const filtersSidebar = document.getElementById('filtersSidebar');
    const toggleFiltersBtn = document.getElementById('toggleFilters');
    const closeFiltersBtn = document.getElementById('closeFilters');
    const clearFiltersBtn = document.getElementById('clearFilters');
    const sortSelect = document.getElementById('sort-select');
    const productsGrid = document.getElementById('productsGrid');
    const resultsCount = document.getElementById('resultsCount');
    
    let filterTimeout;
    let isLoading = false;
    
    // Cards use simplified layout - no quantity selection
    
    // Toggle filters sidebar on mobile
    if (toggleFiltersBtn) {
        toggleFiltersBtn.addEventListener('click', function() {
            filtersSidebar.classList.toggle('active');
            document.body.style.overflow = filtersSidebar.classList.contains('active') ? 'hidden' : '';
        });
    }
    
    if (closeFiltersBtn) {
        closeFiltersBtn.addEventListener('click', function() {
            filtersSidebar.classList.remove('active');
            document.body.style.overflow = '';
        });
    }
    
    // Clear all filters
    if (clearFiltersBtn) {
        clearFiltersBtn.addEventListener('click', function() {
            clearAllFilters();
        });
    }
    
    // Handle price range inputs and slider
    const minPriceInput = document.getElementById('min-price-input');
    const maxPriceInput = document.getElementById('max-price-input');
    const priceRangeSlider = document.getElementById('price-range-slider');
    
    if (minPriceInput && maxPriceInput) {
        // Handle min price input
        minPriceInput.addEventListener('input', function() {
            const minVal = parseInt(this.value) || 0;
            const maxVal = parseInt(maxPriceInput.value) || parseInt(maxPriceInput.max);
            
            // Ensure min doesn't exceed max
            if (minVal > maxVal && maxVal) {
                this.value = maxVal;
            }
            
            // Update slider position (visual only)
            if (priceRangeSlider && maxVal) {
                updateSliderFromInputs();
            }
            
            clearTimeout(filterTimeout);
            filterTimeout = setTimeout(() => {
                applyFilters();
            }, 500);
        });
        
        // Handle max price input
        maxPriceInput.addEventListener('input', function() {
            const minVal = parseInt(minPriceInput.value) || parseInt(minPriceInput.min);
            const maxVal = parseInt(this.value) || 0;
            
            // Ensure max doesn't go below min
            if (maxVal < minVal && minVal) {
                this.value = minVal;
            }
            
            // Update slider position
            if (priceRangeSlider) {
                priceRangeSlider.value = maxVal || priceRangeSlider.max;
            }
            
            clearTimeout(filterTimeout);
            filterTimeout = setTimeout(() => {
                applyFilters();
            }, 500);
        });
        
        // Handle slider movement (updates max input)
        if (priceRangeSlider) {
            priceRangeSlider.addEventListener('input', function() {
                const sliderVal = parseInt(this.value);
                maxPriceInput.value = sliderVal;
                
                clearTimeout(filterTimeout);
                filterTimeout = setTimeout(() => {
                    applyFilters();
                }, 300);
            });
        }
        
        // Helper function to update slider position
        function updateSliderFromInputs() {
            if (priceRangeSlider && maxPriceInput.value) {
                const maxVal = parseInt(maxPriceInput.value);
                if (maxVal >= parseInt(priceRangeSlider.min) && maxVal <= parseInt(priceRangeSlider.max)) {
                    priceRangeSlider.value = maxVal;
                }
            }
        }
    }
    
    
    // Handle filter changes with debouncing
    if (filterForm) {
        const filterInputs = filterForm.querySelectorAll('select, input[type="checkbox"]');
        
        filterInputs.forEach(input => {
            input.addEventListener('change', function() {
                clearTimeout(filterTimeout);
                filterTimeout = setTimeout(() => {
                    applyFilters();
                }, 300);
            });
        });
    }
    
    // Handle sort change
    if (sortSelect) {
        sortSelect.addEventListener('change', function() {
            applyFilters();
        });
    }
    
    // Apply filters function
    function applyFilters() {
        if (isLoading) return;
        
        isLoading = true;
        if (productsGrid) productsGrid.classList.add('products-grid-loading');
        
        // Get all filter values
        const formData = new FormData(filterForm);
        const params = new URLSearchParams();
        
        // Add form data
        for (const [key, value] of formData.entries()) {
            if (value) {
                params.append(key, value);
            }
        }
        
        // Add sort
        if (sortSelect && sortSelect.value) {
            params.append('sort', sortSelect.value);
        }
        
        // Get current page and search from URL
        const urlParams = new URLSearchParams(window.location.search);
        const currentPage = urlParams.get('page') || '1';
        params.append('page', currentPage);
        const searchVal = urlParams.get('search') || (document.querySelector('.products-search-input') && document.querySelector('.products-search-input').value);
        if (searchVal) params.append('search', searchVal);
        
        // Make AJAX request
        fetch(`${window.location.pathname}?${params.toString()}`, {
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => response.json())
        .then(data => {
            updateProductsGrid(data);
            updateURL(params.toString());
            isLoading = false;
            if (productsGrid) productsGrid.classList.remove('products-grid-loading');
        })
        .catch(error => {
            console.error('Error:', error);
            // Fallback to page reload
            window.location.href = `${window.location.pathname}?${params.toString()}`;
            isLoading = false;
            if (productsGrid) productsGrid.classList.remove('products-grid-loading');
        });
    }
    
    // Update products grid with AJAX data
    function updateProductsGrid(data) {
        if (!productsGrid) return;
        
        // Clear current grid
        productsGrid.innerHTML = '';
        
        if (data.tyres && data.tyres.length > 0) {
            // Create tyre cards
            data.tyres.forEach(tyre => {
                const card = createTyreCard(tyre);
                productsGrid.appendChild(card);
            });
            
            // Cards use simplified layout - no quantity selection to initialize
            
            // Update pagination if needed
            updatePagination(data);
        } else {
            // Show no results message
            productsGrid.innerHTML = `
                <div class="no-results">
                    <i class="fas fa-search"></i>
                    <h3>No tyres found</h3>
                    <p>Try adjusting your filters or search criteria</p>
                    <button class="btn-clear-filters" onclick="clearAllFilters()">Clear All Filters</button>
                </div>
            `;
        }
        
        // Update results count
        if (resultsCount) {
            const start = ((data.page_number - 1) * 24) + 1;
            const end = Math.min(data.page_number * 24, data.total_count);
            resultsCount.textContent = `Showing ${start}-${end} of ${data.total_count} tyres`;
        }
        
        // Scroll to top of grid
        productsGrid.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
    
    // Create a tyre card element
    function createTyreCard(tyre) {
        const card = document.createElement('div');
        card.className = 'tyre-card';
        
        let badges = '';
        if (tyre.is_on_sale) {
            if (tyre.discount && tyre.discount > 0) {
                badges += `<div class="badge-sale">Save ${tyre.discount}%</div>`;
            } else {
                badges += `<div class="badge-sale">Sale</div>`;
            }
        }
        
        
        const brandName = tyre.brand_name || (tyre.name ? tyre.name.split(' ')[0] : 'BOTO');
        const sizeDisplay = tyre.size || '';
        const priceFormatted = parseFloat(tyre.current_price).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2});
        
        card.innerHTML = `
            ${badges}
            <a href="${tyre.url}" class="tyre-image-link">
                <img src="${tyre.image_url}" alt="${tyre.name}" loading="lazy">
            </a>
            <div class="product-info">
                <h3 class="product-name product-name-tyre">
                    <a href="${tyre.url}">
                        <span class="product-brand">${brandName}</span>
                        <span class="product-size">${sizeDisplay}</span>
                    </a>
                </h3>
                <div class="product-price">${priceFormatted} PKR <span class="price-per">per tyre</span></div>
                <div class="product-actions-row">
                    <a href="${tyre.url}" class="product-details-link">Product Details</a>
                    <button type="button" class="btn-add-to-cart" 
                            data-tyre-id="${tyre.id}"
                            data-product-name="${tyre.name}"
                            data-product-price="${tyre.current_price}"
                            data-selected-quantity="1">
                        <i class="fas fa-shopping-cart"></i> Add to Cart
                    </button>
                </div>
            </div>
        `;
        
        return card;
    }
    
    // Generate star HTML
    function generateStars(rating) {
        let stars = '';
        const fullStars = Math.floor(rating);
        const hasHalfStar = rating % 1 >= 0.5;
        
        for (let i = 0; i < 5; i++) {
            if (i < fullStars) {
                stars += '<i class="fas fa-star"></i>';
            } else if (i === fullStars && hasHalfStar) {
                stars += '<i class="fas fa-star-half-alt"></i>';
            } else {
                stars += '<i class="far fa-star"></i>';
            }
        }
        
        return stars;
    }
    
    // Update URL without reload
    function updateURL(params) {
        const newURL = `${window.location.pathname}?${params}`;
        window.history.pushState({ path: newURL }, '', newURL);
    }
    
    // Update pagination (simplified - full implementation would create pagination controls)
    function updatePagination(data) {
        // This is a simplified version - in a full implementation,
        // you would update the pagination controls here
    }
    
    // Clear all filters function (global for use in template)
    window.clearAllFilters = function() {
        if (filterForm) {
            filterForm.reset();
            if (sortSelect) {
                sortSelect.value = 'best_match';
            }
            // Reset price inputs and slider
            const minPriceInput = document.getElementById('min-price-input');
            const maxPriceInput = document.getElementById('max-price-input');
            const priceRangeSlider = document.getElementById('price-range-slider');
            
            if (minPriceInput && maxPriceInput && priceRangeSlider) {
                minPriceInput.value = '';
                maxPriceInput.value = '';
                priceRangeSlider.value = priceRangeSlider.max;
            }
            // Redirect to base products page
            window.location.href = window.location.pathname;
        }
    };
    
    // Handle browser back/forward buttons
    window.addEventListener('popstate', function(e) {
        window.location.reload();
    });
    
    // Lazy load images
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    if (img.dataset.src) {
                        img.src = img.dataset.src;
                        img.removeAttribute('data-src');
                        observer.unobserve(img);
                    }
                }
            });
        });
        
        const lazyImages = document.querySelectorAll('img[data-src]');
        lazyImages.forEach(img => imageObserver.observe(img));
    }
    
    // Tyre Selection Modal Functionality
    const tyreModal = document.getElementById('tyreSelectionModal');
    const closeModalBtn = document.getElementById('closeModal');
    const addToCartBtn = document.getElementById('addToCartBtn');
    const quantityForm = document.getElementById('tyreQuantityForm');
    
    // Close modal handlers
    if (closeModalBtn) {
        closeModalBtn.addEventListener('click', closeTyreModal);
    }
    
    if (tyreModal) {
        tyreModal.addEventListener('click', function(e) {
            if (e.target === tyreModal || e.target.classList.contains('modal-overlay')) {
                closeTyreModal();
            }
        });
        
        // Close on Escape key
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape' && tyreModal.classList.contains('active')) {
                closeTyreModal();
            }
        });
    }
    
    // Handle form submission
    if (quantityForm) {
        quantityForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const tyreId = document.getElementById('modalTyreId').value;
            const selectedQuantity = quantityForm.querySelector('input[name="quantity"]:checked');
            
            if (selectedQuantity) {
                // Here you would typically add to cart
                // For now, just log or redirect
                console.log('Adding to cart:', {
                    tyreId: tyreId,
                    quantity: selectedQuantity.value
                });
                // You can implement actual cart functionality here
                alert(`Added ${selectedQuantity.value} tyre(s) to cart!`);
                closeTyreModal();
            }
        });
    }
    
    // Handle quantity selection
    const quantityOptions = document.getElementById('quantityOptions');
    if (quantityOptions) {
        quantityOptions.addEventListener('change', function(e) {
            if (e.target.name === 'quantity') {
                if (addToCartBtn) {
                    addToCartBtn.disabled = false;
                }
            }
        });
    }
    
    // Event delegation for quantity selection radio buttons
    document.addEventListener('click', function(e) {
        if (e.target && e.target.type === 'radio' && e.target.name.startsWith('quantity_')) {
            const radio = e.target;
            const tyreId = radio.name.replace('quantity_', '');
            const selectedQuantity = parseInt(radio.value);
            const selectedPrice = parseFloat(radio.getAttribute('data-price'));
            
            // Update visual state - remove selected class from all options in this section
            const section = radio.closest('.quantity-selection-section');
            if (section) {
                section.querySelectorAll('.quantity-option').forEach(option => {
                    option.classList.remove('selected');
                });
                // Add selected class to the parent label
                const parentLabel = radio.closest('.quantity-option');
                if (parentLabel) {
                    parentLabel.classList.add('selected');
                }
            }
            
            // Update the Add to Cart button with selected quantity and price
            const card = radio.closest('.tyre-card');
            if (card) {
                // Add class to keep interactive elements visible
                card.classList.add('has-selection');
                const addToCartBtn = card.querySelector('.btn-add-to-cart');
                if (addToCartBtn) {
                    addToCartBtn.setAttribute('data-selected-quantity', selectedQuantity);
                    addToCartBtn.setAttribute('data-selected-price', selectedPrice);
                }
            }
        }
        
        // Event delegation for .btn-add-to-cart buttons
        if (e.target && (e.target.classList.contains('btn-add-to-cart') || e.target.closest('.btn-add-to-cart'))) {
            e.preventDefault();
            const btn = e.target.classList.contains('btn-add-to-cart') ? e.target : e.target.closest('.btn-add-to-cart');
            const tyreId = btn.getAttribute('data-tyre-id');
            const productName = btn.getAttribute('data-product-name');
            
            // Get selected quantity and price, or use defaults
            const selectedQuantity = parseInt(btn.getAttribute('data-selected-quantity')) || 1;
            
            if (tyreId) {
                addToCart(tyreId, selectedQuantity, false, btn, productName);
            }
        }
    });
    
    // Function to initialize quantity prices (can be called after dynamic card addition)
    function initializeQuantityPrices() {
        document.querySelectorAll('.quantity-selection-section').forEach(section => {
            const tyreId = section.getAttribute('data-tyre-id');
            const basePrice = parseFloat(section.getAttribute('data-base-price')) || 0;
            
            if (!tyreId || !basePrice) return;
            
            // Fetch custom quantity prices from backend
            fetch(`/products/tyre-bulk-pricing/${tyreId}/`)
                .then(response => response.json())
                .then(data => {
                    const quantityPrices = data.quantity_prices || {};
                    const basePriceFromAPI = parseFloat(data.base_price) || basePrice;
                    
                    // Populate prices for each quantity option (1-5)
                    section.querySelectorAll('.quantity-option').forEach(option => {
                        const radio = option.querySelector('input[type="radio"]');
                        const quantity = parseInt(radio.value);
                        
                        // Get price from API if available, otherwise calculate: base price × quantity
                        let totalPrice;
                        if (quantityPrices[quantity.toString()]) {
                            totalPrice = parseFloat(quantityPrices[quantity.toString()]);
                        } else {
                            totalPrice = basePriceFromAPI * quantity;
                        }
                        
                        // For 5+, if custom price exists, it's per tyre, so multiply by 5 for display
                        if (quantity === 5 && quantityPrices['5']) {
                            totalPrice = parseFloat(quantityPrices['5']);
                        }
                        
                        // Calculate price per tyre for cart
                        const pricePerTyre = totalPrice / quantity;
                        
                        // Set data-price attribute (store price per tyre for cart)
                        radio.setAttribute('data-price', pricePerTyre);
                        
                        // Update displayed price
                        const priceSpan = option.querySelector('.price-value');
                        if (priceSpan) {
                            priceSpan.textContent = parseFloat(totalPrice).toLocaleString('en-US', {maximumFractionDigits: 0});
                        }
                    });
                    
                    // Initialize selected option (only if user has selected one)
                    const checkedRadio = section.querySelector('input[type="radio"]:checked');
                    if (checkedRadio) {
                        const selectedQuantity = parseInt(checkedRadio.value);
                        const selectedPrice = parseFloat(checkedRadio.getAttribute('data-price'));
                        
                        // Add selected class to the checked option
                        const parentLabel = checkedRadio.closest('.quantity-option');
                        if (parentLabel) {
                            parentLabel.classList.add('selected');
                        }
                        
                        const card = section.closest('.tyre-card');
                        if (card) {
                            // Add class to keep interactive elements visible
                            card.classList.add('has-selection');
                            const addToCartBtn = card.querySelector('.btn-add-to-cart');
                            if (addToCartBtn) {
                                addToCartBtn.setAttribute('data-selected-quantity', selectedQuantity);
                                addToCartBtn.setAttribute('data-selected-price', selectedPrice);
                            }
                        }
                    } else {
                        // Ensure no selection class is present if no option is checked
                        const card = section.closest('.tyre-card');
                        if (card) {
                            card.classList.remove('has-selection');
                        }
                    }
                })
                .catch(error => {
                    console.warn('Could not fetch quantity prices for tyre', tyreId, error);
                    // Fallback: use base price × quantity
                    section.querySelectorAll('.quantity-option').forEach(option => {
                        const radio = option.querySelector('input[type="radio"]');
                        const quantity = parseInt(radio.value);
                        const totalPrice = basePrice * quantity;
                        const pricePerTyre = basePrice;
                        
                        radio.setAttribute('data-price', pricePerTyre);
                        const priceSpan = option.querySelector('.price-value');
                        if (priceSpan) {
                            priceSpan.textContent = parseFloat(totalPrice).toLocaleString('en-US', {maximumFractionDigits: 0});
                        }
                    });
                });
        });
    }
    
});

// Global function to open tyre modal
function openTyreModal(tyreId, brandName, tyreName, size, imageUrl, basePrice, productUrl) {
    const modal = document.getElementById('tyreSelectionModal');
    const modalImage = document.getElementById('modalProductImage');
    const modalName = document.getElementById('modalProductName');
    const modalSize = document.getElementById('modalProductSize');
    const modalTyreId = document.getElementById('modalTyreId');
    const modalProductDetails = document.getElementById('modalProductDetails');
    const quantityOptions = document.getElementById('quantityOptions');
    const addToCartBtn = document.getElementById('addToCartBtn');
    
    if (!modal) return;
    
    // Set basic product info
    if (modalImage) modalImage.src = imageUrl;
    if (modalImage) modalImage.alt = tyreName;
    if (modalName) modalName.textContent = tyreName;
    if (modalSize) modalSize.textContent = size;
    if (modalTyreId) modalTyreId.value = tyreId;
    if (modalProductDetails) modalProductDetails.href = productUrl;
    
    // Fetch custom quantity prices from backend
    fetch(`/products/tyre-bulk-pricing/${tyreId}/`)
        .then(response => response.json())
        .then(data => {
            const quantityPrices = data.quantity_prices || {};
            const basePriceFromAPI = parseFloat(data.base_price) || parseFloat(basePrice);
            
            if (quantityOptions) {
                quantityOptions.innerHTML = '';
                
                // Create quantity options (1, 2, 3, 4, 5+)
                const quantities = [1, 2, 3, 4, 5];
                quantities.forEach(qty => {
                    // Get price from API if available, otherwise calculate: base price × quantity
                    let totalPrice;
                    if (quantityPrices[qty.toString()]) {
                        totalPrice = parseFloat(quantityPrices[qty.toString()]);
                    } else {
                        totalPrice = basePriceFromAPI * qty;
                    }
                    
                    const pricePerTyre = totalPrice / qty;
                    const tierLabel = qty === 5 ? '*' : '';
                    
                    const label = document.createElement('label');
                    label.className = 'quantity-option-label';
                    
                    const input = document.createElement('input');
                    input.type = 'radio';
                    input.name = 'quantity';
                    input.value = qty;
                    input.className = 'quantity-option-input';
                    input.setAttribute('data-price', pricePerTyre);
                    
                    const display = document.createElement('div');
                    display.className = 'quantity-option-display';
                    
                    const content = document.createElement('div');
                    content.className = 'quantity-option-content';
                    
                    const radio = document.createElement('span');
                    radio.className = 'quantity-option-radio';
                    
                    const text = document.createElement('span');
                    text.className = 'quantity-option-text';
                    text.textContent = qty === 5 ? '5+ Tyres' : `${qty} ${qty === 1 ? 'Tyre' : 'Tyres'}`;
                    
                    const price = document.createElement('span');
                    price.className = 'quantity-option-price';
                    price.innerHTML = `<span>${totalPrice.toLocaleString('en-US', {maximumFractionDigits: 0})} PKR</span>${tierLabel}`;
                    
                    content.appendChild(radio);
                    content.appendChild(text);
                    display.appendChild(content);
                    display.appendChild(price);
                    
                    label.appendChild(input);
                    label.appendChild(display);
                    quantityOptions.appendChild(label);
                });
                
                // Enable add to cart button if quantity is selected
                if (addToCartBtn) {
                    addToCartBtn.disabled = false;
                }
            }
        })
        .catch(error => {
            console.error('Error fetching quantity prices:', error);
            // Fallback: use base price × quantity
            if (quantityOptions) {
                quantityOptions.innerHTML = '';
                const quantities = [1, 2, 3, 4, 5];
                quantities.forEach(qty => {
                    const totalPrice = parseFloat(basePrice) * qty;
                    const pricePerTyre = parseFloat(basePrice);
                    const tierLabel = qty === 5 ? '*' : '';
                    
                    const label = document.createElement('label');
                    label.className = 'quantity-option-label';
                    
                    const input = document.createElement('input');
                    input.type = 'radio';
                    input.name = 'quantity';
                    input.value = qty;
                    input.className = 'quantity-option-input';
                    input.setAttribute('data-price', pricePerTyre);
                    
                    const display = document.createElement('div');
                    display.className = 'quantity-option-display';
                    
                    const content = document.createElement('div');
                    content.className = 'quantity-option-content';
                    
                    const radio = document.createElement('span');
                    radio.className = 'quantity-option-radio';
                    
                    const text = document.createElement('span');
                    text.className = 'quantity-option-text';
                    text.textContent = qty === 5 ? '5+ Tyres' : `${qty} ${qty === 1 ? 'Tyre' : 'Tyres'}`;
                    
                    const price = document.createElement('span');
                    price.className = 'quantity-option-price';
                    price.innerHTML = `<span>${totalPrice.toLocaleString('en-US', {maximumFractionDigits: 0})} PKR</span>${tierLabel}`;
                    
                    content.appendChild(radio);
                    content.appendChild(text);
                    display.appendChild(content);
                    display.appendChild(price);
                    
                    label.appendChild(input);
                    label.appendChild(display);
                    quantityOptions.appendChild(label);
                });
                
                if (addToCartBtn) {
                    addToCartBtn.disabled = false;
                }
            }
        });
    
    // Show modal
    modal.classList.add('active');
    document.body.style.overflow = 'hidden';
}

// Global function to close tyre modal
function closeTyreModal() {
    const modal = document.getElementById('tyreSelectionModal');
    if (modal) {
        modal.classList.remove('active');
        document.body.style.overflow = '';
    }
}

// Add to Cart function
function addToCart(tyreId, quantity, includeFitting, button, productName) {
    // Allow both anonymous and authenticated users to add to cart
    // Anonymous users' cart will be stored in session, authenticated users in database
    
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
                button.innerHTML = originalHTML;
                button.disabled = false;
            }
        });
    }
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
