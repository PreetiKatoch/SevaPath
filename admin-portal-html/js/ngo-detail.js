// NGO Detail Page JavaScript

let currentNGO = null;
let ngoId = null;

// Initialize page
document.addEventListener('DOMContentLoaded', async () => {
    // Display admin username
    const username = localStorage.getItem('admin_username');
    if (username) {
        document.getElementById('adminUsername').textContent = username;
    }
    
    // Get NGO ID from URL
    const urlParams = new URLSearchParams(window.location.search);
    ngoId = urlParams.get('id');
    
    if (!ngoId) {
        showError('No NGO ID provided');
        setTimeout(() => window.location.href = 'ngos.html', 2000);
        return;
    }
    
    // Load NGO details
    await fetchNGODetails();
    
    // Load remedy mappings
    await fetchRemedyMappings();
    
    // Load remedies for mapping dropdown
    await loadRemedies();
});

// Fetch NGO details
async function fetchNGODetails() {
    try {
        document.getElementById('loading').style.display = 'block';
        document.getElementById('ngoDetails').style.display = 'none';
        
        const response = await fetchWithAuth(`${API_BASE_URL}/api/admin/ngos/${ngoId}`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch NGO details');
        }
        
        currentNGO = data;
        displayNGODetails(data);
        
        document.getElementById('loading').style.display = 'none';
        document.getElementById('ngoDetails').style.display = 'block';
        
    } catch (error) {
        document.getElementById('loading').style.display = 'none';
        showError(error.message);
    }
}

// Display NGO details
function displayNGODetails(ngo) {
    // Basic Information
    document.getElementById('ngoName').textContent = ngo.name;
    document.getElementById('ngoRegNumber').textContent = ngo.registration_number;
    document.getElementById('ngoPan').textContent = ngo.pan || 'N/A';
    
    // Status badge
    const statusClass = ngo.status === 'approved' ? 'status-approved' : 
                       ngo.status === 'rejected' ? 'status-rejected' : 
                       'status-pending';
    document.getElementById('ngoStatus').innerHTML = 
        `<span class="badge ${statusClass}">${ngo.status}</span>`;
    
    // KYC Status badge
    const kycClass = ngo.kyc_status === 'verified' ? 'status-approved' :
                    ngo.kyc_status === 'rejected' ? 'status-rejected' :
                    ngo.kyc_status === 'expired' ? 'status-expired' :
                    'status-pending';
    document.getElementById('ngoKycStatus').innerHTML = 
        `<span class="badge ${kycClass}">${ngo.kyc_status || 'N/A'}</span>`;
    
    document.getElementById('ngoRating').textContent = 
        ngo.rating_overall ? `${ngo.rating_overall}/5` : 'Not rated';
    document.getElementById('ngoDescription').textContent = ngo.description || 'No description provided';
    
    // Contact Information
    document.getElementById('ngoEmail').textContent = ngo.email || 'N/A';
    document.getElementById('ngoPhone').textContent = ngo.phone_number;
    document.getElementById('ngoWebsite').innerHTML = ngo.website 
        ? `<a href="${ngo.website}" target="_blank">${ngo.website}</a>` 
        : 'N/A';
    document.getElementById('ngoAddress').textContent = ngo.address || 'N/A';
    document.getElementById('ngoCity').textContent = ngo.city;
    document.getElementById('ngoState').textContent = ngo.state;
    
    // Causes
    const causesDiv = document.getElementById('ngoCauses');
    if (ngo.causes && ngo.causes.length > 0) {
        causesDiv.innerHTML = ngo.causes.map(cause => 
            `<span class="badge badge-info">${escapeHtml(cause)}</span>`
        ).join(' ');
    } else {
        causesDiv.innerHTML = '<p>No causes assigned</p>';
    }
    
    // Show/hide action buttons based on status
    if (ngo.status === 'pending') {
        document.getElementById('approveBtn').style.display = 'inline-block';
        document.getElementById('rejectBtn').style.display = 'inline-block';
    } else {
        document.getElementById('approveBtn').style.display = 'none';
        document.getElementById('rejectBtn').style.display = 'none';
    }
}

// Fetch remedy mappings
async function fetchRemedyMappings() {
    try {
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/ngos/${ngoId}/mappings`
        );
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch remedy mappings');
        }
        
        displayRemedyMappings(data.mappings || []);
        
    } catch (error) {
        document.getElementById('remedyMappings').innerHTML = 
            '<p class="error">Failed to load remedy mappings</p>';
    }
}

// Display remedy mappings
function displayRemedyMappings(mappings) {
    const container = document.getElementById('remedyMappings');
    
    if (mappings.length === 0) {
        container.innerHTML = '<p>No remedy mappings found</p>';
        return;
    }
    
    const table = document.createElement('table');
    table.innerHTML = `
        <thead>
            <tr>
                <th>Planet</th>
                <th>Remedy</th>
                <th>Reason</th>
                <th>Mapped Date</th>
                <th>Actions</th>
            </tr>
        </thead>
        <tbody>
            ${mappings.map(mapping => `
                <tr>
                    <td>${escapeHtml(mapping.planet)}</td>
                    <td>${escapeHtml(mapping.remedy_item)}</td>
                    <td>${escapeHtml(mapping.mapping_reason || 'N/A')}</td>
                    <td>${formatDate(mapping.created_at)}</td>
                    <td>
                        <button onclick="unmapRemedy('${mapping.id}')" class="btn-small btn-danger">Unmap</button>
                    </td>
                </tr>
            `).join('')}
        </tbody>
    `;
    
    container.innerHTML = '';
    container.appendChild(table);
}

// Load remedies for mapping dropdown
async function loadRemedies() {
    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/api/admin/remedies`);
        const data = await response.json();
        
        if (response.ok && data.remedies) {
            const select = document.getElementById('remedySelect');
            select.innerHTML = '<option value="">Select a remedy...</option>';
            
            data.remedies.forEach(remedy => {
                if (remedy.is_active) {
                    const option = document.createElement('option');
                    option.value = remedy.id;
                    option.textContent = `${remedy.planet} - ${remedy.item} (${remedy.quantity} ${remedy.unit})`;
                    select.appendChild(option);
                }
            });
        }
    } catch (error) {
        console.error('Error loading remedies:', error);
    }
}

