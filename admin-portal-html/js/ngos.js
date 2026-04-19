// NGO Management JavaScript

let currentPage = 1;
const pageSize = 20;
let totalPages = 1;
let currentFilters = {
    search: '',
    status: '',
    cause: '',
    kyc_status: ''
};

// Initialize page
document.addEventListener('DOMContentLoaded', async () => {
    // Display admin username
    const username = localStorage.getItem('admin_username');
    if (username) {
        document.getElementById('adminUsername').textContent = username;
    }
    
    // Load causes for filter dropdown
    await loadCauses();
    
    // Load NGOs
    await fetchNGOs();
    
    // Add enter key listener for search
    document.getElementById('searchInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            searchNGOs();
        }
    });
});

// Load causes for filter dropdown
async function loadCauses() {
    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/api/admin/causes`);
        const data = await response.json();
        
        if (response.ok && data.causes) {
            const causeFilter = document.getElementById('causeFilter');
            data.causes.forEach(cause => {
                if (cause.is_active) {
                    const option = document.createElement('option');
                    option.value = cause.cause_code;
                    option.textContent = cause.display_name;
                    causeFilter.appendChild(option);
                }
            });
        }
    } catch (error) {
        console.error('Error loading causes:', error);
    }
}

// Fetch NGOs with filters and pagination
async function fetchNGOs() {
    try {
        document.getElementById('loading').style.display = 'block';
        document.getElementById('ngoTableContainer').style.display = 'none';
        document.getElementById('noResults').style.display = 'none';
        
        // Build query parameters
        const params = new URLSearchParams({
            page: currentPage,
            page_size: pageSize
        });
        
        if (currentFilters.search) {
            params.append('search', currentFilters.search);
        }
        if (currentFilters.status) {
            params.append('status', currentFilters.status);
        }
        if (currentFilters.cause) {
            params.append('cause', currentFilters.cause);
        }
        if (currentFilters.kyc_status) {
            params.append('kyc_status', currentFilters.kyc_status);
        }
        
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/ngos?${params.toString()}`
        );
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch NGOs');
        }
        
        document.getElementById('loading').style.display = 'none';
        
        if (data.ngos && data.ngos.length > 0) {
            displayNGOs(data.ngos);
            updatePagination(data.total, data.page, data.page_size);
            document.getElementById('ngoTableContainer').style.display = 'block';
        } else {
            document.getElementById('noResults').style.display = 'block';
        }
        
    } catch (error) {
        document.getElementById('loading').style.display = 'none';
        showError(error.message);
    }
}

// Display NGOs in table
function displayNGOs(ngos) {
    const tbody = document.getElementById('ngoTableBody');
    tbody.innerHTML = '';
    
    ngos.forEach(ngo => {
        const row = document.createElement('tr');
        
        // Status badge styling
        const statusClass = ngo.status === 'approved' ? 'status-approved' : 
                           ngo.status === 'rejected' ? 'status-rejected' : 
                           'status-pending';
        
        // KYC status badge styling
        const kycClass = ngo.kyc_status === 'verified' ? 'status-approved' :
                        ngo.kyc_status === 'rejected' ? 'status-rejected' :
                        ngo.kyc_status === 'expired' ? 'status-expired' :
                        'status-pending';
        
        // Format causes
        const causesText = ngo.causes && ngo.causes.length > 0 
            ? ngo.causes.join(', ') 
            : 'None';
        
        row.innerHTML = `
            <td><strong>${escapeHtml(ngo.name)}</strong></td>
            <td>${escapeHtml(ngo.registration_number)}</td>
            <td><span class="badge ${statusClass}">${ngo.status}</span></td>
            <td>${escapeHtml(causesText)}</td>
            <td><span class="badge ${kycClass}">${ngo.kyc_status || 'N/A'}</span></td>
            <td>
                <button onclick="viewNGO('${ngo.id}')" class="btn-small btn-primary">View Details</button>
            </td>
        `;
        
        tbody.appendChild(row);
    });
}

// Update pagination controls
function updatePagination(total, page, page_size) {
    totalPages = Math.ceil(total / page_size);
    currentPage = page;
    
    document.getElementById('pageInfo').textContent = `Page ${currentPage} of ${totalPages}`;
    document.getElementById('prevPage').disabled = currentPage <= 1;
    document.getElementById('nextPage').disabled = currentPage >= totalPages;
}

// Search NGOs
function searchNGOs() {
    const searchValue = document.getElementById('searchInput').value.trim();
    currentFilters.search = searchValue;
    currentPage = 1;
    fetchNGOs();
}

// Apply filters
function applyFilters() {
    currentFilters.status = document.getElementById('statusFilter').value;
    currentFilters.cause = document.getElementById('causeFilter').value;
    currentFilters.kyc_status = document.getElementById('kycFilter').value;
    currentPage = 1;
    fetchNGOs();
}

// Clear all filters
function clearFilters() {
    document.getElementById('searchInput').value = '';
    document.getElementById('statusFilter').value = '';
    document.getElementById('causeFilter').value = '';
    document.getElementById('kycFilter').value = '';
    currentFilters = {
        search: '',
        status: '',
        cause: '',
        kyc_status: ''
    };
    currentPage = 1;
    fetchNGOs();
}

// Pagination functions
function previousPage() {
    if (currentPage > 1) {
        currentPage--;
        fetchNGOs();
    }
}

function nextPage() {
    if (currentPage < totalPages) {
        currentPage++;
        fetchNGOs();
    }
}

// View NGO details
function viewNGO(ngoId) {
    window.location.href = `ngo-detail.html?id=${ngoId}`;
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
