/**
 * NGO API Client
 * Handles all API calls for NGO operations
 */

const ngoAPI = {
    baseURL: window.location.origin,

    /**
     * Get authorization header with token
     */
    getAuthHeader() {
        const token = localStorage.getItem('ngo_access_token');
        return token ? { 'Authorization': `Bearer ${token}` } : {};
    },

    /**
     * Handle API errors
     */
    handleError(error) {
        if (error.status === 401) {
            // Unauthorized - redirect to login
            localStorage.removeItem('ngo_access_token');
            localStorage.removeItem('ngo_refresh_token');
            localStorage.removeItem('ngo_user_id');
            localStorage.removeItem('ngo_session_id');
            window.location.href = '/ngo-portal/login';
        }
        throw error;
    },

    /**
     * Register a new NGO
     */
    async register(ngoData, password) {
        try {
            const response = await fetch(`${this.baseURL}/ngo/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    ...ngoData,
                    password: password
                })
            });

            if (!response.ok) {
                let errorMessage = 'Registration failed';
                try {
                    const error = await response.json();
                    // Handle different error formats
                    if (typeof error.detail === 'string') {
                        errorMessage = error.detail;
                    } else if (error.detail && Array.isArray(error.detail)) {
                        // Validation errors from FastAPI
                        errorMessage = error.detail.map(e => `${e.loc.join('.')}: ${e.msg}`).join(', ');
                    } else if (error.message) {
                        errorMessage = error.message;
                    }
                } catch (e) {
                    // If response is not JSON, use status text
                    errorMessage = `Registration failed: ${response.statusText}`;
                }
                throw new Error(errorMessage);
            }

            return await response.json();
        } catch (error) {
            // If it's already an Error object, rethrow it
            if (error instanceof Error) {
                throw error;
            }
            // Otherwise, create a new Error with a message
            throw new Error(error.message || 'Network error occurred');
        }
    },

    /**
     * Login NGO
     */
    async login(phone_number, password) {
        try {
            const response = await fetch(`${this.baseURL}/auth/ngo/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ phone_number, password })
            });

            if (!response.ok) {
                let errorMessage = 'Login failed';
                try {
                    const error = await response.json();
                    if (typeof error.detail === 'string') {
                        errorMessage = error.detail;
                    } else if (error.detail && Array.isArray(error.detail)) {
                        errorMessage = error.detail.map(e => `${e.loc.join('.')}: ${e.msg}`).join(', ');
                    } else if (error.message) {
                        errorMessage = error.message;
                    }
                } catch (e) {
                    // If response is not JSON (e.g., server error with traceback)
                    console.error('Server error - could not parse JSON');
                    errorMessage = `Server error (${response.status}). Please check server logs.`;
                }
                throw new Error(errorMessage);
            }

            return await response.json();
        } catch (error) {
            if (error instanceof Error) {
                throw error;
            }
            throw new Error(error.message || 'Network error occurred');
        }
    },

    /**
     * Logout NGO
     */
    async logout() {
        const session_id = localStorage.getItem('ngo_session_id');
        
        try {
            await fetch(`${this.baseURL}/auth/logout`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    ...this.getAuthHeader()
                },
                body: JSON.stringify({ session_id })
            });
        } catch (error) {
            console.error('Logout error:', error);
        }

        // Clear local storage
        localStorage.removeItem('ngo_access_token');
        localStorage.removeItem('ngo_refresh_token');
        localStorage.removeItem('ngo_user_id');
        localStorage.removeItem('ngo_session_id');
        
        window.location.href = '/ngo-portal/login';
    },

    /**
     * Get current NGO profile
     */
    async getProfile() {
        const response = await fetch(`${this.baseURL}/ngo/me`, {
            headers: this.getAuthHeader()
        });

        if (!response.ok) {
            return this.handleError({ status: response.status });
        }

        return await response.json();
    },

    /**
     * Update NGO profile
     */
    async updateProfile(updateData) {
        const response = await fetch(`${this.baseURL}/ngo/me`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                ...this.getAuthHeader()
            },
            body: JSON.stringify(updateData)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Update failed');
        }

        return await response.json();
    },

    /**
     * Get NGO analytics
     */
    async getAnalytics(startDate, endDate) {
        const params = new URLSearchParams();
        if (startDate) params.append('start_date', startDate);
        if (endDate) params.append('end_date', endDate);

        const response = await fetch(`${this.baseURL}/api/analytics/ngo?${params}`, {
            headers: this.getAuthHeader()
        });

        if (!response.ok) {
            return this.handleError({ status: response.status });
        }

        return await response.json();
    },

    /**
     * Get campaigns
     */
    async getCampaigns(status = null) {
        const params = new URLSearchParams();
        if (status) params.append('status', status);

        const response = await fetch(`${this.baseURL}/api/campaigns?${params}`, {
            headers: this.getAuthHeader()
        });

        if (!response.ok) {
            return this.handleError({ status: response.status });
        }

        return await response.json();
    },

    /**
     * Create campaign
     */
    async createCampaign(campaignData) {
        const response = await fetch(`${this.baseURL}/api/campaigns`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...this.getAuthHeader()
            },
            body: JSON.stringify(campaignData)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Campaign creation failed');
        }

        return await response.json();
    },

    /**
     * Update campaign
     */
    async updateCampaign(campaignId, updateData) {
        const response = await fetch(`${this.baseURL}/api/campaigns/${campaignId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                ...this.getAuthHeader()
            },
            body: JSON.stringify(updateData)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Campaign update failed');
        }

        return await response.json();
    },

    /**
     * Upload document
     */
    async uploadDocument(file, documentType) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('document_type', documentType);

        const response = await fetch(`${this.baseURL}/ngo/me/documents/upload`, {
            method: 'POST',
            headers: this.getAuthHeader(),
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Document upload failed');
        }

        return await response.json();
    },

    /**
     * Get donations for NGO
     */
    async getDonations(limit = 10, offset = 0) {
        const params = new URLSearchParams({ limit, offset });

        const response = await fetch(`${this.baseURL}/api/donations/ngo?${params}`, {
            headers: this.getAuthHeader()
        });

        if (!response.ok) {
            return this.handleError({ status: response.status });
        }

        return await response.json();
    },

    /**
     * Get API keys
     */
    async getAPIKeys() {
        const response = await fetch(`${this.baseURL}/api/integration/keys`, {
            headers: this.getAuthHeader()
        });

        if (!response.ok) {
            return this.handleError({ status: response.status });
        }

        return await response.json();
    },

    /**
     * Create API key
     */
    async createAPIKey(name, permissions) {
        const response = await fetch(`${this.baseURL}/api/integration/keys`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...this.getAuthHeader()
            },
            body: JSON.stringify({ name, permissions })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'API key creation failed');
        }

        return await response.json();
    },

    /**
     * Get webhooks
     */
    async getWebhooks() {
        const response = await fetch(`${this.baseURL}/api/integration/webhooks`, {
            headers: this.getAuthHeader()
        });

        if (!response.ok) {
            return this.handleError({ status: response.status });
        }

        return await response.json();
    },

    /**
     * Create webhook
     */
    async createWebhook(url, events, secret) {
        const response = await fetch(`${this.baseURL}/api/integration/webhooks`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...this.getAuthHeader()
            },
            body: JSON.stringify({ url, events, secret })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Webhook creation failed');
        }

        return await response.json();
    },

    /**
     * Get dasha tags for NGO
     */
    async getDashaTags(ngoId) {
        const response = await fetch(`${this.baseURL}/api/ngos/${ngoId}/dasha-tags`, {
            headers: this.getAuthHeader()
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to fetch dasha tags');
        }

        return await response.json();
    },

    /**
     * Add dasha tag to NGO
     */
    async addDashaTag(ngoId, data) {
        const response = await fetch(`${this.baseURL}/api/ngos/${ngoId}/dasha-tags`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...this.getAuthHeader()
            },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to add dasha tag');
        }

        return await response.json();
    },

    /**
     * Remove dasha tag from NGO
     */
    async removeDashaTag(ngoId, tagId) {
        const response = await fetch(`${this.baseURL}/api/ngos/${ngoId}/dasha-tags/${tagId}`, {
            method: 'DELETE',
            headers: this.getAuthHeader()
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to remove dasha tag');
        }

        return await response.json();
    },

    /**
     * Get current NGO info (alias for getProfile)
     */
    async getCurrentNGO() {
        return await this.getProfile();
    }
};

// Check authentication on protected pages
function checkNGOAuth() {
    const token = localStorage.getItem('ngo_access_token');
    const protectedPages = ['/ngo-portal/dashboard', '/ngo-portal/campaigns', '/ngo-portal/analytics', '/ngo-portal/documents', '/ngo-portal/profile', '/ngo-portal/api-keys'];
    
    if (!token && protectedPages.some(page => window.location.pathname.startsWith(page))) {
        window.location.href = '/ngo-portal/login';
    }
}

// Run auth check on page load
document.addEventListener('DOMContentLoaded', checkNGOAuth);
