/**
 * NGO Profile Page Handler
 * Manages NGO profile display and dasha tag management
 */

let currentNGO = null;
let currentTags = [];

// Load NGO profile data
async function loadNGOProfile() {
    try {
        // Get current NGO info
        currentNGO = await ngoAPI.getCurrentNGO();
        
        // Display basic info
        displayBasicInfo(currentNGO);
        
        // Load dasha tags
        await loadDashaTags();
        
    } catch (error) {
        console.error('Failed to load NGO profile:', error);
        showAlert('Failed to load profile: ' + error.message, 'error');
    }
}

function displayBasicInfo(ngo) {
    document.getElementById('basic-info-loading').classList.add('hidden');
    document.getElementById('basic-info-content').classList.remove('hidden');
    
    document.getElementById('ngo-name').textContent = ngo.name;
    document.getElementById('ngo-registration').textContent = ngo.registration_number || 'N/A';
    document.getElementById('ngo-location').textContent = `${ngo.city}, ${ngo.state}`;
    
    // Display causes
    const causesDiv = document.getElementById('ngo-causes');
    if (ngo.causes && ngo.causes.length > 0) {
        causesDiv.innerHTML = ngo.causes.map(cause => 
            `<span class="rating-badge rating-good">${cause}</span>`
        ).join('');
    } else {
        causesDiv.innerHTML = '<span style="color: var(--text-secondary);">No causes specified</span>';
    }
}

async function loadDashaTags() {
    try {
        const tags = await ngoAPI.getDashaTags(currentNGO.id);
        currentTags = tags || [];
        
        document.getElementById('dasha-tags-loading').classList.add('hidden');
        document.getElementById('dasha-tags-content').classList.remove('hidden');
        
        displayCurrentTags(currentTags);
    } catch (error) {
        console.error('Failed to load dasha tags:', error);
        document.getElementById('dasha-tags-loading').classList.add('hidden');
        document.getElementById('dasha-tags-content').classList.remove('hidden');
        displayCurrentTags([]);
    }
}

function displayCurrentTags(tags) {
    const tagsListDiv = document.getElementById('current-tags-list');
    
    if (!tags || tags.length === 0) {
        tagsListDiv.innerHTML = '<p style="color: var(--text-secondary); font-size: 0.875rem;">No dasha tags added yet</p>';
        return;
    }
    
    tagsListDiv.innerHTML = tags.map(tag => {
        const remedyTypes = tag.remedy_types && tag.remedy_types.length > 0 
            ? tag.remedy_types.join(', ') 
            : 'General';
        
        return `
            <div style="display: inline-flex; align-items: center; gap: 0.5rem; padding: 0.5rem 1rem; background-color: #667eea; color: white; border-radius: 9999px;">
                <span style="font-weight: 600;">${tag.planet}</span>
                <span style="opacity: 0.8; font-size: 0.875rem;">(${remedyTypes})</span>
                <button onclick="removeDashaTag('${tag.id}')" style="background: none; border: none; color: white; cursor: pointer; padding: 0; margin-left: 0.25rem; font-size: 1.25rem; line-height: 1;" title="Remove tag">
                    ×
                </button>
            </div>
        `;
    }).join('');
}

// Handle add dasha tag form submission
document.getElementById('add-dasha-tag-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const planet = document.getElementById('tag-planet').value;
    const remedyTypeCheckboxes = document.querySelectorAll('input[name="remedy-type"]:checked');
    const remedyTypes = Array.from(remedyTypeCheckboxes).map(cb => cb.value);
    
    if (!planet) {
        showAlert('Please select a planet', 'error');
        return;
    }
    
    // Check if tag already exists for this planet
    if (currentTags.some(tag => tag.planet === planet)) {
        showAlert('You already have a tag for this planet. Remove it first to add a new one.', 'warning');
        return;
    }
    
    const submitBtn = e.target.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;
    submitBtn.textContent = 'Adding...';
    submitBtn.disabled = true;
    
    try {
        const data = {
            planet: planet,
            remedy_types: remedyTypes.length > 0 ? remedyTypes : ['general_donation']
        };
        
        await ngoAPI.addDashaTag(currentNGO.id, data);
        
        showAlert('Dasha tag added successfully!', 'success');
        
        // Reset form
        document.getElementById('add-dasha-tag-form').reset();
        
        // Reload tags
        await loadDashaTags();
        
    } catch (error) {
        console.error('Failed to add dasha tag:', error);
        showAlert('Failed to add dasha tag: ' + error.message, 'error');
    } finally {
        submitBtn.textContent = originalText;
        submitBtn.disabled = false;
    }
});

// Remove dasha tag
async function removeDashaTag(tagId) {
    if (!confirm('Are you sure you want to remove this dasha tag?')) {
        return;
    }
    
    try {
        await ngoAPI.removeDashaTag(currentNGO.id, tagId);
        showAlert('Dasha tag removed successfully', 'success');
        await loadDashaTags();
    } catch (error) {
        console.error('Failed to remove dasha tag:', error);
        showAlert('Failed to remove dasha tag: ' + error.message, 'error');
    }
}

// Logout handler
document.getElementById('logoutBtn').addEventListener('click', async () => {
    try {
        await ngoAPI.logout();
        window.location.href = '/ngo-portal/login';
    } catch (error) {
        console.error('Logout failed:', error);
        window.location.href = '/ngo-portal/login';
    }
});

// Alert function
function showAlert(message, type = 'info') {
    // Simple alert for now - can be enhanced with a toast notification system
    const alertClass = type === 'success' ? 'alert-success' : 
                      type === 'error' ? 'alert-danger' : 
                      type === 'warning' ? 'alert-warning' : 'alert-info';
    
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert ${alertClass}`;
    alertDiv.style.cssText = 'position: fixed; top: 20px; right: 20px; z-index: 9999; min-width: 300px; animation: slideIn 0.3s ease-out;';
    alertDiv.textContent = message;
    
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        alertDiv.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => alertDiv.remove(), 300);
    }, 3000);
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    loadNGOProfile();
});

// Export for use in HTML
window.removeDashaTag = removeDashaTag;
