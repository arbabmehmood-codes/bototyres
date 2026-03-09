document.addEventListener('DOMContentLoaded', function() {
    const cartIcon = document.getElementById('cartIcon');
    const cartSidebar = document.getElementById('cartSidebar');
    const cartOverlay = document.getElementById('cartOverlay');
    const cartCloseBtn = document.getElementById('cartCloseBtn');
    const body = document.body;

    // Open cart sidebar
    if (cartIcon && cartSidebar) {
        cartIcon.addEventListener('click', function(e) {
            e.preventDefault();
            openCartSidebar();
        });
    }

    // Close cart sidebar
    if (cartCloseBtn) {
        cartCloseBtn.addEventListener('click', function() {
            closeCartSidebar();
        });
    }

    if (cartOverlay) {
        cartOverlay.addEventListener('click', function() {
            closeCartSidebar();
        });
    }

    // Close on Escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && cartSidebar && cartSidebar.classList.contains('active')) {
            closeCartSidebar();
        }
    });

    function openCartSidebar() {
        if (cartSidebar) {
            // Show overlay first
            if (cartOverlay) {
                cartOverlay.classList.add('active');
            }
            // Then show sidebar
            cartSidebar.classList.add('active');
            body.style.overflow = 'hidden';
            // Initialize events for existing content first
            initializeCartSidebarEvents();
            // Then reload cart content to get latest items (but don't block UI)
            setTimeout(() => {
                reloadCartContent();
            }, 100);
        }
    }
    
    function reloadCartContent() {
        const cartSidebarBody = document.getElementById('cartSidebarBody');
        if (cartSidebarBody) {
            // Remove loaded flag to force reload
            cartSidebarBody.dataset.loaded = 'false';
            loadCartContent();
        }
    }

    function closeCartSidebar() {
        if (cartSidebar) {
            // Hide sidebar first
            cartSidebar.classList.remove('active');
            // Then hide overlay
            if (cartOverlay) {
                cartOverlay.classList.remove('active');
            }
            body.style.overflow = '';
        }
    }

    function loadCartContent() {
        // Always fetch fresh cart content
        const cartSidebarBody = document.getElementById('cartSidebarBody');
        if (cartSidebarBody) {
            // Store original content as fallback
            const originalContent = cartSidebarBody.innerHTML;
            
            // Show loading state
            cartSidebarBody.innerHTML = '<div style="text-align: center; padding: 2rem;"><i class="fas fa-spinner fa-spin" style="font-size: 2rem; color: #FFA500;"></i><p>Loading cart...</p></div>';
            
            fetch('/cart/sidebar/', {
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                },
            })
                .then(response => {
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    return response.json();
                })
                .then(data => {
                    if (data.html) {
                        cartSidebarBody.innerHTML = data.html;
                    } else {
                        throw new Error('No HTML content in response');
                    }
                    
                    cartSidebarBody.dataset.loaded = 'true';
                    // Re-initialize event listeners for new content
                    initializeCartSidebarEvents();
                })
                .catch(error => {
                    console.error('Error loading cart content:', error);
                    // Restore original content on error
                    cartSidebarBody.innerHTML = originalContent || '<div style="text-align: center; padding: 2rem;"><p>Error loading cart. Please try again.</p></div>';
                    // Re-initialize events with original content
                    initializeCartSidebarEvents();
                });
        }
    }

    function initializeCartSidebarEvents() {
        // Remove old event listeners by cloning elements (prevents duplicate listeners)
        const cartSidebarBody = document.getElementById('cartSidebarBody');
        
        // Quantity controls
        const qtyButtons = cartSidebarBody.querySelectorAll('.sidebar-qty-btn');
        qtyButtons.forEach(btn => {
            // Remove existing listeners by cloning
            const newBtn = btn.cloneNode(true);
            btn.parentNode.replaceChild(newBtn, btn);
            
            newBtn.addEventListener('click', function(e) {
                e.stopPropagation();
                const itemId = this.dataset.itemId;
                const qtyValue = this.closest('.sidebar-quantity').querySelector('.sidebar-qty-value');
                let quantity = parseInt(qtyValue.textContent) || 1;
                
                if (this.classList.contains('plus')) {
                    quantity += 1;
                } else if (this.classList.contains('minus')) {
                    quantity = Math.max(1, quantity - 1);
                }
                
                updateSidebarItemQuantity(itemId, quantity);
            });
        });

        // Remove item
        const removeButtons = cartSidebarBody.querySelectorAll('.sidebar-remove-item');
        removeButtons.forEach(btn => {
            // Remove existing listeners by cloning
            const newBtn = btn.cloneNode(true);
            btn.parentNode.replaceChild(newBtn, btn);
            
            newBtn.addEventListener('click', function(e) {
                e.stopPropagation();
                const itemId = this.dataset.itemId;
                if (confirm('Remove this item from cart?')) {
                    removeSidebarItem(itemId);
                }
            });
        });
    }

    function updateSidebarItemQuantity(itemId, quantity) {
        const formData = new FormData();
        formData.append('quantity', quantity);
        formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
        
        fetch(`/cart/update/${itemId}/`, {
            method: 'POST',
            body: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
            },
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Update quantity display
                const qtyValue = document.querySelector(`.cart-sidebar-item[data-item-id="${itemId}"] .sidebar-qty-value`);
                if (qtyValue) {
                    qtyValue.textContent = quantity;
                }
                
                // Update item price
                const priceElement = document.querySelector(`.cart-sidebar-item[data-item-id="${itemId}"] .sidebar-item-price`);
                if (priceElement) {
                    priceElement.textContent = `${parseFloat(data.item_total_with_fitting).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2})} PKR`;
                }
                
                // Update summary
                updateSidebarSummary(data);
                
                // Update cart count
                updateCartCount(data.cart_count);
                
                // Reload cart content if cart is empty or if update was successful
                if (data.cart_count === 0) {
                    setTimeout(() => {
                        reloadCartContent();
                    }, 300);
                } else {
                    // Update the summary even if cart is not empty
                    updateSidebarSummary(data);
                }
            }
        })
        .catch(error => {
            console.error('Error updating item:', error);
        });
    }

    function removeSidebarItem(itemId) {
        const formData = new FormData();
        formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
        
        fetch(`/cart/remove/${itemId}/`, {
            method: 'POST',
            body: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
            },
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Remove item from DOM
                const itemElement = document.querySelector(`.cart-sidebar-item[data-item-id="${itemId}"]`);
                if (itemElement) {
                    itemElement.remove();
                }
                
                // Update summary
                updateSidebarSummary(data);
                
                // Update cart count
                updateCartCount(data.cart_count);
                
                // Reload cart content if cart is empty
                if (data.cart_count === 0) {
                    setTimeout(() => {
                        reloadCartContent();
                    }, 300);
                } else {
                    // Update the summary
                    updateSidebarSummary(data);
                }
            }
        })
        .catch(error => {
            console.error('Error removing item:', error);
        });
    }

    function updateSidebarSummary(data) {
        const cartSidebarBody = document.getElementById('cartSidebarBody');
        if (!cartSidebarBody) return;
        
        const subtotalElement = cartSidebarBody.querySelector('.sidebar-summary .summary-row:not(.total) span:last-child');
        if (subtotalElement && data.total_price) {
            subtotalElement.textContent = `${parseFloat(data.total_price).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2})} PKR`;
        }
        
        const totalElement = cartSidebarBody.querySelector('.sidebar-summary .summary-row.total span:last-child');
        if (totalElement && data.total_price_with_fitting) {
            totalElement.textContent = `${parseFloat(data.total_price_with_fitting).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2})} PKR`;
        }
    }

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
    
    // Expose openCartSidebar globally so it can be called from other scripts
    window.openCartSidebar = openCartSidebar;
    window.reloadCartContent = reloadCartContent;
});

