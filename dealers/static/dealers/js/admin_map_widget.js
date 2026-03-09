// Global map instances storage
const adminMaps = {};

// Pakistan center coordinates
const PAKISTAN_CENTER = [30.3753, 69.3451];
const PAKISTAN_ZOOM = 6;

// Initialize admin map widget
function initializeAdminMap(widgetName) {
    const mapId = `admin-map-${widgetName}`;
    const mapElement = document.getElementById(mapId);
    
    if (!mapElement) {
        return;
    }

    // Initialize map centered on Pakistan
    const map = L.map(mapId, {
        center: PAKISTAN_CENTER,
        zoom: PAKISTAN_ZOOM,
        zoomControl: true,
    });

    // Add OpenStreetMap tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19,
    }).addTo(map);

    // Set view bounds to Pakistan
    const pakistanBounds = L.latLngBounds(
        [23.6345, 60.8729], // Southwest corner
        [37.0841, 77.8375]  // Northeast corner
    );
    map.setMaxBounds(pakistanBounds);

    // Get coordinate input fields
    const latInput = document.getElementById('id_latitude');
    const lngInput = document.getElementById('id_longitude');

    // Create custom marker icon
    const markerIcon = L.divIcon({
        className: 'custom-admin-marker',
        html: '<div class="marker-pin-admin"><i class="fas fa-map-marker-alt"></i></div>',
        iconSize: [30, 30],
        iconAnchor: [15, 30],
    });

    let marker = null;

    // Load existing coordinates if available
    if (latInput && lngInput && latInput.value && lngInput.value) {
        const lat = parseFloat(latInput.value);
        const lng = parseFloat(lngInput.value);
        if (!isNaN(lat) && !isNaN(lng)) {
            marker = L.marker([lat, lng], { icon: markerIcon }).addTo(map);
            map.setView([lat, lng], 13);
        }
    }

    // Handle map click to set coordinates
    map.on('click', function(e) {
        const lat = e.latlng.lat.toFixed(6);
        const lng = e.latlng.lng.toFixed(6);

        // Update input fields
        if (latInput) latInput.value = lat;
        if (lngInput) lngInput.value = lng;

        // Update or create marker
        if (marker) {
            marker.setLatLng([lat, lng]);
        } else {
            marker = L.marker([lat, lng], { icon: markerIcon }).addTo(map);
        }
    });

    // Setup search functionality
    const searchInput = document.getElementById(`location-search-${widgetName}`);
    const searchBtn = document.getElementById(`search-btn-${widgetName}`);
    const searchResults = document.getElementById(`search-results-${widgetName}`);
    const clearBtn = document.getElementById(`clear-coords-${widgetName}`);

    let searchTimeout;

    // Search on button click
    if (searchBtn) {
        searchBtn.addEventListener('click', function() {
            performSearch();
        });
    }

    // Search on Enter key
    if (searchInput) {
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                performSearch();
            }
        });

        // Debounced search as user types
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(function() {
                if (searchInput.value.trim().length > 2) {
                    performSearch();
                }
            }, 500);
        });
    }

    // Perform geocoding search
    function performSearch() {
        const query = searchInput.value.trim();
        if (!query) {
            return;
        }

        // Add "Pakistan" to search query to prioritize Pakistan results
        const searchQuery = query.includes('Pakistan') ? query : `${query}, Pakistan`;

        // Show loading
        searchResults.innerHTML = '<div class="loading">Searching...</div>';
        searchResults.classList.add('active');
        if (searchBtn) searchBtn.disabled = true;

        // Use Nominatim API for geocoding
        const url = `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(searchQuery)}&limit=10&countrycodes=pk&bounded=1&viewbox=60.8729,23.6345,77.8375,37.0841`;

        fetch(url, {
            headers: {
                'User-Agent': 'TheTyreExperts-Admin/1.0'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (searchBtn) searchBtn.disabled = false;

            if (data.length === 0) {
                searchResults.innerHTML = '<div class="no-results">No results found. Try a different search term.</div>';
                return;
            }

            // Display results
            let resultsHTML = '';
            data.forEach(result => {
                const displayName = result.display_name.split(',')[0]; // Get first part of name
                resultsHTML += `
                    <div class="search-result-item" data-lat="${result.lat}" data-lng="${result.lon}" data-name="${escapeHtml(result.display_name)}">
                        <div class="result-name">${escapeHtml(displayName)}</div>
                        <div class="result-address">${escapeHtml(result.display_name)}</div>
                    </div>
                `;
            });
            searchResults.innerHTML = resultsHTML;

            // Add click handlers to results
            searchResults.querySelectorAll('.search-result-item').forEach(item => {
                item.addEventListener('click', function() {
                    const lat = parseFloat(this.dataset.lat);
                    const lng = parseFloat(this.dataset.lng);
                    const name = this.dataset.name;

                    // Update coordinates
                    if (latInput) latInput.value = lat.toFixed(6);
                    if (lngInput) lngInput.value = lng.toFixed(6);

                    // Update marker
                    if (marker) {
                        marker.setLatLng([lat, lng]);
                    } else {
                        marker = L.marker([lat, lng], { icon: markerIcon }).addTo(map);
                    }

                    // Center map on location
                    map.setView([lat, lng], 13, { animate: true });

                    // Close results
                    searchResults.classList.remove('active');
                    searchInput.value = name.split(',')[0]; // Set input to location name
                });
            });
        })
        .catch(error => {
            if (searchBtn) searchBtn.disabled = false;
            searchResults.innerHTML = '<div class="no-results">Error searching. Please try again.</div>';
            console.error('Geocoding error:', error);
        });
    }

    // Clear coordinates button
    if (clearBtn) {
        clearBtn.addEventListener('click', function() {
            if (latInput) latInput.value = '';
            if (lngInput) lngInput.value = '';
            if (marker) {
                map.removeLayer(marker);
                marker = null;
            }
            if (searchInput) searchInput.value = '';
            searchResults.classList.remove('active');
        });
    }

    // Close search results when clicking outside
    document.addEventListener('click', function(e) {
        if (!searchResults.contains(e.target) && e.target !== searchInput && e.target !== searchBtn) {
            searchResults.classList.remove('active');
        }
    });

    // Store map instance
    adminMaps[widgetName] = {
        map: map,
        marker: marker,
        latInput: latInput,
        lngInput: lngInput,
    };
}

