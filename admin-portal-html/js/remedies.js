// Remedies Management JavaScript
// Version: 2026-05-12 - quantity fix applied
console.log('[remedies.js] Loaded version 2026-05-12');

let remedies = [];
let allRemedies = []; // Store all remedies for filtering
let editingRemedyId = null;
let deleteTargetId = null;

// Valid Navagraha planets
const VALID_PLANETS = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'];

// Initialize page
document.addEventListener('DOMContentLoaded', async () => {
    // Display admin username
    const username = localStorage.getItem('admin_username');
    if (username) {
        document.getElementById('adminUsername').textContent = username;
    }
    
    // Check for planet filter in URL
    const urlParams = new URLSearchParams(window.location.search);
    const planetParam = urlParams.get('planet');
    if (planetParam) {
        document.getElementById('planetFilter').value = planetParam;
    }
    
    // Load remedies
    await fetchRemedies();
});

// Fetch all remedies
async function fetchRemedies() {
    try {
        document.getElementById('loading').style.display = 'block';
        document.getElementById('remediesTableContainer').style.display = 'none';
        document.getElementById('noResults').style.display = 'none';
        
        const response = await fetchWithAuth(`${API_BASE_URL}/api/admin/remedies`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch remedies');
        }
        
        document.getElementById('loading').style.display = 'none';
        
        if (data.remedies && data.remedies.length > 0) {
            allRemedies = data.remedies;
            applyFilters();
        } else {
            document.getElementById('noResults').style.display = 'block';
        }
        
    } catch (error) {
        document.getElementById('loading').style.display = 'none';
        showError(error.message);
    }
}

// Apply filters
function applyFilters() {
    const planetFilter = document.getElementById('planetFilter').value;
    
    // Filter remedies
    let filteredRemedies = [...allRemedies];
    
    if (planetFilter) {
        filteredRemedies = filteredRemedies.filter(r => r.planet === planetFilter);
    }
    
    remedies = filteredRemedies;
    
    if (remedies.length > 0) {
        displayRemedies(remedies);
        document.getElementById('remediesTableContainer').style.display = 'block';
        document.getElementById('noResults').style.display = 'none';
    } else {
        document.getElementById('remediesTableContainer').style.display = 'none';
        document.getElementById('noResults').style.display = 'block';
    }
}

// Display remedies in table
function displayRemedies(remediesData) {
    const tbody = document.getElementById('remediesTableBody');
    tbody.innerHTML = '';
    
    // Sort by planet and priority
    const sortedRemedies = [...remediesData].sort((a, b) => {
        // First sort by planet
        const planetCompare = VALID_PLANETS.indexOf(a.planet) - VALID_PLANETS.indexOf(b.planet);
        if (planetCompare !== 0) return planetCompare;
        // Then by priority
        return a.priority - b.priority;
    });
    
    sortedRemedies.forEach(remedy => {
        const row = document.createElement('tr');
        
        // Status badge styling
        const statusClass = remedy.is_active ? 'badge-active' : 'badge-inactive';
        const statusText = remedy.is_active ? 'Active' : 'Inactive';
        
        // Format recipient type
        const recipientType = remedy.recipient_type.charAt(0).toUpperCase() + remedy.recipient_type.slice(1);
        
        row.innerHTML = `
            <td><strong>${escapeHtml(remedy.planet)}</strong></td>
            <td>${escapeHtml(remedy.item)}</td>
            <td>${remedy.quantity}</td>
            <td>${escapeHtml(remedy.unit)}</td>
            <td>${recipientType}</td>
            <td>₹${parseFloat(remedy.base_price_inr).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</td>
            <td>${remedy.priority}</td>
            <td><span class="badge ${statusClass}">${statusText}</span></td>
            <td>
                <div class="table-actions">
                    <button onclick="openEditModal('${remedy.id}')" class="btn-small btn-primary">Edit</button>
                    ${remedy.is_active ? `<button onclick="openDeleteModal('${remedy.id}')" class="btn-small btn-danger">Delete</button>` : ''}
                </div>
            </td>
        `;
        
        tbody.appendChild(row);
    });
}

// Open create modal
function openCreateModal() {
    editingRemedyId = null;
    document.getElementById('modalTitle').textContent = 'Create Remedy';
    document.getElementById('saveButton').textContent = 'Create Remedy';
    document.getElementById('remedyForm').reset();
    document.getElementById('remedyId').value = '';
    
    // Enable all fields for new remedies
    document.getElementById('planet').disabled = false;
    
    document.getElementById('remedyModal').classList.add('show');
}

