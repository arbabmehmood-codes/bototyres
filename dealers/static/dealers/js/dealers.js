/**
 * Dealers Location Map - Main JavaScript
 * Handles map initialization, marker management, and user interactions
 */

// Global state
const DealersMap = {
    map: null,
    markers: [],
    currentMarker: null,
    dealersData: [],
    searchTimeout: null,
    isInitialized: false,
};

// Configuration
const CONFIG = {
    PAKISTAN_CENTER: [30.3753, 69.3451],
    PAKISTAN_ZOOM: 6,
    PAKISTAN_BOUNDS: [
        [23.6345, 60.8729], // Southwest corner
        [37.0841, 77.8375]  // Northeast corner
    ],
    MAP_ZOOM_STREET: 12,
    DEBOUNCE_DELAY: 300,
};

/**
 * Initialize the application when DOM is ready
 */
document.addEventListener('DOMContentLoaded', function() {
    try {
        initializeApplication();
    } catch (error) {
        console.error('Error initializing dealers map:', error);
        showError('Failed to initialize map. Please refresh the page.');
    }
});

/**
 * Initialize the entire application
 */
function initializeApplication() {
    // Check if dealers data is available (from window object set by template)
    if (typeof window.dealersData !== 'undefined') {
        DealersMap.dealersData = window.dealersData;
    } else {
        // Fallback: try to get from element
        const dealersDataElement = document.getElementById('dealers-data');
        if (dealersDataElement) {
            try {
                DealersMap.dealersData = JSON.parse(dealersDataElement.textContent);
            } catch (error) {
                console.error('Error parsing dealers data:', error);
                DealersMap.dealersData = [];
            }
        } else {
            console.warn('Dealers data not found');
            DealersMap.dealersData = [];
        }
    }

    // Check for error message from server
    if (typeof window.pageError !== 'undefined' && window.pageError) {
        console.error('Page error:', window.pageError);
        showToast(window.pageError, 'error');
    }

    // Check if Leaflet is loaded
    if (typeof L === 'undefined') {
        showError('Map library failed to load. Please refresh the page.');
        return;
    }

    // Initialize map
    initializeMap();
    
    // Add dealers to map
    if (DealersMap.dealersData && DealersMap.dealersData.length > 0) {
        addDealersToMap();
    } else {
        showNoDealersMessage();
    }
    
    // Setup event handlers (search removed per user request)
    
    DealersMap.isInitialized = true;
}

/**
 * Hide loading state
 */
function hideLoading() {
    const loadingElement = document.getElementById('map-loading');
    if (loadingElement) {
        loadingElement.style.display = 'none';
    }
}

/**
 * Show loading state
 */
function showLoading() {
    const loadingElement = document.getElementById('map-loading');
    if (loadingElement) {
        loadingElement.style.display = 'flex';
    }
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast-notification');
    const toastMessage = document.getElementById('toast-message');
    
    if (!toast || !toastMessage) return;
    
    // Remove existing type classes
    toast.classList.remove('error', 'success', 'info');
    toast.classList.add(type);
    
    // Set icon based on type
    const icon = toast.querySelector('i');
    if (icon) {
        if (type === 'error') {
            icon.className = 'fas fa-exclamation-circle';
        } else if (type === 'success') {
            icon.className = 'fas fa-check-circle';
        } else {
            icon.className = 'fas fa-info-circle';
        }
    }
    
    toastMessage.textContent = message;
    toast.classList.add('show');
    
    // Auto hide after 5 seconds
    setTimeout(() => {
        toast.classList.remove('show');
    }, 5000);
}

/**
 * Initialize the Leaflet map
 */