// Initialize admin map widget for the admin template
function initializeAdminMapWidget(widgetName, latInput, lngInput) {
    const mapId = 'admin-map-container';
    const mapElement = document.getElementById(mapId);
    
    if (!mapElement || !latInput || !lngInput) {
        return;
    }

    // Initialize map centered on Pakistan
    const map = L.map(mapId, {
        center: PAKISTAN_CENTER,
        zoom: PAKISTAN_ZOOM,
        zoomControl: true,
    });

    // Add OpenStreetMap tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19,
    }).addTo(map);

    // Set view bounds to Pakistan
    const pakistanBounds = L.latLngBounds(
        [23.6345, 60.8729], // Southwest corner
        [37.0841, 77.8375]  // Northeast corner
    );
    map.setMaxBounds(pakistanBounds);

    // Create custom marker icon
    const markerIcon = L.divIcon({
        className: 'custom-admin-marker',
        html: '<div class="marker-pin-admin"><i class="fas fa-map-marker-alt"></i></div>',
        iconSize: [30, 30],
        iconAnchor: [15, 30],
    });

    let marker = null;

    // Load existing coordinates if available
    if (latInput.value && lngInput.value) {
        const lat = parseFloat(latInput.value);
        const lng = parseFloat(lngInput.value);
        if (!isNaN(lat) && !isNaN(lng)) {
            marker = L.marker([lat, lng], { icon: markerIcon }).addTo(map);
            map.setView([lat, lng], 13);
        }
    }

    // Handle map click to set coordinates
    map.on('click', function(e) {
        const lat = e.latlng.lat.toFixed(6);
        const lng = e.latlng.lng.toFixed(6);

        // Update input fields
        latInput.value = lat;
        lngInput.value = lng;

        // Update or create marker
        if (marker) {
            marker.setLatLng([lat, lng]);
        } else {
            marker = L.marker([lat, lng], { icon: markerIcon }).addTo(map);
        }
    });

    // Setup search functionality
    const searchInput = document.getElementById(`location-search-${widgetName}`);
    const searchBtn = document.getElementById(`search-btn-${widgetName}`);
    const searchResults = document.getElementById(`search-results-${widgetName}`);

    let searchTimeout;

    // Search on button click
    if (searchBtn) {
        searchBtn.addEventListener('click', function() {
            performSearch();
        });
    }

    // Search on Enter key
    if (searchInput) {
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                performSearch();
            }
        });

        // Debounced search as user types
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(function() {
                if (searchInput.value.trim().length > 2) {
                    performSearch();
                }
            }, 500);
        });
    }

    // Perform geocoding search
    function performSearch() {
        const query = searchInput.value.trim();
        if (!query) {
            return;
        }

        // Add "Pakistan" to search query to prioritize Pakistan results
        const searchQuery = query.includes('Pakistan') ? query : `${query}, Pakistan`;

        // Show loading
        searchResults.innerHTML = '<div class="loading">Searching...</div>';
        searchResults.classList.add('active');
        if (searchBtn) searchBtn.disabled = true;

        // Use Nominatim API for geocoding
        const url = `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(searchQuery)}&limit=10&countrycodes=pk&bounded=1&viewbox=60.8729,23.6345,77.8375,37.0841`;

        fetch(url, {
            headers: {
                'User-Agent': 'TheTyreExperts-Admin/1.0'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (searchBtn) searchBtn.disabled = false;

            if (data.length === 0) {
                searchResults.innerHTML = '<div class="no-results">No results found. Try a different search term.</div>';
                return;
            }

            // Display results
            let resultsHTML = '';
            data.forEach(result => {
                const displayName = result.display_name.split(',')[0];
                resultsHTML += `
                    <div class="search-result-item" data-lat="${result.lat}" data-lng="${result.lon}" data-name="${escapeHtml(result.display_name)}">
                        <div class="result-name">${escapeHtml(displayName)}</div>
                        <div class="result-address">${escapeHtml(result.display_name)}</div>
                    </div>
                `;
            });
            searchResults.innerHTML = resultsHTML;

            // Add click handlers to results
            searchResults.querySelectorAll('.search-result-item').forEach(item => {
                item.addEventListener('click', function() {
                    const lat = parseFloat(this.dataset.lat);
                    const lng = parseFloat(this.dataset.lng);
                    const name = this.dataset.name;

                    // Update coordinates
                    latInput.value = lat.toFixed(6);
                    lngInput.value = lng.toFixed(6);

                    // Update marker
                    if (marker) {
                        marker.setLatLng([lat, lng]);
                    } else {
                        marker = L.marker([lat, lng], { icon: markerIcon }).addTo(map);
                    }

                    // Center map on location
                    map.setView([lat, lng], 13, { animate: true });

                    // Close results
                    searchResults.classList.remove('active');
                    searchInput.value = name.split(',')[0];
                });
            });
        })
        .catch(error => {
            if (searchBtn) searchBtn.disabled = false;
            searchResults.innerHTML = '<div class="no-results">Error searching. Please try again.</div>';
            console.error('Geocoding error:', error);
        });
    }

    // Close search results when clicking outside
    document.addEventListener('click', function(e) {
        if (searchResults && !searchResults.contains(e.target) && e.target !== searchInput && e.target !== searchBtn) {
            searchResults.classList.remove('active');
        }
    });

    // Store map instance
    adminMaps[widgetName] = {
        map: map,
        marker: marker,
        latInput: latInput,
        lngInput: lngInput,
    };
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

