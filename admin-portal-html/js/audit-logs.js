// Audit Logs Management
let currentPage = 1;
const pageSize = 20;
let currentFilters = {
    entityType: '',
    action: '',
    startDate: '',
    endDate: ''
};

// Initialize page
document.addEventListener('DOMContentLoaded', () => {
    const username = localStorage.getItem('admin_username');
    if (username) {
        document.getElementById('adminUsername').textContent = username;
    }
    
    fetchAuditLogs();
});

// Fetch audit logs with filters and pagination
async function fetchAuditLogs() {
    showLoading('logsTable');
    
    try {
        // Build query parameters
        const params = new URLSearchParams({
            page: currentPage,
            page_size: pageSize
        });
        
        if (currentFilters.entityType) {
            params.append('entity_type', currentFilters.entityType);
        }
        if (currentFilters.action) {
            params.append('action', currentFilters.action);
        }
        if (currentFilters.startDate) {
            params.append('start_date', currentFilters.startDate);
        }
        if (currentFilters.endDate) {
            params.append('end_date', currentFilters.endDate);
        }
        
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/audit?${params.toString()}`
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch audit logs');
        }
        
        displayAuditLogs(data.items || data);
        displayPagination(data.total || 0, data.page || currentPage, data.page_size || pageSize);
        
    } catch (error) {
        showError(error.message);
        document.getElementById('logsTable').innerHTML = '<p>Failed to load audit logs</p>';
    }
}

// Display audit logs in table
function displayAuditLogs(logs) {
    const tableHtml = `
        <table>
            <thead>
                <tr>
                    <th>Timestamp</th>
                    <th>Admin</th>
                    <th>Action</th>
                    <th>Entity Type</th>
                    <th>Entity ID</th>
                    <th>IP Address</th>
                    <th>Details</th>
                </tr>
            </thead>
            <tbody>
                ${logs.length === 0 ? 
                    '<tr><td colspan="7" style="text-align: center;">No audit logs found</td></tr>' :
                    logs.map(log => `
                        <tr>
                            <td>${formatDate(log.created_at)}</td>
                            <td>${log.admin_username || 'N/A'}</td>
                            <td><span class="badge badge-${getActionBadgeClass(log.action)}">${log.action}</span></td>
                            <td>${log.entity_type}</td>
                            <td>${log.entity_id ? log.entity_id.substring(0, 8) + '...' : 'N/A'}</td>
                            <td>${log.ip_address || 'N/A'}</td>
                            <td>
                                ${log.changes ? `<button onclick="viewChanges('${escapeHtml(JSON.stringify(log.changes))}')" class="btn-link">View Changes</button>` : 'N/A'}
                            </td>
                        </tr>
                    `).join('')
                }
            </tbody>
        </table>
    `;
    
    document.getElementById('logsTable').innerHTML = tableHtml;
}

// Get badge class for action
function getActionBadgeClass(action) {
    const actionMap = {
        'create': 'success',
        'update': 'info',
        'delete': 'danger',
        'approve': 'success',
        'reject': 'danger'
    };
    return actionMap[action] || 'default';
}

// View changes in modal
function viewChanges(changesJson) {
    try {
        const changes = JSON.parse(changesJson);
        const changesHtml = `
            <div class="modal-overlay" onclick="closeModal()">
                <div class="modal-content" onclick="event.stopPropagation()">
                    <h2>Change Details</h2>
                    <pre>${JSON.stringify(changes, null, 2)}</pre>
                    <button onclick="closeModal()" class="btn-secondary">Close</button>
                </div>
            </div>
        `;
        
        const modalDiv = document.createElement('div');
        modalDiv.id = 'changesModal';
        modalDiv.innerHTML = changesHtml;
        document.body.appendChild(modalDiv);
    } catch (error) {
        showError('Failed to parse change details');
    }
}

// Close modal
function closeModal() {
    const modal = document.getElementById('changesModal');
    if (modal) {
        modal.remove();
    }
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Display pagination controls
function displayPagination(total, page, pageSize) {
    const totalPages = Math.ceil(total / pageSize);
    
    if (totalPages <= 1) {
        document.getElementById('pagination').innerHTML = '';
        return;
    }
    
    let paginationHtml = '<div class="pagination-controls">';
    
    // Previous button
    if (page > 1) {
        paginationHtml += `<button onclick="goToPage(${page - 1})" class="btn-secondary">Previous</button>`;
    }
    
    // Page numbers
    paginationHtml += '<span class="page-info">Page ${page} of ${totalPages}</span>';
    
    // Next button
    if (page < totalPages) {
        paginationHtml += `<button onclick="goToPage(${page + 1})" class="btn-secondary">Next</button>`;
    }
    
    paginationHtml += '</div>';
    
    document.getElementById('pagination').innerHTML = paginationHtml;
}

// Go to specific page
function goToPage(page) {
    currentPage = page;
    fetchAuditLogs();
}

// Apply filters
function applyFilters() {
    currentFilters.entityType = document.getElementById('entityTypeFilter').value;
    currentFilters.action = document.getElementById('actionFilter').value;
    currentFilters.startDate = document.getElementById('startDate').value;
    currentFilters.endDate = document.getElementById('endDate').value;
    
    // Validate date range
    if (currentFilters.startDate && currentFilters.endDate) {
        const start = new Date(currentFilters.startDate);
        const end = new Date(currentFilters.endDate);
        
        if (start > end) {
            showError('Start date must be before end date');
            return;
        }
    }
    
    currentPage = 1; // Reset to first page when filters change
    fetchAuditLogs();
}

// Clear all filters
function clearFilters() {
    document.getElementById('entityTypeFilter').value = '';
    document.getElementById('actionFilter').value = '';
    document.getElementById('startDate').value = '';
    document.getElementById('endDate').value = '';
    
    currentFilters = {
        entityType: '',
        action: '',
        startDate: '',
        endDate: ''
    };
    
    currentPage = 1;
    fetchAuditLogs();
}