function initializeMap() {
    const mapElement = document.getElementById('dealers-map');
    if (!mapElement) {
        throw new Error('Map container not found');
    }

    showLoading();

    try {
        DealersMap.map = L.map('dealers-map', {
            center: CONFIG.PAKISTAN_CENTER,
            zoom: CONFIG.PAKISTAN_ZOOM,
            zoomControl: true,
            attributionControl: true,
            preferCanvas: true, // Better performance for many markers
            fadeAnimation: true,
            zoomAnimation: true,
            zoomAnimationThreshold: 4,
        });

        // Add OpenStreetMap tiles with better error handling
        const tileLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors',
            maxZoom: 19,
            minZoom: 5,
            errorTileUrl: 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7',
            tileSize: 256,
            zoomOffset: 0,
            crossOrigin: true,
        });
        
        tileLayer.addTo(DealersMap.map);
        
        // Store tile layer for potential retry
        DealersMap.tileLayer = tileLayer;

        // Handle tile loading errors with retry
        let tileErrorCount = 0;
        DealersMap.map.on('tileerror', function(error, tile) {
            tileErrorCount++;
            if (tileErrorCount > 10) {
                console.warn('Multiple tile loading errors detected');
                // Could show a subtle warning but not intrusive
            }
        });
        
        // Reset error count on successful tile load
        DealersMap.map.on('tileload', function() {
            if (tileErrorCount > 0) {
                tileErrorCount = 0;
            }
        });

        // Set view bounds to Pakistan
        const pakistanBounds = L.latLngBounds(CONFIG.PAKISTAN_BOUNDS);
        DealersMap.map.setMaxBounds(pakistanBounds);
        
        // Fit bounds if we have map bounds from server
        if (window.mapBounds) {
            try {
                const bounds = L.latLngBounds([
                    [window.mapBounds.south, window.mapBounds.west],
                    [window.mapBounds.north, window.mapBounds.east]
                ]);
                DealersMap.map.fitBounds(bounds, { 
                    padding: [50, 50],
                    animate: false, // Don't animate initial load
                });
            } catch (error) {
                console.warn('Error setting map bounds:', error);
            }
        }
        
        // Hide loading when map is ready and tiles are loaded
        DealersMap.map.whenReady(() => {
            // Ensure map fills container properly
            DealersMap.map.invalidateSize();
            // Wait a bit for tiles to start loading
            setTimeout(() => {
                hideLoading();
                DealersMap.map.invalidateSize();
            }, 300);
        });
        
        // Also hide loading if tiles take too long (fallback)
        setTimeout(() => {
            hideLoading();
        }, 3000);
    } catch (error) {
        console.error('Error initializing map:', error);
        hideLoading();
        showError('Failed to initialize map. Please refresh the page.');
        throw error;
    }
}

/**
 * Add dealer markers to the map
 */
function addDealersToMap() {
    if (!DealersMap.map || !DealersMap.dealersData || DealersMap.dealersData.length === 0) {
        return;
    }

    try {
        // Clear existing markers
        clearMarkers();

        // Create custom icon for markers
        const dealerIcon = L.divIcon({
            className: 'custom-dealer-marker',
            html: '<div class="marker-pin"><i class="fas fa-map-marker-alt"></i></div>',
            iconSize: [40, 40],
            iconAnchor: [20, 40],
            popupAnchor: [0, -40],
        });

        // Add markers for each dealer
        DealersMap.dealersData.forEach(dealer => {
            try {
                // Validate coordinates
                if (!dealer.latitude || !dealer.longitude) {
                    console.warn('Dealer missing coordinates:', dealer);
                    return;
                }

                const lat = parseFloat(dealer.latitude);
                const lng = parseFloat(dealer.longitude);

                if (isNaN(lat) || isNaN(lng)) {
                    console.warn('Invalid coordinates for dealer:', dealer);
                    return;
                }

                const marker = L.marker([lat, lng], {
                    icon: dealerIcon,
                    keyboard: true,
                    title: dealer.name, // Tooltip on hover
                }).addTo(DealersMap.map);


                // Store dealer data in marker
                marker.dealerData = dealer;
                
                // Add hover effects

                DealersMap.markers.push(marker);
            } catch (error) {
                console.error('Error adding marker for dealer:', dealer, error);
            }
        });

        // Fit map to show all markers if we have any
        if (DealersMap.markers.length > 0) {
            try {
                const group = new L.featureGroup(DealersMap.markers);
                const bounds = group.getBounds();
                
                // Only fit bounds if we have multiple markers or if no bounds were set initially
                if (DealersMap.markers.length > 1 || !window.mapBounds) {
                    DealersMap.map.fitBounds(bounds.pad(0.1), {
                        padding: [50, 50],
                        maxZoom: 15,
                        animate: true,
                        duration: 0.8,
                    });
                } else {
                    // For single marker, just center on it with appropriate zoom
                    const marker = DealersMap.markers[0];
                    DealersMap.map.setView(marker.getLatLng(), 13, {
                        animate: true,
                        duration: 0.8,
                    });
                }
            } catch (error) {
                console.warn('Error fitting bounds:', error);
            }
        }
    } catch (error) {
        console.error('Error adding dealers to map:', error);
        showError('Error displaying dealers on map.');
    }
}


/**
 * Setup search functionality
 */
function setupSearch() {
    const searchInput = document.getElementById('dealer-search');
    const clearBtn = document.getElementById('clear-search');

    if (!searchInput) {
        return;
    }

    // Debounced search
    searchInput.addEventListener('input', function(e) {
        const searchTerm = e.target.value.toLowerCase().trim();
        
        // Clear previous timeout
        if (DealersMap.searchTimeout) {
            clearTimeout(DealersMap.searchTimeout);
        }

        // Show/hide clear button
        if (clearBtn) {
            clearBtn.style.display = searchTerm ? 'block' : 'none';
        }

        // Debounce the search
        DealersMap.searchTimeout = setTimeout(() => {
            performSearch(searchTerm);
        }, CONFIG.DEBOUNCE_DELAY);
    });

    // Clear search
    if (clearBtn) {
        clearBtn.addEventListener('click', function() {
            searchInput.value = '';
            if (clearBtn) clearBtn.style.display = 'none';
            performSearch('');
        });
    }
}

