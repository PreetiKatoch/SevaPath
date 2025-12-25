/**
 * Error handling utilities for displaying user-friendly error messages
 * 
 * Requirements: 11.6
 */

class ErrorHandler {
    /**
     * Display an error message to the user
     * @param {string|Object} error - Error message or error object
     * @param {string} containerId - ID of container element to display error in
     */
    static displayError(error, containerId = 'error-container') {
        const container = document.getElementById(containerId);
        if (!container) {
            console.error('Error container not found:', containerId);
            alert(ErrorHandler.formatErrorMessage(error));
            return;
        }

        const message = ErrorHandler.formatErrorMessage(error);
        const field = ErrorHandler.getErrorField(error);

        container.innerHTML = `
            <div class="alert alert-danger alert-dismissible fade show" role="alert">
                <strong>Error:</strong> ${message}
                ${field ? `<br><small>Field: ${field}</small>` : ''}
                <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
            </div>
        `;
        
        // Scroll to error
        container.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    /**
     * Display a success message to the user
     * @param {string} message - Success message
     * @param {string} containerId - ID of container element to display message in
     */
    static displaySuccess(message, containerId = 'error-container') {
        const container = document.getElementById(containerId);
        if (!container) {
            console.log('Success:', message);
            return;
        }

        container.innerHTML = `
            <div class="alert alert-success alert-dismissible fade show" role="alert">
                <strong>Success:</strong> ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
            </div>
        `;
    }

    /**
     * Clear all error messages
     * @param {string} containerId - ID of container element
     */
    static clearErrors(containerId = 'error-container') {
        const container = document.getElementById(containerId);
        if (container) {
            container.innerHTML = '';
        }
    }

    /**
     * Format error message from various error formats
     * @param {string|Object} error - Error to format
     * @returns {string} Formatted error message
     */
    static formatErrorMessage(error) {
        // String error
        if (typeof error === 'string') {
            return error;
        }

        // Error object with detail
        if (error && error.detail) {
            // Detail is an object with message
            if (typeof error.detail === 'object' && error.detail.message) {
                return error.detail.message;
            }
            // Detail is a string
            if (typeof error.detail === 'string') {
                return error.detail;
            }
        }

        // Error object with message
        if (error && error.message) {
            return error.message;
        }

        // Validation errors (Pydantic)
        if (error && Array.isArray(error.detail)) {
            return error.detail.map(err => {
                const field = err.loc ? err.loc.join('.') : 'unknown';
                return `${field}: ${err.msg}`;
            }).join('; ');
        }

        // Default
        return 'An unexpected error occurred. Please try again.';
    }

    /**
     * Get error field from error object
     * @param {Object} error - Error object
     * @returns {string|null} Field name or null
     */
    static getErrorField(error) {
        if (error && error.detail && typeof error.detail === 'object' && error.detail.field) {
            return error.detail.field;
        }
        return null;
    }

    /**
     * Handle API errors from fetch responses
     * @param {Response} response - Fetch response object
     * @returns {Promise<never>} Throws formatted error
     */
    static async handleApiError(response) {
        let errorData;
        try {
            errorData = await response.json();
        } catch (e) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        throw errorData;
    }

    /**
     * Display validation errors on form fields
     * @param {Object} errors - Validation errors object
     * @param {string} formId - ID of form element
     */
    static displayFieldErrors(errors, formId) {
        // Clear existing errors
        const form = document.getElementById(formId);
        if (!form) return;

        const errorElements = form.querySelectorAll('.field-error');
        errorElements.forEach(el => el.remove());

        // Display new errors
        Object.keys(errors).forEach(fieldName => {
            const field = form.querySelector(`[name="${fieldName}"]`);
            if (field) {
                const errorDiv = document.createElement('div');
                errorDiv.className = 'field-error text-danger small mt-1';
                errorDiv.textContent = errors[fieldName];
                field.parentElement.appendChild(errorDiv);
                field.classList.add('is-invalid');
            }
        });
    }

    /**
     * Get user-friendly error message for specific error codes
     * @param {string} errorCode - Error code
     * @returns {string} User-friendly message
     */
    static getUserFriendlyMessage(errorCode) {
        const messages = {
            'VALIDATION_ERROR': 'Please check your input and try again.',
            'PAYMENT_ERROR': 'Payment processing failed. Please try again or use a different payment method.',
            'CALENDAR_ERROR': 'Unable to process the selected date. Please try a different date.',
            'NOT_FOUND': 'The requested resource was not found.',
            'UNAUTHORIZED': 'You do not have permission to perform this action.',
            'INTERNAL_ERROR': 'An unexpected error occurred. Please try again later.'
        };

        return messages[errorCode] || 'An error occurred. Please try again.';
    }

    /**
     * Wrap an async function with error handling
     * @param {Function} fn - Async function to wrap
     * @param {string} containerId - Error container ID
     * @returns {Function} Wrapped function
     */
    static wrapWithErrorHandling(fn, containerId = 'error-container') {
        return async function(...args) {
            try {
                ErrorHandler.clearErrors(containerId);
                return await fn.apply(this, args);
            } catch (error) {
                console.error('Error:', error);
                ErrorHandler.displayError(error, containerId);
                throw error;
            }
        };
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ErrorHandler;
}
