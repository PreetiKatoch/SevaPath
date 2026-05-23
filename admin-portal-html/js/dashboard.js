// Dashboard page logic

// Display admin username
function displayAdminUsername() {
    const username = localStorage.getItem('admin_username');
    const usernameElement = document.getElementById('adminUsername');
    if (usernameElement && username) {
        usernameElement.textContent = username;
    }
}

// Fetch dashboard statistics
async function fetchStatistics() {
    try {
        // Fetch remedies count
        const remediesResponse = await fetchWithAuth(`${API_BASE_URL}/api/admin/remedies`);
        if (remediesResponse && remediesResponse.ok) {
            const remediesData = await remediesResponse.json();
            // Handle paginated response or array response
            const remedyCount = remediesData.total || remediesData.remedies?.length || remediesData.length || 0;
            document.getElementById('totalRemedies').textContent = remedyCount;
        }
        
        // Fetch causes count
        const causesResponse = await fetchWithAuth(`${API_BASE_URL}/api/admin/causes`);
        if (causesResponse && causesResponse.ok) {
            const causesData = await causesResponse.json();
            // Handle paginated response or array response
            const causeCount = causesData.total || causesData.causes?.length || causesData.length || 0;
            document.getElementById('totalCauses').textContent = causeCount;
        }
        
        // Fetch NGOs statistics
        const ngosResponse = await fetchWithAuth(`${API_BASE_URL}/api/admin/ngos`);
        if (ngosResponse && ngosResponse.ok) {
            const ngosData = await ngosResponse.json();
            // Handle paginated response or array response
            const ngosArray = ngosData.ngos || ngosData;
            const totalNGOs = ngosData.total || ngosArray.length || 0;
            const pendingNGOs = ngosArray.filter(ngo => ngo.status === 'pending').length || 0;
            
            document.getElementById('totalNGOs').textContent = totalNGOs;
            document.getElementById('pendingNGOs').textContent = pendingNGOs;
        }
        
        // Fetch donors count
        const donorsResponse = await fetchWithAuth(`${API_BASE_URL}/api/admin/donors`);
        console.log('Donors response:', donorsResponse);
        if (donorsResponse && donorsResponse.ok) {
            const donorsData = await donorsResponse.json();
            console.log('Donors data:', donorsData);
            console.log('donorsData.total:', donorsData.total);
            console.log('donorsData.donors?.length:', donorsData.donors?.length);
            // Handle paginated response (has 'total' field) or array response
            const donorCount = donorsData.total || donorsData.donors?.length || donorsData.length || 0;
            console.log('Final donor count:', donorCount);
            document.getElementById('totalDonors').textContent = donorCount;
        } else {
            console.error('Donors response not OK:', donorsResponse);
        }
        
    } catch (error) {
        console.error('Error fetching statistics:', error);
        showError('Failed to load dashboard statistics');
    }
}

// Fetch recent audit logs
async function fetchRecentAuditLogs() {
    const loadingElement = document.getElementById('auditLogsLoading');
    const containerElement = document.getElementById('auditLogsContainer');
    const tableBody = document.getElementById('auditLogsTable');
    
    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/api/admin/audit?limit=10`);
        
        if (!response || !response.ok) {
            // If audit endpoint doesn't exist yet, show a message
            if (response && response.status === 404) {
                loadingElement.textContent = 'Audit logs feature coming soon';
                loadingElement.style.color = '#999';
                return;
            }
            throw new Error('Failed to fetch audit logs');
        }
        
        const auditLogs = await response.json();
        
        // Hide loading, show container
        loadingElement.style.display = 'none';
        containerElement.style.display = 'block';
        
        // Clear existing rows
        tableBody.innerHTML = '';
        
        if (auditLogs.length === 0) {
            tableBody.innerHTML = '<tr><td colspan="5" class="no-data">No audit logs found</td></tr>';
            return;
        }
        
        // Populate table
        auditLogs.forEach(log => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${formatDate(log.created_at)}</td>
                <td>${escapeHtml(log.admin_username || 'N/A')}</td>
                <td><span class="badge badge-${getActionBadgeClass(log.action)}">${escapeHtml(log.action)}</span></td>
                <td>${escapeHtml(log.entity_type)}</td>
                <td>${escapeHtml(log.entity_id)}</td>
            `;
            tableBody.appendChild(row);
        });
        
    } catch (error) {
        console.error('Error fetching audit logs:', error);
        loadingElement.textContent = 'Audit logs feature coming soon';
        loadingElement.style.color = '#999';
    }
}

// Get badge class for action type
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

// Escape HTML to prevent XSS
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Initialize dashboard
async function initDashboard() {
    displayAdminUsername();
    await fetchStatistics();
    await fetchRecentAuditLogs();
}

// Run on page load
document.addEventListener('DOMContentLoaded', initDashboard);
