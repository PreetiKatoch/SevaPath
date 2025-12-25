// API Client for NGO Donation Platform

const API_BASE_URL = window.location.origin;

class APIClient {
    constructor() {
        this.token = localStorage.getItem('auth_token');
    }

    setToken(token) {
        this.token = token;
        if (token) {
            localStorage.setItem('auth_token', token);
        } else {
            localStorage.removeItem('auth_token');
        }
    }

    getHeaders() {
        const headers = {
            'Content-Type': 'application/json',
        };
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }
        return headers;
    }

    async request(endpoint, options = {}) {
        const url = `${API_BASE_URL}${endpoint}`;
        const config = {
            ...options,
            headers: {
                ...this.getHeaders(),
                ...options.headers,
            },
        };

        try {
            const response = await fetch(url, config);
            
            // Try to parse JSON response
            let data;
            try {
                data = await response.json();
            } catch (jsonError) {
                // If JSON parsing fails, use status text
                if (!response.ok) {
                    throw new Error(`Request failed: ${response.status} ${response.statusText}`);
                }
                throw new Error('Invalid JSON response from server');
            }

            if (!response.ok) {
                // Extract error message from various possible formats
                const errorMessage = data.detail || data.message || data.error || 'Request failed';
                throw new Error(errorMessage);
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    // Auth endpoints
    async register(data) {
        return this.request('/donors/register', {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    async login(phoneNumber, password) {
        const data = {
            phone_number: phoneNumber,
            password: password
        };

        const response = await fetch(`${API_BASE_URL}/auth/donor/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });

        const result = await response.json();
        if (!response.ok) {
            throw new Error(result.detail || 'Login failed');
        }

        this.setToken(result.access_token);
        
        // Fetch and save user info
        try {
            const userInfo = await this.getCurrentUser();
            if (typeof saveUserInfo === 'function') {
                saveUserInfo({
                    name: userInfo.name,
                    role: result.role || 'DONOR'
                });
            }
        } catch (e) {
            console.error('Failed to fetch user info:', e);
        }
        
        return result;
    }

    async logout() {
        this.setToken(null);
        if (typeof clearUserInfo === 'function') {
            clearUserInfo();
        }
    }

    async getCurrentUser() {
        return this.request('/donors/me');
    }

    // NGO endpoints
    async searchNGOs(params = {}) {
        // Handle array parameters (causes) properly
        const queryParams = new URLSearchParams();
        
        for (const [key, value] of Object.entries(params)) {
            if (Array.isArray(value)) {
                // Add array items as multiple parameters with same key
                value.forEach(item => queryParams.append(key, item));
            } else if (value !== null && value !== undefined && value !== '') {
                queryParams.append(key, value);
            }
        }
        
        const queryString = queryParams.toString();
        return this.request(`/search/ngos?${queryString}`);
    }

    async getNGO(ngoId) {
        return this.request(`/ngo/${ngoId}`);
    }

    async getNGORating(ngoId) {
        return this.request(`/api/ratings/ngo/${ngoId}`);
    }

    // Fraud detection endpoints
    async verifyQRCode(qrData) {
        return this.request('/fraud/verify-qr', {
            method: 'POST',
            body: JSON.stringify({ qr_data: qrData }),
        });
    }

    async verifyVPA(vpa) {
        return this.request('/fraud/verify-vpa', {
            method: 'POST',
            body: JSON.stringify({ vpa }),
        });
    }

    // Donation endpoints
    async createDonation(data) {
        return this.request('/api/donations/one-time', {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    async getDonations(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const response = await this.request(`/api/donations?${queryString}`);
        // Handle both response formats
        return response.donations || response;
    }

    async getDonation(donationId) {
        return this.request(`/api/donations/${donationId}`);
    }

    // Scheduled donation endpoints
    async createScheduledDonation(data) {
        return this.request('/api/donations/scheduled', {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    async getScheduledDonations() {
        return this.request('/api/donations/scheduled');
    }

    async cancelScheduledDonation(scheduledId) {
        return this.request(`/api/donations/scheduled/${scheduledId}`, {
            method: 'DELETE',
        });
    }

    // Recurring donation endpoints
    async createRecurringDonation(data) {
        return this.request('/api/donations/recurring', {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    async getRecurringDonations() {
        return this.request('/api/donations/recurring');
    }

    async updateRecurringDonation(recurringId, data) {
        return this.request(`/api/donations/recurring/${recurringId}`, {
            method: 'PUT',
            body: JSON.stringify(data),
        });
    }

    async cancelRecurringDonation(recurringId) {
        return this.request(`/api/donations/recurring/${recurringId}`, {
            method: 'DELETE',
        });
    }

    // Calendar conversion endpoints
    async convertHinduToGregorian(month, day) {
        return this.request('/api/calendar/hindu-to-gregorian', {
            method: 'POST',
            body: JSON.stringify({ month, day }),
        });
    }

    async convertGregorianToHindu(date) {
        return this.request('/api/calendar/gregorian-to-hindu', {
            method: 'POST',
            body: JSON.stringify({ date }),
        });
    }

    // Payment endpoints
    async initiatePayment(donationId) {
        return this.request(`/api/payments/initiate/${donationId}`, {
            method: 'POST',
        });
    }

    // Receipt endpoints
    async getReceipts(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const response = await this.request(`/api/receipts?${queryString}`);
        // Handle both response formats - API returns array directly
        return Array.isArray(response) ? { receipts: response } : response;
    }

    async downloadReceipt(receiptId) {
        const url = `${API_BASE_URL}/api/receipts/${receiptId}/download`;
        const response = await fetch(url, {
            headers: this.getHeaders(),
        });

        if (!response.ok) {
            throw new Error('Failed to download receipt');
        }

        const blob = await response.blob();
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = downloadUrl;
        a.download = `receipt_${receiptId}.pdf`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(downloadUrl);
        document.body.removeChild(a);
    }

    async bulkDownloadReceipts(receiptIds) {
        const url = `${API_BASE_URL}/api/receipts/bulk-download`;
        const response = await fetch(url, {
            method: 'POST',
            headers: this.getHeaders(),
            body: JSON.stringify({ receipt_ids: receiptIds }),
        });

        if (!response.ok) {
            throw new Error('Failed to download receipts');
        }

        const blob = await response.blob();
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = downloadUrl;
        a.download = 'receipts.zip';
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(downloadUrl);
        document.body.removeChild(a);
    }

    // Donor endpoints
    async updatePrivacySettings(settings) {
        return this.request('/donors/me/privacy', {
            method: 'PUT',
            body: JSON.stringify(settings),
        });
    }

    async getPrivacySettings() {
        return this.request('/donors/me/privacy');
    }

    // Birth details and Vedic astrology endpoints
    async updateBirthDetails(data) {
        return this.request('/api/donors/me/birth-details', {
            method: 'PUT',
            body: JSON.stringify(data),
        });
    }

    async getBirthDetails() {
        return this.request('/api/donors/me/birth-details');
    }

    async getDasha() {
        return this.request('/api/donors/me/dasha');
    }

    async getRecommendations() {
        return this.request('/api/dasha/recommendations');
    }

    async refreshRecommendations() {
        return this.request('/api/dasha/recommendations/refresh', {
            method: 'POST',
        });
    }

    async getAllPlanets() {
        return this.request('/api/dasha/planets');
    }

    async getPlanetRemedies(planet) {
        return this.request(`/api/dasha/planets/${planet}/remedies`);
    }

    // Dispute endpoints
    async createDispute(data) {
        return this.request('/disputes', {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    async getDisputes() {
        return this.request('/disputes');
    }

    async getDispute(disputeId) {
        return this.request(`/disputes/${disputeId}`);
    }
}

// Create global API client instance
const api = new APIClient();
