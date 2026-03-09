document.addEventListener('DOMContentLoaded', function() {
    const cartContainer = document.querySelector('.cart-container');
    const isSessionCart = cartContainer ? cartContainer.dataset.isSessionCart === 'true' : false;
    
    // Update quantity
    const qtyInputs = document.querySelectorAll('.qty-input');
    const qtyButtons = document.querySelectorAll('.qty-btn');
    
    qtyInputs.forEach(input => {
        input.addEventListener('change', function() {
            const itemId = this.dataset.itemId;
            const itemKey = this.dataset.itemKey;
            const quantity = parseInt(this.value) || 1;
            updateCartItem(itemId, itemKey, quantity, isSessionCart);
        });
    });
    
    qtyButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const itemId = this.dataset.itemId;
            const itemKey = this.dataset.itemKey;
            const input = document.querySelector(`.qty-input[data-item-id="${itemId}"], .qty-input[data-item-key="${itemKey}"]`);
            let quantity = parseInt(input.value) || 1;
            
            if (this.classList.contains('plus')) {
                quantity += 1;
            } else if (this.classList.contains('minus')) {
                quantity = Math.max(1, quantity - 1);
            }
            
            input.value = quantity;
            updateCartItem(itemId, itemKey, quantity, isSessionCart);
        });
    });
    
    // Remove item
    const removeButtons = document.querySelectorAll('.remove-item, .sidebar-remove-item');
    removeButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const itemId = this.dataset.itemId;
            const itemKey = this.dataset.itemKey;
            if (confirm('Are you sure you want to remove this item from your cart?')) {
                removeCartItem(itemId, itemKey, isSessionCart);
            }
        });
    });
    
    // Toggle fitting
    const fittingCheckboxes = document.querySelectorAll('.fitting-checkbox input[type="checkbox"]');
    fittingCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            const itemId = this.dataset.itemId;
            const itemKey = this.dataset.itemKey;
            toggleFitting(itemId, itemKey, isSessionCart);
        });
    });
    
    // Checkout button
    const checkoutButtons = document.querySelectorAll('.checkout-btn, .sidebar-checkout-btn');
    checkoutButtons.forEach(btn => {
        if (btn.tagName === 'BUTTON') {
            btn.addEventListener('click', function() {
                if (!btn.classList.contains('sidebar-checkout-btn')) {
                    window.location.href = btn.getAttribute('href') || '/cart/checkout/';
                }
            });
        }
    });
});

function updateCartItem(itemId, itemKey, quantity, isSessionCart) {
    const formData = new FormData();
    formData.append('quantity', quantity);
    formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
    
    let url;
    if (isSessionCart && itemKey) {
        url = `/cart/update-session/${itemKey}/`;
    } else if (itemId) {
        url = `/cart/update/${itemId}/`;
    } else {
        console.error('No item ID or key provided');
        return;
    }
    
    fetch(url, {
        method: 'POST',
        body: formData,
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
        },
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update item total
            const selector = isSessionCart && itemKey 
                ? `.cart-item[data-item-key="${itemKey}"], .cart-sidebar-item[data-item-key="${itemKey}"]`
                : `.cart-item[data-item-id="${itemId}"], .cart-sidebar-item[data-item-id="${itemId}"]`;
            const itemElement = document.querySelector(selector);
            const totalPriceElement = itemElement ? itemElement.querySelector('.item-total-price, .sidebar-item-price') : null;
            if (totalPriceElement) {
                totalPriceElement.textContent = formatPkr(data.item_total_with_fitting);
            }
            
            // Update quantity display in sidebar
            if (itemElement) {
                const qtyValue = itemElement.querySelector('.sidebar-qty-value');
                if (qtyValue) {
                    qtyValue.textContent = quantity;
                }
            }
            
            // Update cart summary
            updateCartSummary(data);
            
            // Update cart count in header if exists
            updateCartCount(data.cart_count);
        }
    })
    .catch(error => {
        console.error('Error updating cart item:', error);
        alert('Error updating cart item. Please try again.');
    });
}

