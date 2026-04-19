// Donor detail page logic

let currentDonor = null;
let donorId = null;

// Display admin username
document.addEventListener('DOMContentLoaded', () => {
    const username = localStorage.getItem('admin_username');
    if (username) {
        document.getElementById('adminUsername').textContent = username;
    }
    
    // Get donor ID from URL
    const urlParams = new URLSearchParams(window.location.search);
    donorId = urlParams.get('id');
    
    if (!donorId) {
        showError('No donor ID provided');
        setTimeout(() => window.location.href = 'donors.html', 2000);
        return;
    }
    
    fetchDonorDetails();
});

// Fetch donor details
async function fetchDonorDetails() {
    showLoading('donorDetails');
    
    try {
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/donors/${donorId}`
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch donor details');
        }
        
        currentDonor = data;
        displayDonorDetails(data);
        
    } catch (error) {
        document.getElementById('donorDetails').innerHTML = 
            `<p class="error">Error loading donor details: ${error.message}</p>`;
    }
}

// Display donor details
function displayDonorDetails(donor) {
    const detailsHtml = `
        <div class="card">
            <div class="card-header">
                <h2>Basic Information</h2>
                <button onclick="openEditModal()" class="btn-primary">Edit Donor</button>
            </div>
            <div class="info-grid">
                <div class="info-item">
                    <label>Name:</label>
                    <span>${escapeHtml(donor.name)}</span>
                </div>
                <div class="info-item">
                    <label>Email:</label>
                    <span>${escapeHtml(donor.email || 'N/A')}</span>
                </div>
                <div class="info-item">
                    <label>Phone Number:</label>
                    <span>${escapeHtml(donor.phone_number || 'N/A')}</span>
                </div>
                <div class="info-item">
                    <label>Address:</label>
                    <span>${escapeHtml(donor.address || 'N/A')}</span>
                </div>
                <div class="info-item">
                    <label>Status:</label>
                    <span class="badge ${donor.is_active ? 'badge-success' : 'badge-danger'}">
                        ${donor.is_active ? 'Active' : 'Inactive'}
                    </span>
                </div>
                <div class="info-item">
                    <label>Verified:</label>
                    <span class="badge ${donor.is_verified ? 'badge-success' : 'badge-warning'}">
                        ${donor.is_verified ? 'Yes' : 'No'}
                    </span>
                </div>
                <div class="info-item">
                    <label>KYC Status:</label>
                    <span class="badge ${getKycStatusClass(donor.kyc_status)}">
                        ${formatKycStatus(donor.kyc_status)}
                    </span>
                </div>
                <div class="info-item">
                    <label>Created:</label>
                    <span>${formatDate(donor.created_at)}</span>
                </div>
            </div>
        </div>
        
        <div class="card">
            <h2>Birth Details</h2>
            <div class="info-grid">
                <div class="info-item">
                    <label>Date of Birth:</label>
                    <span>${donor.date_of_birth ? formatDateOnly(donor.date_of_birth) : 'N/A'}</span>
                </div>
                <div class="info-item">
                    <label>Time of Birth:</label>
                    <span>${escapeHtml(donor.time_of_birth || 'N/A')}</span>
                </div>
                <div class="info-item">
                    <label>Place of Birth:</label>
                    <span>${escapeHtml(donor.place_of_birth || 'N/A')}</span>
                </div>
            </div>
        </div>
        
        <div class="card">
            <h2>Current Dasha Periods</h2>
            <div class="info-grid">
                <div class="info-item">
                    <label>Mahadasha:</label>
                    <span>${escapeHtml(donor.current_mahadasha || 'N/A')}</span>
                </div>
                <div class="info-item">
                    <label>Antardasha:</label>
                    <span>${escapeHtml(donor.current_antardasha || 'N/A')}</span>
                </div>
                <div class="info-item">
                    <label>Dasha Source:</label>
                    <span class="badge ${getDashaSourceClass(donor.dasha_source)}">
                        ${formatDashaSource(donor.dasha_source)}
                    </span>
                </div>
            </div>
        </div>
        
        <div class="card">
            <h2>Donation History</h2>
            <div id="donationHistory">
                <p>Loading donation history...</p>
            </div>
        </div>
    `;
    
    document.getElementById('donorDetails').innerHTML = detailsHtml;
    
    // Fetch donation history
    fetchDonationHistory();
}

// Fetch donation history
async function fetchDonationHistory() {
    try {
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/donors/${donorId}/donations`
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch donation history');
        }
        
        displayDonationHistory(data.donations || data);
        
    } catch (error) {
        document.getElementById('donationHistory').innerHTML = 
            `<p class="error">Error loading donation history: ${error.message}</p>`;
    }
}

