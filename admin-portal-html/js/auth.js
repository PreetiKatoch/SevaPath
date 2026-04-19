const API_BASE_URL = 'http://localhost:8000';

/**
 * Handle admin login
 * @param {Event} event - Form submit event
 */
async function handleLogin(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const errorDiv = document.getElementById('error');
    const warningDiv = document.getElementById('warning');
    
    // Clear previous messages
    if (errorDiv) errorDiv.classList.remove('show');
    if (warningDiv) warningDiv.classList.remove('show');
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/admin/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                username: username,
                password: password
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Login failed');
        }
        
        // Store token and user info
        localStorage.setItem('admin_token', data.access_token);
        localStorage.setItem('admin_username', data.username);
        localStorage.setItem('admin_role', data.role);
        
        // Check if using default password
        if (password === 'Testing123#') {
            // Store flag for dashboard to show warning
            localStorage.setItem('default_password_warning', 'true');
        }
        
        // Redirect to dashboard
        window.location.href = 'dashboard.html';
        
    } catch (error) {
        if (errorDiv) {
            errorDiv.textContent = error.message;
            errorDiv.classList.add('show');
        }
    }
}

/**
 * Handle admin logout
 * Clears localStorage and redirects to login page
 */
function handleLogout() {
    localStorage.removeItem('admin_token');
    localStorage.removeItem('admin_username');
    localStorage.removeItem('admin_role');
    localStorage.removeItem('default_password_warning');
    window.location.href = 'index.html';
}

/**
 * Check authentication status on page load
 * Redirects to appropriate page based on token presence
 */
function checkAuth() {
    const token = localStorage.getItem('admin_token');
    const currentPage = window.location.pathname;
    
    // List of public pages that don't require authentication
    const publicPages = [
        'index.html',
        'change-password.html',
        'forgot-password.html',
        'reset-password.html'
    ];
    
    // Check if current page is public
    const isPublicPage = publicPages.some(page => currentPage.includes(page));
    
    // If no token and trying to access protected page, redirect to login
    if (!token && !isPublicPage) {
        window.location.href = 'index.html';
        return;
    }
    
    // If has token and on login page, redirect to dashboard
    if (token && currentPage.includes('index.html')) {
        window.location.href = 'dashboard.html';
        return;
    }
    
    // Display admin username in navbar if on authenticated page
    if (token && !isPublicPage) {
        const adminUsername = localStorage.getItem('admin_username');
        const usernameElement = document.getElementById('adminUsername');
        if (usernameElement && adminUsername) {
            usernameElement.textContent = `Logged in as: ${adminUsername}`;
        }
    }
    
    // Check for default password warning
    if (token && !isPublicPage) {
        const defaultPasswordWarning = localStorage.getItem('default_password_warning');
        if (defaultPasswordWarning === 'true') {
            showDefaultPasswordWarning();
        }
    }
}

/**
 * Display default password warning
 * Shows a warning banner when user is using default password
 */
function showDefaultPasswordWarning() {
    const warningDiv = document.getElementById('warning');
    if (warningDiv) {
        warningDiv.innerHTML = `
            ⚠️ You are using the default password. Please change it immediately for security.
            <a href="change-password.html" style="color: #fff; text-decoration: underline; margin-left: 10px;">Change Password</a>
        `;
        warningDiv.classList.add('show');
    }
}

/**
 * Dismiss default password warning
 * Removes the warning flag from localStorage
 */
function dismissDefaultPasswordWarning() {
    localStorage.removeItem('default_password_warning');
    const warningDiv = document.getElementById('warning');
    if (warningDiv) {
        warningDiv.classList.remove('show');
    }
}

// Run auth check on page load
checkAuth();
