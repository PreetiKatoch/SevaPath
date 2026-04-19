const API_BASE_URL = 'http://localhost:8000';

/**
 * Handle forgot password form submission
 * @param {Event} event - Form submit event
 */
async function handleForgotPassword(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value;
    const email = document.getElementById('email').value;
    const errorDiv = document.getElementById('error');
    const successDiv = document.getElementById('success');
    
    // Clear previous messages
    if (errorDiv) errorDiv.classList.remove('show');
    if (successDiv) successDiv.classList.remove('show');
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/admin/auth/forgot-password`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                username: username,
                email: email
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Password reset request failed');
        }
        
        // Show success message with instructions
        showSuccess(
            'Password reset link has been sent to your email address. ' +
            'Please check your inbox and follow the instructions. ' +
            'The link will expire in 1 hour.'
        );
        
        // Clear form
        event.target.reset();
        
        // Optionally redirect to login after some time
        setTimeout(() => {
            window.location.href = 'index.html';
        }, 5000);
        
    } catch (error) {
        showError(error.message);
    }
}
