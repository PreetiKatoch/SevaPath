// Causes Management JavaScript

let causes = [];
let editingCauseId = null;
let deleteTargetId = null;

// Initialize page
document.addEventListener('DOMContentLoaded', async () => {
    // Display admin username
    const username = localStorage.getItem('admin_username');
    if (username) {
        document.getElementById('adminUsername').textContent = username;
    }
    
    // Load causes
    await fetchCauses();
});

// Fetch all causes
async function fetchCauses() {
    try {
        document.getElementById('loading').style.display = 'block';
        document.getElementById('causesTableContainer').style.display = 'none';
        document.getElementById('noResults').style.display = 'none';
        
        const response = await fetchWithAuth(`${API_BASE_URL}/api/admin/causes`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch causes');
        }
        
        document.getElementById('loading').style.display = 'none';
        
        if (data.causes && data.causes.length > 0) {
            causes = data.causes;
            displayCauses(causes);
            document.getElementById('causesTableContainer').style.display = 'block';
        } else {
            document.getElementById('noResults').style.display = 'block';
        }
        
    } catch (error) {
        document.getElementById('loading').style.display = 'none';
        showError(error.message);
    }
}

// Display causes in table
function displayCauses(causesData) {
    const tbody = document.getElementById('causesTableBody');
    tbody.innerHTML = '';
    
    // Sort by display_order
    const sortedCauses = [...causesData].sort((a, b) => a.display_order - b.display_order);
    
    sortedCauses.forEach(cause => {
        const row = document.createElement('tr');
        
        // Status badge styling
        const statusClass = cause.is_active ? 'badge-active' : 'badge-inactive';
        const statusText = cause.is_active ? 'Active' : 'Inactive';
        
        row.innerHTML = `
            <td><strong>${escapeHtml(cause.cause_code)}</strong></td>
            <td>${escapeHtml(cause.display_name)}</td>
            <td>${escapeHtml(cause.description || 'N/A')}</td>
            <td>${cause.display_order}</td>
            <td><span class="badge ${statusClass}">${statusText}</span></td>
            <td>
                <div class="table-actions">
                    <button onclick="openEditModal('${cause.id}')" class="btn-small btn-primary">Edit</button>
                    ${cause.is_active ? `<button onclick="openDeleteModal('${cause.id}')" class="btn-small btn-danger">Delete</button>` : ''}
                </div>
            </td>
        `;
        
        tbody.appendChild(row);
    });
}

// Open create modal
function openCreateModal() {
    editingCauseId = null;
    document.getElementById('modalTitle').textContent = 'Create Cause';
    document.getElementById('saveButton').textContent = 'Create Cause';
    document.getElementById('causeForm').reset();
    document.getElementById('causeId').value = '';
    
    // Enable cause code field for new causes
    document.getElementById('causeCode').disabled = false;
    
    document.getElementById('causeModal').classList.add('show');
}

// Open edit modal
function openEditModal(causeId) {
    const cause = causes.find(c => c.id === causeId);
    if (!cause) {
        showError('Cause not found');
        return;
    }
    
    editingCauseId = causeId;
    document.getElementById('modalTitle').textContent = 'Edit Cause';
    document.getElementById('saveButton').textContent = 'Update Cause';
    
    // Populate form
    document.getElementById('causeId').value = cause.id;
    document.getElementById('causeCode').value = cause.cause_code;
    document.getElementById('displayName').value = cause.display_name;
    document.getElementById('description').value = cause.description || '';
    document.getElementById('displayOrder').value = cause.display_order;
    
    // Disable cause code field for existing causes (cannot be changed)
    document.getElementById('causeCode').disabled = true;
    
    document.getElementById('causeModal').classList.add('show');
}

// Close modal
function closeModal() {
    document.getElementById('causeModal').classList.remove('show');
    document.getElementById('causeForm').reset();
    editingCauseId = null;
}

// Save cause (create or update)
async function saveCause(event) {
    event.preventDefault();
    
    const causeCode = document.getElementById('causeCode').value.trim();
    const displayName = document.getElementById('displayName').value.trim();
    const description = document.getElementById('description').value.trim();
    const displayOrder = parseInt(document.getElementById('displayOrder').value);
    
    // Validate cause code format
    if (!/^[A-Z_]+$/.test(causeCode)) {
        showError('Cause code must contain only uppercase letters and underscores');
        return;
    }
    
    // Check for duplicate cause code (only for new causes)
    if (!editingCauseId) {
        const duplicate = causes.find(c => c.cause_code === causeCode && c.is_active);
        if (duplicate) {
            showError(`Cause code "${causeCode}" already exists. Please use a unique code.`);
            return;
        }
    }
    
    const causeData = {
        cause_code: causeCode,
        display_name: displayName,
        description: description || null,
        display_order: displayOrder
    };
    
    try {
        document.getElementById('saveButton').disabled = true;
        document.getElementById('saveButton').textContent = 'Saving...';
        
        let response;
        if (editingCauseId) {
            // Update existing cause
            response = await fetchWithAuth(
                `${API_BASE_URL}/api/admin/causes/${editingCauseId}`,
                {
                    method: 'PUT',
                    body: JSON.stringify(causeData)
                }
            );
        } else {
            // Create new cause
            response = await fetchWithAuth(
                `${API_BASE_URL}/api/admin/causes`,
                {
                    method: 'POST',
                    body: JSON.stringify(causeData)
                }
            );
        }
        
        const data = await response.json();
        
        if (!response.ok) {
            // Handle validation errors
            if (data.detail && Array.isArray(data.detail)) {
                const errors = data.detail.map(err => 
                    `${err.loc.join('.')}: ${err.msg}`
                ).join(', ');
                throw new Error(errors);
            }
            throw new Error(data.detail || 'Failed to save cause');
        }
        
        showSuccess(editingCauseId ? 'Cause updated successfully' : 'Cause created successfully');
        closeModal();
        await fetchCauses();
        
    } catch (error) {
        showError(error.message);
    } finally {
        document.getElementById('saveButton').disabled = false;
        document.getElementById('saveButton').textContent = editingCauseId ? 'Update Cause' : 'Create Cause';
    }
}

// Open delete confirmation modal
function openDeleteModal(causeId) {
    const cause = causes.find(c => c.id === causeId);
    if (!cause) {
        showError('Cause not found');
        return;
    }
    
    deleteTargetId = causeId;
    document.getElementById('deleteTargetName').textContent = cause.display_name;
    document.getElementById('deleteModal').classList.add('show');
}

// Close delete modal
function closeDeleteModal() {
    document.getElementById('deleteModal').classList.remove('show');
    deleteTargetId = null;
}

// Confirm delete
async function confirmDelete() {
    if (!deleteTargetId) return;
    
    try {
        const response = await fetchWithAuth(
            `${API_BASE_URL}/api/admin/causes/${deleteTargetId}`,
            {
                method: 'DELETE'
            }
        );
        
        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.detail || 'Failed to delete cause');
        }
        
        showSuccess('Cause deleted successfully');
        closeDeleteModal();
        await fetchCauses();
        
    } catch (error) {
        showError(error.message);
        closeDeleteModal();
    }
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
