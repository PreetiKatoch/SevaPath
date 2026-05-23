// Donors management logic

let currentPage = 1;
let currentSearch = '';
let currentDashaSource = '';
let currentKycStatus = '';
const pageSize = 20;

// Display admin username
document.addEventListener('DOMContentLoaded', () => {
    const username = localStorage.getItem('admin_username');
    if (username) {
        document.getElementById('adminUsername').textContent = username;
    }
    fetchDonors();
});

// Fetch donors with filters and pagination
async function fetchDonors(page = 1) {
    currentPage = page;
    showLoading('donorsTable');
    
    try {
        // Build query parameters
        const params = new URLSearchParams({
            skip: (page - 1) * pageSize,
            limit: pageSize
        });
        
        if (currentSearch) {
            params.append('search', currentSearch);
        }
        
        if (currentDashaSource) {
            params.append('dasha_source', currentDashaSource);
        }
        
        if (currentKycStatus) {
            params.append('kyc_status', currentKycStatus);
        }
        
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/donors?${params.toString()}`
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch donors');
        }
        
        displayDonors(data.donors || data);
        displayPagination(data.total || 0, page);
        
    } catch (error) {
        document.getElementById('donorsTable').innerHTML = 
            `<p class="error">Error loading donors: ${error.message}</p>`;
    }
}

// Display donors in table
function displayDonors(donors) {
    const tableHtml = `
        <table>
            <thead>
                <tr>
                    <th><input type="checkbox" id="selectAll" onchange="toggleSelectAll(this)"></th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Phone</th>
                    <th>Verified</th>
                    <th>Dasha Source</th>
                    <th>KYC Status</th>
                    <th>Status</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                ${donors.length === 0 ? 
                    '<tr><td colspan="9" style="text-align: center;">No donors found</td></tr>' :
                    donors.map(donor => `
                        <tr>
                            <td><input type="checkbox" class="donor-checkbox" value="${donor.id}" data-verified="${donor.is_verified}"></td>
                            <td>${escapeHtml(donor.name)}</td>
                            <td>${escapeHtml(donor.email || 'N/A')}</td>
                            <td>${escapeHtml(donor.phone_number || 'N/A')}</td>
                            <td>
                                <span class="badge ${donor.is_verified ? 'badge-success' : 'badge-warning'}">
                                    ${donor.is_verified ? 'Verified' : 'Not Verified'}
                                </span>
                            </td>
                            <td>
                                <span class="badge ${getDashaSourceClass(donor.dasha_source)}">
                                    ${formatDashaSource(donor.dasha_source)}
                                </span>
                            </td>
                            <td>
                                <span class="badge ${getKycStatusClass(donor.kyc_status)}">
                                    ${formatKycStatus(donor.kyc_status)}
                                </span>
                            </td>
                            <td>
                                <span class="badge ${donor.is_active ? 'badge-success' : 'badge-danger'}">
                                    ${donor.is_active ? 'Active' : 'Inactive'}
                                </span>
                            </td>
                            <td>
                                <button onclick="viewDonor('${donor.id}')" class="btn-small btn-primary">
                                    View Details
                                </button>
                                ${!donor.is_verified ? `
                                    <button onclick="verifyDonor('${donor.id}')" class="btn-small btn-success">
                                        Verify
                                    </button>
                                ` : ''}
                            </td>
                        </tr>
                    `).join('')
                }
            </tbody>
        </table>
        ${donors.length > 0 ? `
            <div class="bulk-actions" style="margin-top: 20px; display: flex; gap: 10px;">
                <button onclick="bulkVerifyDonors()" class="btn-success">
                    Verify Selected
                </button>
                <button onclick="bulkUnverifyDonors()" class="btn-secondary">
                    Unverify Selected
                </button>
                <span id="selectedCount" style="margin-left: 10px; color: #666;"></span>
            </div>
        ` : ''}
    `;
    
    document.getElementById('donorsTable').innerHTML = tableHtml;
}

// Display pagination controls
function displayPagination(total, currentPage) {
    const totalPages = Math.ceil(total / pageSize);
    
    if (totalPages <= 1) {
        document.getElementById('pagination').innerHTML = '';
        return;
    }
    
    let paginationHtml = '<div class="pagination-controls">';
    paginationHtml += `<span>Page ${currentPage} of ${totalPages} (${total} total)</span>`;
    paginationHtml += '<div class="pagination-buttons">';
    
    // Previous button
    if (currentPage > 1) {
        paginationHtml += `<button onclick="fetchDonors(${currentPage - 1})" class="btn-small">Previous</button>`;
    }
    
    // Page numbers
    const startPage = Math.max(1, currentPage - 2);
    const endPage = Math.min(totalPages, currentPage + 2);
    
    for (let i = startPage; i <= endPage; i++) {
        if (i === currentPage) {
            paginationHtml += `<button class="btn-small btn-primary" disabled>${i}</button>`;
        } else {
            paginationHtml += `<button onclick="fetchDonors(${i})" class="btn-small">${i}</button>`;
        }
    }
    
    // Next button
    if (currentPage < totalPages) {
        paginationHtml += `<button onclick="fetchDonors(${currentPage + 1})" class="btn-small">Next</button>`;
    }
    
    paginationHtml += '</div></div>';
    document.getElementById('pagination').innerHTML = paginationHtml;
}

// Search donors
function searchDonors() {
    currentSearch = document.getElementById('searchInput').value.trim();
    fetchDonors(1);
}

// Filter donors
function filterDonors() {
    currentDashaSource = document.getElementById('dashaSourceFilter').value;
    currentKycStatus = document.getElementById('kycStatusFilter').value;
    fetchDonors(1);
}

// View donor details
function viewDonor(donorId) {
    window.location.href = `donor-detail.html?id=${donorId}`;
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

// Escape HTML to prevent XSS
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Handle Enter key in search input
document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                searchDonors();
            }
        });
    }
});


// Toggle select all checkboxes
function toggleSelectAll(checkbox) {
    const checkboxes = document.querySelectorAll('.donor-checkbox');
    checkboxes.forEach(cb => cb.checked = checkbox.checked);
    updateSelectedCount();
}

// Update selected count display
function updateSelectedCount() {
    const checkboxes = document.querySelectorAll('.donor-checkbox:checked');
    const countElement = document.getElementById('selectedCount');
    if (countElement) {
        countElement.textContent = `${checkboxes.length} donor(s) selected`;
    }
}

// Add event listeners to checkboxes when table is rendered
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('donor-checkbox')) {
        updateSelectedCount();
    }
});

// Verify single donor
async function verifyDonor(donorId) {
    if (!confirm('Are you sure you want to verify this donor?')) {
        return;
    }
    
    try {
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/donors/${donorId}/verify`,
            { method: 'POST' }
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to verify donor');
        }
        
        showSuccess('Donor verified successfully');
        fetchDonors(currentPage); // Reload current page
        
    } catch (error) {
        showError(`Error verifying donor: ${error.message}`);
    }
}

