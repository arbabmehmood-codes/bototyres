// Contact Us Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const contactForm = document.getElementById('contact-form');
    const submitBtn = contactForm?.querySelector('.submit-btn');
    
    if (contactForm) {
        // Handle form submission
        contactForm.addEventListener('submit', function(e) {
            // Client-side validation
            const name = contactForm.querySelector('[name="name"]');
            const email = contactForm.querySelector('[name="email"]');
            const subject = contactForm.querySelector('[name="subject"]');
            const message = contactForm.querySelector('[name="message"]');
            
            let isValid = true;
            
            // Clear previous error states
            [name, email, subject, message].forEach(field => {
                if (field) {
                    field.classList.remove('error');
                }
            });
            
            // Validate name
            if (name && name.value.trim().length < 2) {
                showFieldError(name, 'Name must be at least 2 characters long');
                isValid = false;
            }
            
            // Validate email
            if (email && !isValidEmail(email.value)) {
                showFieldError(email, 'Please enter a valid email address');
                isValid = false;
            }
            
            // Validate subject
            if (subject && subject.value.trim().length < 3) {
                showFieldError(subject, 'Subject must be at least 3 characters long');
                isValid = false;
            }
            
            // Validate message
            if (message && message.value.trim().length < 10) {
                showFieldError(message, 'Message must be at least 10 characters long');
                isValid = false;
            }
            
            if (!isValid) {
                e.preventDefault();
                return false;
            }
            
            // Show loading state
            if (submitBtn) {
                submitBtn.disabled = true;
                const originalText = submitBtn.innerHTML;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> <span>Sending...</span>';
                
                // Re-enable after 5 seconds as fallback (in case of network issues)
                setTimeout(() => {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = originalText;
                }, 5000);
            }
        });
        
        // Real-time validation
        const formFields = contactForm.querySelectorAll('.form-control');
        formFields.forEach(field => {
            field.addEventListener('blur', function() {
                validateField(this);
            });
            
            field.addEventListener('input', function() {
                // Remove error state on input
                if (this.classList.contains('error')) {
                    this.classList.remove('error');
                    const errorMsg = this.parentElement.querySelector('.error-message');
                    if (errorMsg && !errorMsg.textContent.includes('⚠')) {
                        errorMsg.remove();
                    }
                }
            });
        });
    }
    
    // Auto-hide success messages after 5 seconds
    const successMessages = document.querySelectorAll('.alert-success');
    successMessages.forEach(msg => {
        setTimeout(() => {
            msg.style.transition = 'opacity 0.5s ease';
            msg.style.opacity = '0';
            setTimeout(() => {
                msg.remove();
            }, 500);
        }, 5000);
    });
});

function validateField(field) {
    const value = field.value.trim();
    const fieldName = field.name;
    
    field.classList.remove('error');
    let existingError = field.parentElement.querySelector('.error-message');
    if (existingError && !existingError.textContent.includes('⚠')) {
        existingError.remove();
    }
    
    let isValid = true;
    let errorMessage = '';
    
    switch (fieldName) {
        case 'name':
            if (value.length < 2) {
                isValid = false;
                errorMessage = 'Name must be at least 2 characters long';
            }
            break;
        case 'email':
            if (!isValidEmail(value)) {
                isValid = false;
                errorMessage = 'Please enter a valid email address';
            }
            break;
        case 'subject':
            if (value.length < 3) {
                isValid = false;
                errorMessage = 'Subject must be at least 3 characters long';
            }
            break;
        case 'message':
            if (value.length < 10) {
                isValid = false;
                errorMessage = 'Message must be at least 10 characters long';
            }
            break;
    }
    
    if (!isValid) {
        showFieldError(field, errorMessage);
    }
    
    return isValid;
}

function showFieldError(field, message) {
    field.classList.add('error');
    
    // Remove existing error message if any
    let existingError = field.parentElement.querySelector('.error-message');
    if (existingError) {
        existingError.remove();
    }
    
    // Create error message element
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-message';
    errorDiv.textContent = message;
    field.parentElement.appendChild(errorDiv);
    
    // Scroll to first error
    if (!document.querySelector('.error-message:first-of-type')) {
        field.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
}

function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