// Display donation history
function displayDonationHistory(donations) {
    if (!donations || donations.length === 0) {
        document.getElementById('donationHistory').innerHTML = 
            '<p>No donations found for this donor.</p>';
        return;
    }
    
    const tableHtml = `
        <table>
            <thead>
                <tr>
                    <th>Date</th>
                    <th>Amount</th>
                    <th>NGO</th>
                    <th>Remedy</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                ${donations.map(donation => `
                    <tr>
                        <td>${formatDate(donation.created_at)}</td>
                        <td>${formatCurrency(donation.amount_inr)}</td>
                        <td>${escapeHtml(donation.ngo_name || 'N/A')}</td>
                        <td>${escapeHtml(donation.remedy_item || 'N/A')}</td>
                        <td>
                            <span class="badge ${getDonationStatusClass(donation.status)}">
                                ${formatDonationStatus(donation.status)}
                            </span>
                        </td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
    
    document.getElementById('donationHistory').innerHTML = tableHtml;
}

// Open edit modal
function openEditModal() {
    if (!currentDonor) return;
    
    document.getElementById('editName').value = currentDonor.name || '';
    document.getElementById('editEmail').value = currentDonor.email || '';
    document.getElementById('editPhone').value = currentDonor.phone_number || '';
    document.getElementById('editAddress').value = currentDonor.address || '';
    document.getElementById('editPlaceOfBirth').value = currentDonor.place_of_birth || '';
    document.getElementById('editDateOfBirth').value = currentDonor.date_of_birth || '';
    document.getElementById('editTimeOfBirth').value = currentDonor.time_of_birth || '';
    document.getElementById('editMahadasha').value = currentDonor.current_mahadasha || '';
    document.getElementById('editAntardasha').value = currentDonor.current_antardasha || '';
    document.getElementById('editDashaSource').value = currentDonor.dasha_source || 'calculated';
    
    document.getElementById('editModal').style.display = 'block';
}

// Close edit modal
function closeEditModal() {
    document.getElementById('editModal').style.display = 'none';
}

// Update donor
async function updateDonor(event) {
    event.preventDefault();
    
    const updatedData = {
        name: document.getElementById('editName').value.trim(),
        email: document.getElementById('editEmail').value.trim() || null,
        phone_number: document.getElementById('editPhone').value.trim() || null,
        address: document.getElementById('editAddress').value.trim() || null,
        place_of_birth: document.getElementById('editPlaceOfBirth').value.trim() || null,
        date_of_birth: document.getElementById('editDateOfBirth').value || null,
        time_of_birth: document.getElementById('editTimeOfBirth').value || null,
        current_mahadasha: document.getElementById('editMahadasha').value.trim() || null,
        current_antardasha: document.getElementById('editAntardasha').value.trim() || null,
        dasha_source: document.getElementById('editDashaSource').value
    };
    
    try {
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/donors/${donorId}`,
            {
                method: 'PUT',
                body: JSON.stringify(updatedData)
            }
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to update donor');
        }
        
        showSuccess('Donor updated successfully');
        closeEditModal();
        fetchDonorDetails();
        
    } catch (error) {
        showError(error.message);
    }
}

// Format date only (no time)
function formatDateOnly(dateString) {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

// Format dasha source
function formatDashaSource(source) {
    if (!source) return 'N/A';
    return source === 'calculated' ? 'Calculated' : 'Manual Override';
}

// Get dasha source badge class
function getDashaSourceClass(source) {
    if (!source) return 'badge-secondary';
    return source === 'calculated' ? 'badge-info' : 'badge-warning';
}

// Format KYC status
function formatKycStatus(status) {
    if (!status) return 'N/A';
    return status.charAt(0).toUpperCase() + status.slice(1);
}

// Get KYC status badge class
function getKycStatusClass(status) {
    switch (status) {
        case 'verified': return 'badge-success';
        case 'pending': return 'badge-warning';
        case 'rejected': return 'badge-danger';
        case 'expired': return 'badge-secondary';
        default: return 'badge-secondary';
    }
}

// Format donation status
function formatDonationStatus(status) {
    if (!status) return 'N/A';
    return status.charAt(0).toUpperCase() + status.slice(1).replace('_', ' ');
}

// Get donation status badge class
function getDonationStatusClass(status) {
    switch (status) {
        case 'completed': return 'badge-success';
        case 'pending': return 'badge-warning';
        case 'failed': return 'badge-danger';
        case 'refunded': return 'badge-secondary';
        default: return 'badge-secondary';
    }
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('editModal');
    if (event.target === modal) {
        closeEditModal();
    }
}
