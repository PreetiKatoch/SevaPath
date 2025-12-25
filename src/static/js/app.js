// Main application logic

// Check authentication status
function isAuthenticated() {
    return !!localStorage.getItem('auth_token');
}

// Get user info from localStorage
function getUserInfo() {
    const userInfo = localStorage.getItem('user_info');
    return userInfo ? JSON.parse(userInfo) : null;
}

// Save user info to localStorage
function saveUserInfo(userInfo) {
    localStorage.setItem('user_info', JSON.stringify(userInfo));
}

// Clear user info from localStorage
function clearUserInfo() {
    localStorage.removeItem('user_info');
}

// Update user display in header
async function updateUserDisplay() {
    const userDisplayElement = document.getElementById('user-display');
    if (!userDisplayElement) return;
    
    if (!isAuthenticated()) {
        userDisplayElement.innerHTML = '';
        return;
    }
    
    try {
        // Try to get user info from localStorage first
        let userInfo = getUserInfo();
        
        // If not in localStorage, fetch from API
        if (!userInfo) {
            const userData = await api.getCurrentUser();
            userInfo = {
                name: userData.name,
                role: userData.role || 'DONOR'
            };
            saveUserInfo(userInfo);
        }
        
        // Display user name in green with role
        const roleLabel = userInfo.role === 'NGO' ? 'NGO' : 'Donor';
        userDisplayElement.innerHTML = `
            <span style="color: #10b981; font-weight: 600; margin-right: 1rem;">
                ${userInfo.name} (${roleLabel})
            </span>
        `;
    } catch (error) {
        console.error('Failed to load user info:', error);
    }
}

// Show/hide elements based on auth status
function updateAuthUI() {
    const authLinks = document.querySelectorAll('.auth-required');
    const guestLinks = document.querySelectorAll('.guest-only');
    
    if (isAuthenticated()) {
        authLinks.forEach(el => el.classList.remove('hidden'));
        guestLinks.forEach(el => el.classList.add('hidden'));
        updateUserDisplay();
    } else {
        authLinks.forEach(el => el.classList.add('hidden'));
        guestLinks.forEach(el => el.classList.remove('hidden'));
        const userDisplayElement = document.getElementById('user-display');
        if (userDisplayElement) {
            userDisplayElement.innerHTML = '';
        }
    }
}

// Show alert message
function showAlert(message, type = 'success') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.textContent = message;
    
    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        
        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }
}

// Show loading state
function showLoading(element) {
    const originalContent = element.innerHTML;
    element.innerHTML = '<span class="loading"></span>';
    element.disabled = true;
    
    return () => {
        element.innerHTML = originalContent;
        element.disabled = false;
    };
}

// Format currency
function formatCurrency(amount, currency = 'INR') {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: currency,
    }).format(amount);
}

// Format date
function formatDate(dateString) {
    return new Date(dateString).toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
    });
}

// Get rating badge class
function getRatingBadgeClass(rating) {
    if (rating >= 4.5) return 'rating-excellent';
    if (rating >= 3.5) return 'rating-good';
    if (rating >= 2.5) return 'rating-fair';
    return 'rating-poor';
}

// Get rating label
function getRatingLabel(rating) {
    if (rating >= 4.5) return 'Excellent';
    if (rating >= 3.5) return 'Good';
    if (rating >= 2.5) return 'Fair';
    return 'Poor';
}

// Modal management
class Modal {
    constructor(modalId) {
        this.modal = document.getElementById(modalId);
        this.closeBtn = this.modal?.querySelector('.modal-close');
        
        if (this.closeBtn) {
            this.closeBtn.addEventListener('click', () => this.close());
        }
        
        if (this.modal) {
            this.modal.addEventListener('click', (e) => {
                if (e.target === this.modal) {
                    this.close();
                }
            });
        }
    }
    
    open() {
        if (this.modal) {
            this.modal.classList.add('active');
        }
    }
    
    close() {
        if (this.modal) {
            this.modal.classList.remove('active');
        }
    }
}

// QR Code Scanner (simplified - would need a library like html5-qrcode in production)
class QRScanner {
    constructor(videoElementId, resultCallback) {
        this.video = document.getElementById(videoElementId);
        this.resultCallback = resultCallback;
        this.stream = null;
    }
    
    async start() {
        try {
            this.stream = await navigator.mediaDevices.getUserMedia({ 
                video: { facingMode: 'environment' } 
            });
            if (this.video) {
                this.video.srcObject = this.stream;
                this.video.play();
            }
        } catch (error) {
            console.error('Error accessing camera:', error);
            showAlert('Unable to access camera. Please check permissions.', 'error');
        }
    }
    
    stop() {
        if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
            this.stream = null;
        }
        if (this.video) {
            this.video.srcObject = null;
        }
    }
    
    // In production, this would use a QR code detection library
    // For now, we'll provide a manual input fallback
    manualInput() {
        const qrData = prompt('Enter QR code data:');
        if (qrData && this.resultCallback) {
            this.resultCallback(qrData);
        }
    }
}

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    updateAuthUI();
    
    // Handle logout
    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            await api.logout();
            showAlert('Logged out successfully');
            window.location.href = '/';
        });
    }
});