/**
 * Perform search and filter dealers
 */
function performSearch(searchTerm) {
    try {

        // Filter map markers
        const visibleMarkers = [];
        DealersMap.markers.forEach(marker => {
            const dealer = marker.dealerData;
            if (!dealer) return;

            const matches = !searchTerm ||
                (dealer.name && dealer.name.toLowerCase().includes(searchTerm)) ||
                (dealer.phone_number && dealer.phone_number.toLowerCase().includes(searchTerm)) ||
                (dealer.address && dealer.address.toLowerCase().includes(searchTerm));

            if (matches) {
                if (!DealersMap.map.hasLayer(marker)) {
                    marker.addTo(DealersMap.map);
                }
                visibleMarkers.push(marker);
            } else {
                if (DealersMap.map.hasLayer(marker)) {
                    DealersMap.map.removeLayer(marker);
                }
            }
        });

        // Fit bounds to visible markers with smooth animation
        if (visibleMarkers.length > 0) {
            try {
                const group = new L.featureGroup(visibleMarkers);
                const bounds = group.getBounds();
                
                if (visibleMarkers.length === 1) {
                    // Single marker - center on it
                    const marker = visibleMarkers[0];
                    DealersMap.map.setView(marker.getLatLng(), 13, {
                        animate: true,
                        duration: 0.5,
                    });
                } else {
                    // Multiple markers - fit bounds
                    DealersMap.map.fitBounds(bounds.pad(0.1), {
                        padding: [50, 50],
                        maxZoom: 15,
                        animate: true,
                        duration: 0.5,
                    });
                }
            } catch (error) {
                console.warn('Error fitting bounds:', error);
            }
        }
    } catch (error) {
        console.error('Error performing search:', error);
    }
}


/**
 * Clear all markers from the map
 */
function clearMarkers() {
    DealersMap.markers.forEach(marker => {
        if (DealersMap.map && DealersMap.map.hasLayer(marker)) {
            DealersMap.map.removeLayer(marker);
        }
    });
    DealersMap.markers = [];
}

/**
 * Show error message
 */
function showError(message) {
    hideLoading();
    const mapContainer = document.getElementById('dealers-map');
    if (mapContainer) {
        mapContainer.innerHTML = `
            <div class="map-error">
                <i class="fas fa-exclamation-triangle"></i>
                <p><strong>Error</strong></p>
                <p>${escapeHtml(message)}</p>
                <button onclick="location.reload()" style="margin-top: 1rem; padding: 0.5rem 1rem; background: #FFA500; color: #fff; border: none; border-radius: 4px; cursor: pointer;">
                    <i class="fas fa-redo"></i> Reload Page
                </button>
            </div>
        `;
    }
    showToast(message, 'error');
}

/**
 * Show no dealers message
 */
function showNoDealersMessage() {
    const mapContainer = document.getElementById('dealers-map');
    if (mapContainer && DealersMap.map) {
        // Message will be shown in the template
    }
}

/**
 * Show no results message
 */
function showNoResultsMessage() {
    // Could add a toast notification here
    console.log('No dealers found matching search criteria');
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    if (text == null) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Add custom marker styles
const style = document.createElement('style');
style.textContent = `
    .custom-dealer-marker {
        background: transparent;
        border: none;
    }
    
    .marker-pin {
        width: 40px;
        height: 40px;
        background: #FFA500;
        border-radius: 50% 50% 50% 0;
        transform: rotate(-45deg);
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
        cursor: pointer;
        border: 2px solid #fff;
    }
    
    .marker-pin:hover {
        transform: rotate(-45deg) scale(1.2);
        z-index: 1000;
        background: #FF9F00;
    }
    
    .marker-pin i {
        color: #fff;
        font-size: 20px;
        transform: rotate(45deg);
    }
    
    .dealer-popup-wrapper .leaflet-popup-content {
        min-width: 200px;
    }
    
    .dealer-popup h4 {
        margin: 0 0 0.5rem 0;
        color: #FFA500;
        font-size: 1.1rem;
        font-weight: 600;
    }
    
    .dealer-popup p {
        margin: 0.5rem 0;
        color: #555;
    }
    
    .dealer-popup i {
        color: #FFA500;
        margin-right: 0.5rem;
    }
`;
document.head.appendChild(style);