// Bulk verify donors
async function bulkVerifyDonors() {
    const checkboxes = document.querySelectorAll('.donor-checkbox:checked');
    const donorIds = Array.from(checkboxes)
        .filter(cb => cb.dataset.verified === 'false')
        .map(cb => cb.value);
    
    if (donorIds.length === 0) {
        showError('Please select at least one unverified donor');
        return;
    }
    
    if (!confirm(`Are you sure you want to verify ${donorIds.length} donor(s)?`)) {
        return;
    }
    
    let successCount = 0;
    let errorCount = 0;
    
    for (const donorId of donorIds) {
        try {
            const response = await fetchWithAuth(
                `${API_BASE_URL}/api/admin/donors/${donorId}/verify`,
                { method: 'POST' }
            );
            
            if (response.ok) {
                successCount++;
            } else {
                errorCount++;
            }
        } catch (error) {
            errorCount++;
        }
    }
    
    if (successCount > 0) {
        showSuccess(`Successfully verified ${successCount} donor(s)`);
    }
    if (errorCount > 0) {
        showError(`Failed to verify ${errorCount} donor(s)`);
    }
    
    // Uncheck all and reload
    document.getElementById('selectAll').checked = false;
    fetchDonors(currentPage);
}

// Bulk unverify donors
async function bulkUnverifyDonors() {
    const checkboxes = document.querySelectorAll('.donor-checkbox:checked');
    const donorIds = Array.from(checkboxes)
        .filter(cb => cb.dataset.verified === 'true')
        .map(cb => cb.value);
    
    if (donorIds.length === 0) {
        showError('Please select at least one verified donor');
        return;
    }
    
    if (!confirm(`Are you sure you want to unverify ${donorIds.length} donor(s)?`)) {
        return;
    }
    
    let successCount = 0;
    let errorCount = 0;
    
    for (const donorId of donorIds) {
        try {
            const response = await fetchWithAuth(
                `${API_BASE_URL}/api/admin/donors/${donorId}/unverify`,
                { method: 'POST' }
            );
            
            if (response.ok) {
                successCount++;
            } else {
                errorCount++;
            }
        } catch (error) {
            errorCount++;
        }
    }
    
    if (successCount > 0) {
        showSuccess(`Successfully unverified ${successCount} donor(s)`);
    }
    if (errorCount > 0) {
        showError(`Failed to unverify ${errorCount} donor(s)`);
    }
    
    // Uncheck all and reload
    document.getElementById('selectAll').checked = false;
    fetchDonors(currentPage);
}
