// API_BASE_URL is defined in auth.js (loaded first)

/**
 * Fetch with authentication
 * Wrapper function that adds JWT token to all API requests
 * @param {string} url - API endpoint URL
 * @param {object} options - Fetch options (method, headers, body, etc.)
 * @returns {Promise<Response>} - Fetch response
 */
async function fetchWithAuth(url, options = {}) {
    const token = localStorage.getItem('admin_token');
    
    // If no token, redirect to login
    if (!token) {
        window.location.href = 'index.html';
        throw new Error('No authentication token found');
    }
    
    // Prepare headers with authentication
    const headers = {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
        ...options.headers
    };
    
    try {
        const response = await fetch(url, {
            ...options,
            headers
        });
        
        // Handle authentication errors (401 Unauthorized)
        if (response.status === 401) {
            localStorage.removeItem('admin_token');
            localStorage.removeItem('admin_username');
            localStorage.removeItem('admin_role');
            localStorage.removeItem('default_password_warning');
            window.location.href = 'index.html';
            throw new Error('Session expired. Please login again.');
        }
        
        // Handle forbidden errors (403 Forbidden)
        if (response.status === 403) {
            showError('You do not have permission to perform this action');
            throw new Error('Forbidden');
        }
        
        // Handle bad request errors (400 Bad Request)
        if (response.status === 400) {
            const data = await response.json();
            if (data.detail && Array.isArray(data.detail)) {
                // Validation errors from FastAPI
                const errors = data.detail.map(err => 
                    `${err.loc.join('.')}: ${err.msg}`
                ).join(', ');
                showError(errors);
                throw new Error(errors);
            } else if (data.detail) {
                showError(data.detail);
                throw new Error(data.detail);
            }
            showError('Invalid request. Please check your input.');
            throw new Error('Bad Request');
        }
        
        // Handle internal server errors (500 Internal Server Error)
        if (response.status === 500) {
            showError('An error occurred on the server. Please try again later.');
            throw new Error('Internal Server Error');
        }
        
        // Handle not found errors (404 Not Found)
        if (response.status === 404) {
            // Don't show error for 404 - let the caller handle it
            // showError('Resource not found');
            // Just return the response so caller can check status
            return response;
        }
        
        return response;
        
    } catch (error) {
        // Handle network errors
        if (error.message === 'Failed to fetch' || error.name === 'TypeError') {
            showError('Network error. Please check your connection.');
            throw new Error('Network error');
        }
        throw error;
    }
}

/**
 * Show error message
 * Displays an error message in a red error box
 * @param {string} message - Error message to display
 */
function showError(message) {
    const errorDiv = document.getElementById('error');
    if (errorDiv) {
        errorDiv.textContent = message;
        errorDiv.classList.add('show');
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            errorDiv.classList.remove('show');
        }, 5000);
    } else {
        // Fallback to console if error div not found
        console.error('Error:', message);
    }
}

/**
 * Show success message
 * Displays a success message in a green success box
 * @param {string} message - Success message to display
 */
function showSuccess(message) {
    const successDiv = document.getElementById('success');
    if (successDiv) {
        successDiv.textContent = message;
        successDiv.classList.add('show');
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            successDiv.classList.remove('show');
        }, 5000);
    } else {
        // Fallback to console if success div not found
        console.log('Success:', message);
    }
}

/**
 * Show warning message
 * Displays a warning message in a yellow warning box
 * @param {string} message - Warning message to display
 */
function showWarning(message) {
    const warningDiv = document.getElementById('warning');
    if (warningDiv) {
        warningDiv.textContent = message;
        warningDiv.classList.add('show');
        
        // Warning messages don't auto-hide by default
        // They can be manually dismissed or cleared by other actions
    } else {
        // Fallback to console if warning div not found
        console.warn('Warning:', message);
    }
}

/**
 * Show loading state
 * Displays a loading indicator in the specified element
 * @param {string} elementId - ID of the element to show loading state
 */
function showLoading(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = '<div class="loading"><p>Loading...</p></div>';
    }
}

/**
 * Format date
 * Formats a date string to a readable format
 * @param {string} dateString - ISO date string
 * @returns {string} - Formatted date string
 */
function formatDate(dateString) {
    if (!dateString) return 'N/A';
    
    try {
        const date = new Date(dateString);
        
        // Check if date is valid
        if (isNaN(date.getTime())) {
            return 'Invalid Date';
        }
        
        // Format: "Jan 15, 2024, 10:30 AM"
        return date.toLocaleDateString('en-IN', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    } catch (error) {
        console.error('Error formatting date:', error);
        return 'Invalid Date';
    }
}

/**
 * Format currency
 * Formats a number as Indian Rupees
 * @param {number|string} amount - Amount to format
 * @returns {string} - Formatted currency string
 */
function formatCurrency(amount) {
    if (amount === null || amount === undefined || amount === '') {
        return '₹0';
    }
    
    try {
        const numAmount = parseFloat(amount);
        
        // Check if amount is valid number
        if (isNaN(numAmount)) {
            return '₹0';
        }
        
        // Format with Indian locale (includes commas)
        return `₹${numAmount.toLocaleString('en-IN', {
            minimumFractionDigits: 0,
            maximumFractionDigits: 2
        })}`;
    } catch (error) {
        console.error('Error formatting currency:', error);
        return '₹0';
    }
}

/**
 * Clear all messages
 * Clears error, success, and warning messages
 */
function clearMessages() {
    const errorDiv = document.getElementById('error');
    const successDiv = document.getElementById('success');
    const warningDiv = document.getElementById('warning');
    
    if (errorDiv) errorDiv.classList.remove('show');
    if (successDiv) successDiv.classList.remove('show');
    if (warningDiv) warningDiv.classList.remove('show');
}

/**
 * Confirm action
 * Shows a confirmation dialog before performing an action
 * @param {string} message - Confirmation message
 * @returns {boolean} - True if user confirms, false otherwise
 */
function confirmAction(message) {
    return confirm(message);
}

/**
 * Prompt for input
 * Shows a prompt dialog to get user input
 * @param {string} message - Prompt message
 * @param {string} defaultValue - Default value for input
 * @returns {string|null} - User input or null if cancelled
 */
function promptInput(message, defaultValue = '') {
    return prompt(message, defaultValue);
}
