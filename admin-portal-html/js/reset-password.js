const API_BASE_URL = 'http://localhost:8000';

/**
 * Validate password complexity
 * Password must be at least 8 characters long and contain:
 * - At least one uppercase letter
 * - At least one lowercase letter
 * - At least one number
 * - At least one special character
 * @param {string} password - Password to validate
 * @returns {object} - { valid: boolean, message: string }
 */
function validatePasswordComplexity(password) {
    if (password.length < 8) {
        return {
            valid: false,
            message: 'Password must be at least 8 characters long'
        };
    }
    
    if (!/[A-Z]/.test(password)) {
        return {
            valid: false,
            message: 'Password must contain at least one uppercase letter'
        };
    }
    
    if (!/[a-z]/.test(password)) {
        return {
            valid: false,
            message: 'Password must contain at least one lowercase letter'
        };
    }
    
    if (!/[0-9]/.test(password)) {
        return {
            valid: false,
            message: 'Password must contain at least one number'
        };
    }
    
    if (!/[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password)) {
        return {
            valid: false,
            message: 'Password must contain at least one special character'
        };
    }
    
    return { valid: true, message: '' };
}

/**
 * Extract reset token from URL query parameters
 * @returns {string|null} - Reset token or null if not found
 */
function getResetTokenFromURL() {
    const urlParams = new URLSearchParams(window.location.search);
    return urlParams.get('token');
}

/**
 * Handle password reset form submission
 * @param {Event} event - Form submit event
 */
async function handleResetPassword(event) {
    event.preventDefault();
    
    const newPassword = document.getElementById('newPassword').value;
    const confirmPassword = document.getElementById('confirmPassword').value;
    const errorDiv = document.getElementById('error');
    const successDiv = document.getElementById('success');
    
    // Clear previous messages
    if (errorDiv) errorDiv.classList.remove('show');
    if (successDiv) successDiv.classList.remove('show');
    
    // Extract token from URL
    const resetToken = getResetTokenFromURL();
    if (!resetToken) {
        showError('Invalid or missing reset token. Please request a new password reset link.');
        return;
    }
    
    // Validate new password matches confirmation
    if (newPassword !== confirmPassword) {
        showError('New password and confirmation do not match');
        return;
    }
    
    // Validate password complexity
    const validation = validatePasswordComplexity(newPassword);
    if (!validation.valid) {
        showError(validation.message);
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/admin/auth/reset-password`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                reset_token: resetToken,
                new_password: newPassword
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            // Handle expired token error specifically
            if (response.status === 400 && data.detail && data.detail.includes('expired')) {
                throw new Error('Password reset link has expired. Please request a new one.');
            }
            throw new Error(data.detail || 'Password reset failed');
        }
        
        // Show success message
        showSuccess('Password reset successfully! Redirecting to login...');
        
        // Clear form
        event.target.reset();
        
        // Redirect to login after 2 seconds
        setTimeout(() => {
            window.location.href = 'index.html';
        }, 2000);
        
    } catch (error) {
        showError(error.message);
    }
}

/**
 * Validate token on page load
 * Display error if token is missing
 */
function validateTokenOnLoad() {
    const resetToken = getResetTokenFromURL();
    if (!resetToken) {
        showError('Invalid or missing reset token. Please request a new password reset link from the login page.');
        
        // Disable form submission
        const form = document.querySelector('form');
        if (form) {
            const submitButton = form.querySelector('button[type="submit"]');
            if (submitButton) {
                submitButton.disabled = true;
            }
        }
    }
}

// Run validation on page load
validateTokenOnLoad();
