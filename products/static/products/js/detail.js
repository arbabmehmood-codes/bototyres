// Product Detail Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Image thumbnail switching
    const thumbnails = document.querySelectorAll('.thumbnail');
    const mainImage = document.getElementById('mainProductImage');
    
    if (thumbnails && mainImage) {
        thumbnails.forEach(thumbnail => {
            thumbnail.addEventListener('click', function() {
                const imageUrl = this.dataset.image;
                if (imageUrl) {
                    mainImage.src = imageUrl;
                    
                    // Update active state
                    thumbnails.forEach(t => t.classList.remove('active'));
                    this.classList.add('active');
                }
            });
        });
    }
    
    // Tab switching
    const tabButtons = document.querySelectorAll('.tab-button');
    const tabContents = document.querySelectorAll('.tab-content');
    
    if (tabButtons && tabContents) {
        tabButtons.forEach(button => {
            button.addEventListener('click', function() {
                const tabName = this.dataset.tab;
                
                // Remove active class from all buttons and contents
                tabButtons.forEach(btn => btn.classList.remove('active'));
                tabContents.forEach(content => content.classList.remove('active'));
                
                // Add active class to clicked button and corresponding content
                this.classList.add('active');
                document.getElementById(`tab-${tabName}`).classList.add('active');
            });
        });
    }
    
    // Inner locations for each zone
    const zoneInnerLocations = {
        'dha_cantonment': [
            'DHA Phase 1',
            'DHA Phase 2',
            'DHA Phase 3',
            'DHA Phase 4',
            'DHA Phase 5',
            'DHA Phase 6',
            'DHA Phase 7',
            'DHA Phase 8',
            'DHA Phase 9',
            'DHA Phase 10',
            'DHA Phase 11',
            'DHA Phase 12',
            'DHA Phase 13',
            'Cantt',
            'Askari 5',
            'Askari 10',
            'Askari 11',
            'Sarfaraz Rafiqui Road',
            'Fortress Stadium',
            'Cavalry Ground',
            'Other'
        ],
        'gulberg': [
            'Gulberg I',
            'Gulberg II',
            'Gulberg III',
            'Gulberg IV',
            'Gulberg V',
            'MM Alam Road',
            'Liberty Market',
            'Main Boulevard',
            'Other'
        ],
        'johar_town': [
            'Johar Town Phase 1',
            'Johar Town Phase 2',
            'Shaukat Khanum Area',
            'Expo Centre',
            'Doctors Hospital Area',
            'Other'
        ],
        'faisal_model_town': [
            'Model Town A Block',
            'Model Town B Block',
            'Model Town C Block',
            'Model Town D Block',
            'Model Town E Block',
            'Model Town F Block',
            'Faisal Town',
            'Garden Town',
            'Township',
            'Other'
        ],
        'bahria_canal': [
            'Bahria Town',
            'Canal View',
            'Canal Gardens',
            'NFC Phase 1',
            'NFC Phase 2',
            'Other'
        ],
        'wapda_valencia': [
            'Wapda Town',
            'Valencia',
            'PCSIR Phase 1',
            'PCSIR Phase 2',
            'PIA Road',
            'Other'
        ],
        'raiwind': [
            'Lake City',
            'Bahria Orchard',
            'Khayaban-e-Amin',
            'Adda Plot',
            'Other'
        ],
        'old_city': [
            'Anarkali',
            'Mozang',
            'Delhi Gate',
            'Bhati Gate',
            'Data Darbar',
            'Lakshmi Chowk',
            'Other'
        ],
        'allama_iqbal': [
            'Allama Iqbal Town',
            'Sabzazar',
            'Samanabad',
            'Wahdat Road',
            'Other'
        ],
        'cantt_airport': [
            'Lahore Airport (Allama Iqbal International)',
            'Cantt',
            'Barki Road',
            'Ring Road Surroundings',
            'Other'
        ],
        'shahdara': [
            'Shahdara',
            'Ravi Road',
            'Badami Bagh',
            'Singhpura',
            'Other'
        ],
        'ferozepur': [
            'Ichhra',
            'Model Town Link Road',
            'Chungi Amar Sidhu',
            'Kahna',
            'Other'
        ],
        'other': [
            'Other'
        ]
    };
    
    // Fitting option change
    const fittingOptions = document.querySelectorAll('input[name="fitting_option"]');
    const garageSelector = document.getElementById('garageSelector');
    const zoneSelect = document.getElementById('fitting_zone');
    const innerLocationContainer = document.getElementById('innerLocationContainer');
    const innerLocationSelect = document.getElementById('inner_location');
    
    if (fittingOptions && garageSelector) {
        fittingOptions.forEach(option => {
            option.addEventListener('change', function() {
                if (this.value === 'fitted') {
                    garageSelector.style.display = 'block';
                } else {
                    garageSelector.style.display = 'none';
                    if (zoneSelect) zoneSelect.value = '';
                    if (innerLocationContainer) innerLocationContainer.style.display = 'none';
                    if (innerLocationSelect) innerLocationSelect.innerHTML = '<option value="">Choose a location...</option>';
                    const otherContainer = document.getElementById('otherLocationContainer');
                    const otherInput = document.getElementById('fitting_location_other');
                    if (otherContainer) otherContainer.style.display = 'none';
                    if (otherInput) otherInput.value = '';
                }
            });
        });
    }
    
    // Zone selection change - populate inner locations or show "Other" text input
    const otherLocationContainer = document.getElementById('otherLocationContainer');
    const fittingLocationOtherInput = document.getElementById('fitting_location_other');
    
    if (zoneSelect && innerLocationContainer && innerLocationSelect) {
        zoneSelect.addEventListener('change', function() {
            const selectedOption = this.options[this.selectedIndex];
            const zoneSlug = selectedOption ? selectedOption.getAttribute('data-slug') : null;
            const selectedZoneId = this.value;
            
            // Hide both by default
            if (innerLocationContainer) innerLocationContainer.style.display = 'none';
            if (otherLocationContainer) otherLocationContainer.style.display = 'none';
            if (innerLocationSelect) innerLocationSelect.innerHTML = '<option value="">Choose a location...</option>';
            if (fittingLocationOtherInput) fittingLocationOtherInput.value = '';
            
            if (selectedZoneId && zoneSlug) {
                if (zoneSlug === 'other') {
                    // Show text input for custom location
                    if (otherLocationContainer) otherLocationContainer.style.display = 'block';
                    if (innerLocationSelect) innerLocationSelect.removeAttribute('required');
                } else if (zoneInnerLocations[zoneSlug]) {
                    // Populate inner locations for this zone
                    zoneInnerLocations[zoneSlug].forEach(location => {
                        const option = document.createElement('option');
                        option.value = location.toLowerCase().replace(/\s+/g, '_');
                        option.textContent = location;
                        innerLocationSelect.appendChild(option);
                    });
                    innerLocationContainer.style.display = 'block';
                    innerLocationSelect.setAttribute('required', 'required');
                }
            }
        });
    }
    
    // Add to cart functionality
    const addToCartBtn = document.getElementById('addToCart');
    if (addToCartBtn) {
        addToCartBtn.addEventListener('click', function() {
            // Allow both anonymous and authenticated users to add to cart
            // Anonymous users' cart will be stored in session, authenticated users in database
            
            const fittingOption = document.querySelector('input[name="fitting_option"]:checked').value;
            const zoneSelectEl = document.getElementById('fitting_zone');
            const zoneId = zoneSelectEl ? zoneSelectEl.value : null;
            const zoneSlug = zoneSelectEl && zoneSelectEl.selectedIndex >= 0 ? zoneSelectEl.options[zoneSelectEl.selectedIndex].getAttribute('data-slug') : null;
            const innerLocationId = document.getElementById('inner_location') ? document.getElementById('inner_location').value : null;
            const fittingLocationOther = document.getElementById('fitting_location_other') ? document.getElementById('fitting_location_other').value.trim() : '';
            
            // Validate zone and location selection for fitted option
            if (fittingOption === 'fitted') {
                if (!zoneId) {
                    alert('Please select a service zone for onsite fitting.');
                    return;
                }
                if (zoneSlug === 'other') {
                    if (!fittingLocationOther) {
                        alert('Please enter your location for onsite fitting.');
                        return;
                    }
                } else if (!innerLocationId) {
                    alert('Please select a location within the service zone.');
                    return;
                }
            }
            
            // Get tyre ID from button data attribute or product info
            let actualTyreId = addToCartBtn.getAttribute('data-tyre-id');
            
            if (!actualTyreId) {
                // Try to get from the product info section
                const productInfo = document.querySelector('.product-info');
                if (productInfo) {
                    actualTyreId = productInfo.getAttribute('data-tyre-id');
                }
            }
            
            if (!actualTyreId) {
                console.error('Could not determine tyre ID');
                alert('Error: Could not determine product ID. Please refresh the page and try again.');
                return;
            }
            
            actualTyreId = parseInt(actualTyreId);
            
            const includeFitting = fittingOption === 'fitted';
            const quantity = 1; // Default to 1, can be made configurable
            
            // Disable button during request
            const originalHTML = addToCartBtn.innerHTML;
            addToCartBtn.disabled = true;
            addToCartBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Adding...';
            
            const formData = new FormData();
            formData.append('quantity', quantity);
            formData.append('include_fitting', includeFitting ? 'true' : 'false');
            if (includeFitting && zoneId) {
                formData.append('fitting_zone_id', zoneId);
                if (zoneSlug === 'other' && fittingLocationOther) {
                    formData.append('fitting_location_other', fittingLocationOther);
                }
            }
            formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
            
            fetch(`/cart/add/${actualTyreId}/`, {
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
                    addToCartBtn.innerHTML = '<i class="fas fa-check"></i> Added!';
                    addToCartBtn.style.background = 'linear-gradient(135deg, #28a745 0%, #1e7e34 100%)';
                    
                    // Update cart count in header
                    updateCartCount(data.cart_count);
                    
                    // Open cart sidebar automatically
                    if (typeof window.openCartSidebar === 'function') {
                        window.openCartSidebar();
                    }
                    
                    setTimeout(() => {
                        addToCartBtn.innerHTML = originalHTML;
                        addToCartBtn.style.background = '';
                        addToCartBtn.disabled = false;
                    }, 2000);
                } else {
                    alert(data.message || 'Error adding item to cart');
                    addToCartBtn.innerHTML = originalHTML;
                    addToCartBtn.disabled = false;
                }
            })
            .catch(error => {
                console.error('Error adding to cart:', error);
                alert('Error adding item to cart. Please try again.');
                addToCartBtn.innerHTML = originalHTML;
                addToCartBtn.disabled = false;
            });
        });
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
    
    // Wishlist functionality (placeholder)
    const wishlistBtn = document.querySelector('.btn-wishlist');
    if (wishlistBtn) {
        wishlistBtn.addEventListener('click', function() {
            const icon = this.querySelector('i');
            if (icon.classList.contains('far')) {
                icon.classList.remove('far');
                icon.classList.add('fas');
                this.style.borderColor = '#FFA500';
                this.style.color = '#FFA500';
            } else {
                icon.classList.remove('fas');
                icon.classList.add('far');
                this.style.borderColor = '#dee2e6';
                this.style.color = '#666';
            }
            
            // In a real implementation, this would send an AJAX request
        });
    }
});
