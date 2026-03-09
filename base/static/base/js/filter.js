// Tyre Filter Implementation
document.addEventListener('DOMContentLoaded', function() {
    const findTyresBtn = document.getElementById('findTyresBtn');
    const loadingSpinner = document.getElementById('loadingSpinner');
    const filterForm = document.getElementById('tyreFilterForm');
    const widthSelect = document.getElementById('width');
    const profileSelect = document.getElementById('profile');
    const rimSelect = document.getElementById('rim');

    if (!filterForm || !findTyresBtn || !loadingSpinner) {
        return; // Exit if elements don't exist
    }

    // Function to redirect to products page with filters
    function redirectToProducts() {
        // Get form values
        const width = widthSelect ? widthSelect.value : '';
        const profile = profileSelect ? profileSelect.value : '';
        const rim = rimSelect ? rimSelect.value : '';
        
        // Check if at least one filter is selected
        if (!width && !profile && !rim) {
            return; // Don't redirect if no filters selected
        }

        // Show loading spinner, hide button
        if (findTyresBtn) findTyresBtn.style.display = 'none';
        if (loadingSpinner) loadingSpinner.classList.add('active');

        // Build query parameters - only include selected values
        const params = new URLSearchParams();
        if (width) {
            params.append('width', width);
        }
        if (profile) {
            params.append('aspect_ratio', profile);
        }
        if (rim) {
            params.append('rim_diameter', rim);
        }

        // Redirect to products page with query parameters
        const productsUrl = filterForm.action + (params.toString() ? '?' + params.toString() : '');
        window.location.href = productsUrl;
    }

    // Auto-submit when any filter changes (if at least one is selected)
    if (widthSelect) {
        widthSelect.addEventListener('change', function() {
            if (this.value || profileSelect?.value || rimSelect?.value) {
                redirectToProducts();
            }
        });
    }

    if (profileSelect) {
        profileSelect.addEventListener('change', function() {
            if (this.value || widthSelect?.value || rimSelect?.value) {
                redirectToProducts();
            }
        });
    }

    if (rimSelect) {
        rimSelect.addEventListener('change', function() {
            if (this.value || widthSelect?.value || profileSelect?.value) {
                redirectToProducts();
            }
        });
    }

    // Handle form submit button click
    filterForm.addEventListener('submit', function(e) {
        e.preventDefault(); // Prevent default form submission
        redirectToProducts();
    });
});

