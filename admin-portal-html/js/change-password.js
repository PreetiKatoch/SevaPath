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
 * Handle password change form submission
 * @param {Event} event - Form submit event
 */
async function handleChangePassword(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value;
    const oldPassword = document.getElementById('oldPassword').value;
    const newPassword = document.getElementById('newPassword').value;
    const confirmPassword = document.getElementById('confirmPassword').value;
    const errorDiv = document.getElementById('error');
    const successDiv = document.getElementById('success');
    
    // Clear previous messages
    if (errorDiv) errorDiv.classList.remove('show');
    if (successDiv) successDiv.classList.remove('show');
    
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
    
    // Check if new password is same as old password
    if (oldPassword === newPassword) {
        showError('New password must be different from old password');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/admin/auth/change-password`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                username: username,
                old_password: oldPassword,
                new_password: newPassword
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Password change failed');
        }
        
        // Show success message
        showSuccess('Password changed successfully! Redirecting to login...');
        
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