// Open edit modal
function openEditModal(remedyId) {
    const remedy = allRemedies.find(r => r.id === remedyId);
    if (!remedy) {
        showError('Remedy not found');
        return;
    }
    
    editingRemedyId = remedyId;
    document.getElementById('modalTitle').textContent = 'Edit Remedy';
    document.getElementById('saveButton').textContent = 'Update Remedy';
    
    // Populate form
    document.getElementById('remedyId').value = remedy.id;
    document.getElementById('planet').value = remedy.planet;
    document.getElementById('item').value = remedy.item;
    document.getElementById('quantity').value = remedy.quantity;
    document.getElementById('unit').value = remedy.unit;
    document.getElementById('recipientType').value = remedy.recipient_type;
    document.getElementById('basePriceInr').value = remedy.base_price_inr;
    document.getElementById('priority').value = remedy.priority;
    
    // Disable planet field for existing remedies (cannot be changed)
    document.getElementById('planet').disabled = true;
    
    document.getElementById('remedyModal').classList.add('show');
}

// Close modal
function closeModal() {
    document.getElementById('remedyModal').classList.remove('show');
    document.getElementById('remedyForm').reset();
    editingRemedyId = null;
}

// Save remedy (create or update)
async function saveRemedy(event) {
    event.preventDefault();
    
    const planet = document.getElementById('planet').value.trim();
    const item = document.getElementById('item').value.trim();
    const quantity = document.getElementById('quantity').value.trim();
    const unit = document.getElementById('unit').value.trim();
    const recipientType = document.getElementById('recipientType').value;
    const basePriceInr = parseFloat(document.getElementById('basePriceInr').value);
    const priority = parseInt(document.getElementById('priority').value);
    
    // Validate planet is one of 9 Navagraha
    if (!VALID_PLANETS.includes(planet)) {
        showError(`Planet must be one of the 9 Navagraha: ${VALID_PLANETS.join(', ')}`);
        return;
    }
    
    // Validate base_price_inr > 0
    if (basePriceInr <= 0) {
        showError('Base price must be greater than 0');
        return;
    }
    
    // Validate priority is between 1 and 99
    if (priority < 1 || priority > 99) {
        showError('Priority must be between 1 and 99');
        return;
    }
    
    // Validate quantity > 0
    if (!quantity || parseFloat(quantity) <= 0) {
        showError('Quantity must be greater than 0');
        return;
    }
    
    const remedyData = {
        planet: planet,
        item: item,
        quantity: String(quantity),  // Ensure string
        unit: unit,
        recipient_type: recipientType,
        base_price_inr: basePriceInr,
        priority: priority
    };
    
    console.log('[remedies.js] Sending remedyData:', JSON.stringify(remedyData));
    
    try {
        document.getElementById('saveButton').disabled = true;
        document.getElementById('saveButton').textContent = 'Saving...';
        
        let response;
        if (editingRemedyId) {
            // Update existing remedy
            response = await fetchWithAuth(
                `${API_BASE_URL}/api/admin/remedies/${editingRemedyId}`,
                {
                    method: 'PUT',
                    body: JSON.stringify(remedyData)
                }
            );
        } else {
            // Create new remedy
            response = await fetchWithAuth(
                `${API_BASE_URL}/api/admin/remedies`,
                {
                    method: 'POST',
                    body: JSON.stringify(remedyData)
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
            throw new Error(data.detail || 'Failed to save remedy');
        }
        
        showSuccess(editingRemedyId ? 'Remedy updated successfully' : 'Remedy created successfully');
        closeModal();
        await fetchRemedies();
        
    } catch (error) {
        showError(error.message);
    } finally {
        document.getElementById('saveButton').disabled = false;
        document.getElementById('saveButton').textContent = editingRemedyId ? 'Update Remedy' : 'Create Remedy';
    }
}

// Open delete confirmation modal
function openDeleteModal(remedyId) {
    const remedy = allRemedies.find(r => r.id === remedyId);
    if (!remedy) {
        showError('Remedy not found');
        return;
    }
    
    deleteTargetId = remedyId;
    document.getElementById('deleteTargetName').textContent = `${remedy.planet} - ${remedy.item}`;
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
            `${API_BASE_URL}/api/admin/remedies/${deleteTargetId}`,
            {
                method: 'DELETE'
            }
        );
        
        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.detail || 'Failed to delete remedy');
        }
        
        showSuccess('Remedy deleted successfully');
        closeDeleteModal();
        await fetchRemedies();
        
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