function removeCartItem(itemId, itemKey, isSessionCart) {
    const formData = new FormData();
    formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
    
    let url;
    if (isSessionCart && itemKey) {
        url = `/cart/remove-session/${itemKey}/`;
    } else if (itemId) {
        url = `/cart/remove/${itemId}/`;
    } else {
        console.error('No item ID or key provided');
        return;
    }
    
    fetch(url, {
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
            const selector = isSessionCart && itemKey 
                ? `.cart-item[data-item-key="${itemKey}"], .cart-sidebar-item[data-item-key="${itemKey}"]`
                : `.cart-item[data-item-id="${itemId}"], .cart-sidebar-item[data-item-id="${itemId}"]`;
            const itemElement = document.querySelector(selector);
            if (itemElement) {
                itemElement.remove();
            }
            
            // Update cart summary
            updateCartSummary(data);
            
            // Update cart count in header
            updateCartCount(data.cart_count);
            
            // Check if cart is empty
            const cartItems = document.querySelectorAll('.cart-item, .cart-sidebar-item');
            if (cartItems.length === 0) {
                location.reload(); // Reload to show empty cart message
            }
        }
    })
    .catch(error => {
        console.error('Error removing cart item:', error);
        alert('Error removing cart item. Please try again.');
    });
}

function toggleFitting(itemId, itemKey, isSessionCart) {
    const formData = new FormData();
    formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
    
    let url;
    if (isSessionCart && itemKey) {
        url = `/cart/toggle-fitting-session/${itemKey}/`;
    } else if (itemId) {
        url = `/cart/toggle-fitting/${itemId}/`;
    } else {
        console.error('No item ID or key provided');
        return;
    }
    
    fetch(url, {
        method: 'POST',
        body: formData,
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
        },
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update item total
            const selector = isSessionCart && itemKey 
                ? `.cart-item[data-item-key="${itemKey}"], .cart-sidebar-item[data-item-key="${itemKey}"]`
                : `.cart-item[data-item-id="${itemId}"], .cart-sidebar-item[data-item-id="${itemId}"]`;
            const itemElement = document.querySelector(selector);
            const totalPriceElement = itemElement ? itemElement.querySelector('.item-total-price, .sidebar-item-price') : null;
            if (totalPriceElement) {
                totalPriceElement.textContent = formatPkr(data.item_total_with_fitting);
            }
            
            // Update checkbox state
            const checkbox = itemElement ? itemElement.querySelector('.fitting-checkbox input[type="checkbox"]') : null;
            if (checkbox) {
                checkbox.checked = data.include_fitting;
            }
            
            // Update fitting badge
            const fittingBadge = itemElement ? itemElement.querySelector('.fitting-badge') : null;
            if (data.include_fitting) {
                if (!fittingBadge && itemElement) {
                    const details = itemElement.querySelector('.sidebar-item-details');
                    if (details) {
                        const badge = document.createElement('span');
                        badge.className = 'fitting-badge';
                        badge.textContent = 'With Fitting';
                        details.appendChild(badge);
                    }
                }
            } else if (fittingBadge) {
                fittingBadge.remove();
            }
            
            // Update cart summary
            updateCartSummary(data);
        }
    })
    .catch(error => {
        console.error('Error toggling fitting:', error);
        alert('Error updating fitting option. Please try again.');
    });
}

function formatPkr(value) {
    return parseFloat(value).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' PKR';
}

function updateCartSummary(data) {
    // Update subtotal
    const subtotalElement = document.getElementById('subtotal');
    if (subtotalElement && data.total_price) {
        subtotalElement.textContent = formatPkr(data.total_price);
    }
    
    // Update grand total
    const grandTotalElement = document.getElementById('grand-total');
    if (grandTotalElement && data.total_price_with_fitting) {
        grandTotalElement.textContent = formatPkr(data.total_price_with_fitting);
    }
    
    // Update fitting total
    const fittingTotalElement = document.getElementById('fitting-total');
    if (fittingTotalElement && data.total_price && data.total_price_with_fitting) {
        const fittingTotal = parseFloat(data.total_price_with_fitting) - parseFloat(data.total_price);
        fittingTotalElement.textContent = formatPkr(fittingTotal);
    }
}

function updateCartCount(count) {
    // Update cart count in header if cart icon exists
    const cartCountBadge = document.querySelector('.cart-icon .cart-count');
    if (cartCountBadge) {
        cartCountBadge.textContent = count;
        if (count > 0) {
            cartCountBadge.style.display = 'block';
        } else {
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