// Approve NGO
async function approveNGO() {
    if (!confirm('Are you sure you want to approve this NGO?')) {
        return;
    }
    
    try {
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/ngos/${ngoId}/approve`,
            { method: 'POST' }
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to approve NGO');
        }
        
        showSuccess('NGO approved successfully');
        await fetchNGODetails();
        
    } catch (error) {
        showError(error.message);
    }
}

// Show reject modal
function showRejectModal() {
    document.getElementById('rejectModal').style.display = 'flex';
    document.getElementById('rejectReason').value = '';
}

// Confirm reject
async function confirmReject() {
    const reason = document.getElementById('rejectReason').value.trim();
    
    if (reason.length < 10) {
        showError('Rejection reason must be at least 10 characters');
        return;
    }
    
    try {
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/ngos/${ngoId}/reject`,
            {
                method: 'POST',
                body: JSON.stringify({ reason })
            }
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to reject NGO');
        }
        
        closeModal('rejectModal');
        showSuccess('NGO rejected successfully');
        await fetchNGODetails();
        
    } catch (error) {
        showError(error.message);
    }
}

// Show map remedy modal
function showMapRemedyModal() {
    document.getElementById('mapRemedyModal').style.display = 'flex';
    document.getElementById('remedySelect').value = '';
    document.getElementById('mappingReason').value = '';
}

// Confirm map remedy
async function confirmMapRemedy() {
    const remedyId = document.getElementById('remedySelect').value;
    const reason = document.getElementById('mappingReason').value.trim();
    
    if (!remedyId) {
        showError('Please select a remedy');
        return;
    }
    
    if (reason.length < 10) {
        showError('Mapping reason must be at least 10 characters');
        return;
    }
    
    try {
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/ngos/${ngoId}/map-remedy`,
            {
                method: 'POST',
                body: JSON.stringify({
                    remedy_id: remedyId,
                    mapping_reason: reason
                })
            }
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to map remedy');
        }
        
        closeModal('mapRemedyModal');
        showSuccess('Remedy mapped successfully');
        await fetchRemedyMappings();
        
    } catch (error) {
        showError(error.message);
    }
}

// Unmap remedy
async function unmapRemedy(mappingId) {
    if (!confirm('Are you sure you want to remove this remedy mapping?')) {
        return;
    }
    
    try {
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/ngos/${ngoId}/unmap-remedy/${mappingId}`,
            { method: 'DELETE' }
        );
        
        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.detail || 'Failed to unmap remedy');
        }
        
        showSuccess('Remedy unmapped successfully');
        await fetchRemedyMappings();
        
    } catch (error) {
        showError(error.message);
    }
}

// Show update KYC modal
function showUpdateKYCModal() {
    document.getElementById('updateKYCModal').style.display = 'flex';
    document.getElementById('kycStatusSelect').value = currentNGO?.kyc_status || 'pending';
}

// Confirm update KYC
async function confirmUpdateKYC() {
    const kycStatus = document.getElementById('kycStatusSelect').value;
    
    try {
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/ngos/${ngoId}/update-kyc`,
            {
                method: 'PUT',
                body: JSON.stringify({ kyc_status: kycStatus })
            }
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to update KYC status');
        }
        
        closeModal('updateKYCModal');
        showSuccess('KYC status updated successfully');
        await fetchNGODetails();
        
    } catch (error) {
        showError(error.message);
    }
}

// Show edit modal
function showEditModal() {
    if (!currentNGO) return;
    
    document.getElementById('editName').value = currentNGO.name;
    document.getElementById('editDescription').value = currentNGO.description || '';
    document.getElementById('editEmail').value = currentNGO.email || '';
    document.getElementById('editPhone').value = currentNGO.phone_number;
    document.getElementById('editWebsite').value = currentNGO.website || '';
    document.getElementById('editAddress').value = currentNGO.address || '';
    document.getElementById('editCity').value = currentNGO.city;
    document.getElementById('editState').value = currentNGO.state;
    
    document.getElementById('editModal').style.display = 'flex';
}

// Confirm edit
async function confirmEdit() {
    const form = document.getElementById('editForm');
    
    if (!form.checkValidity()) {
        form.reportValidity();
        return;
    }
    
    const updateData = {
        name: document.getElementById('editName').value.trim(),
        description: document.getElementById('editDescription').value.trim() || null,
        email: document.getElementById('editEmail').value.trim() || null,
        phone_number: document.getElementById('editPhone').value.trim(),
        website: document.getElementById('editWebsite').value.trim() || null,
        address: document.getElementById('editAddress').value.trim() || null,
        city: document.getElementById('editCity').value.trim(),
        state: document.getElementById('editState').value.trim()
    };
    
    try {
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/ngos/${ngoId}`,
            {
                method: 'PUT',
                body: JSON.stringify(updateData)
            }
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to update NGO');
        }
        
        closeModal('editModal');
        showSuccess('NGO updated successfully');
        await fetchNGODetails();
        
    } catch (error) {
        showError(error.message);
    }
}

// Close modal
function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Close modal when clicking outside
window.onclick = function(event) {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
    }
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
