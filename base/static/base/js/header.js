/*
 * HEADER JAVASCRIPT - Scoped to header element only
 * All functionality in this file is specifically for the site header.
 * These selectors target only elements within the header.
 * DO NOT modify header functionality in other JS files.
 */

// Header Scroll Effect - Transparent to White
function initHeaderScroll() {
    const header = document.querySelector('header');
    if (!header) return;
    
    let lastScroll = 0;
    const scrollThreshold = 100;
    
    window.addEventListener('scroll', function() {
        const currentScroll = window.pageYOffset || document.documentElement.scrollTop;
        
        if (currentScroll > scrollThreshold) {
            header.classList.add('scrolled');
            document.body.classList.add('header-scrolled');
        } else {
            header.classList.remove('scrolled');
            document.body.classList.remove('header-scrolled');
        }
        
        lastScroll = currentScroll;
    });
    
    // Check initial scroll position
    if (window.pageYOffset > scrollThreshold) {
        header.classList.add('scrolled');
        document.body.classList.add('header-scrolled');
    }
}

// Mobile Menu Toggle
document.addEventListener('DOMContentLoaded', function() {
    // Initialize header scroll effect
    initHeaderScroll();
    
    // Scope all selectors to header element to prevent conflicts
    const header = document.querySelector('header');
    if (!header) return; // Exit if header doesn't exist
    
    const mobileToggle = header.querySelector('#mobileToggle');
    const navWrapper = header.querySelector('.nav-wrapper');
    const navOverlay = header.querySelector('#navOverlay');
    
    function toggleMenu() {
        const isActive = navWrapper.classList.contains('active');
        mobileToggle.classList.toggle('active');
        navWrapper.classList.toggle('active');
        
        if (navOverlay) {
            if (!isActive) {
                navOverlay.classList.add('active');
                document.body.style.overflow = 'hidden';
            } else {
                navOverlay.classList.remove('active');
                document.body.style.overflow = '';
            }
        }
    }
    
    if (mobileToggle && navWrapper) {
        mobileToggle.addEventListener('click', function() {
            toggleMenu();
        });
        
        // Close menu when clicking on overlay
        if (navOverlay) {
            navOverlay.addEventListener('click', function() {
                toggleMenu();
            });
        }
        
        // Close menu when clicking on a regular link (not dropdown toggles or dropdown items)
        const navLinks = navWrapper.querySelectorAll('.nav-menu > li > a:not(.dropdown-toggle)');
        navLinks.forEach(link => {
            link.addEventListener('click', function() {
                toggleMenu();
            });
        });
        
        // Close menu when clicking on dropdown menu items
        const dropdownMenuLinks = navWrapper.querySelectorAll('.dropdown-menu a');
        dropdownMenuLinks.forEach(link => {
            link.addEventListener('click', function() {
                toggleMenu();
            });
        });
    }
    
    // Dropdown functionality - hover for desktop, click for mobile
    // Scoped to header only
    const dropdowns = header.querySelectorAll('.dropdown');
    
    // Function to check if mobile
    function isMobile() {
        return window.innerWidth <= 768;
    }
    
    // Add click functionality for mobile
    dropdowns.forEach(dropdown => {
        const toggle = dropdown.querySelector('.dropdown-toggle');
        
        if (toggle) {
            toggle.addEventListener('click', function(e) {
                // Only prevent default and handle on mobile
                if (isMobile()) {
                    e.preventDefault();
                    e.stopPropagation();
                    
                    const isActive = dropdown.classList.contains('active');
                    
                    // Close all dropdowns first
                    dropdowns.forEach(otherDropdown => {
                        if (otherDropdown !== dropdown) {
                            otherDropdown.classList.remove('active');
                        }
                    });
                    
                    // Toggle current dropdown
                    if (!isActive) {
                        dropdown.classList.add('active');
                    } else {
                        dropdown.classList.remove('active');
                    }
                }
            });
        }
    });
    
    // Close dropdowns when clicking outside on mobile
    document.addEventListener('click', function(event) {
        if (isMobile()) {
            const clickedDropdown = event.target.closest('.dropdown');
            const clickedToggle = event.target.closest('.dropdown-toggle');
            
            // Don't close if clicking on dropdown toggle or inside dropdown
            if (!clickedDropdown && !clickedToggle) {
                dropdowns.forEach(dropdown => {
                    dropdown.classList.remove('active');
                });
            }
        }
    });
    
    // User Menu Dropdown Toggle
    const userMenuToggle = header.querySelector('#userMenuToggle');
    const userDropdownMenu = header.querySelector('#userDropdownMenu');

    if (userMenuToggle && userDropdownMenu) {
        userMenuToggle.addEventListener('click', function(e) {
            e.preventDefault();
            userDropdownMenu.classList.toggle('active');
        });

        // Close dropdown when clicking outside
        document.addEventListener('click', function(e) {
            if (!userMenuToggle.contains(e.target) && !userDropdownMenu.contains(e.target)) {
                userDropdownMenu.classList.remove('active');
            }
        });
    }

    // Load cart count for all users (authenticated and anonymous)
    function loadCartCount() {
        fetch('/cart/count/', {
            method: 'GET',
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
            },
        })
        .then(response => response.json())
        .then(data => {
            const cartCountBadge = header.querySelector('.cart-count');
            if (cartCountBadge) {
                if (data.count > 0) {
                    cartCountBadge.textContent = data.count;
                    cartCountBadge.style.display = 'flex';
                } else {
                    cartCountBadge.textContent = '';
                    cartCountBadge.style.display = 'none';
                }
            }
        })
        .catch(() => {
            // Silently fail if cart count can't be loaded
        });
    }
    
    // Load cart count on page load
    loadCartCount();
    
    // Logo rotation functionality
    const logo1 = header.querySelector('.logo-1');
    const logo2 = header.querySelector('.logo-2');
    
    if (logo1 && logo2) {
        // Ensure initial state: logo 1 visible, logo 2 hidden
        logo1.classList.remove('hidden');
        logo2.classList.remove('visible');
        
        // Force initial styles
        logo1.style.opacity = '1';
        logo2.style.opacity = '0';
        
        let currentLogo = 1; // Start with logo 1
        
        function rotateLogo() {
            if (currentLogo === 1) {
                // Switch from logo 1 to logo 2
                logo1.classList.add('hidden');
                logo1.style.opacity = '0';
                logo2.classList.add('visible');
                logo2.style.opacity = '1';
                currentLogo = 2;
            } else {
                // Switch from logo 2 to logo 1
                logo1.classList.remove('hidden');
                logo1.style.opacity = '1';
                logo2.classList.remove('visible');
                logo2.style.opacity = '0';
                currentLogo = 1;
                console.log('Switched to logo 1');
            }
        }
        
        // Rotate logos every 30 seconds (30000 milliseconds)
        // Start the rotation after 30 seconds
        // TEST: Using 3 seconds for testing - change back to 30000 after verification
        const rotationInterval = 3000; // Change to 30000 for production
        setTimeout(function() {
            rotateLogo(); // First rotation
            setInterval(rotateLogo, rotationInterval); // Then continue every interval
        }, rotationInterval);
    }
});
