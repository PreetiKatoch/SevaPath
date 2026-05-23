// NGO Registration - Cause Dropdown Management
// Requirements: BR-6.3, BR-6.4

// API_BASE_URL is already defined in auth.js (loaded first)

// Load causes from API on page load
async function loadCauses() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/causes`);
        
        if (!response.ok) {
            throw new Error('Failed to load causes');
        }
        
        const causes = await response.json();
        const causesSelect = document.getElementById('causes');
        
        // Clear existing options
        causesSelect.innerHTML = '';
        
        // Add causes as options
        causes.forEach(cause => {
            const option = document.createElement('option');
            option.value = cause.id;
            option.textContent = cause.display_name;
            option.setAttribute('data-code', cause.cause_code);
            causesSelect.appendChild(option);
        });
        
    } catch (error) {
        console.error('Error loading causes:', error);
        const errorDiv = document.getElementById('causes-error');
        errorDiv.textContent = 'Failed to load causes. Please refresh the page.';
        errorDiv.classList.add('show');
    }
}

// Validate cause selection (min 1, max 3)
function validateCauseSelection() {
    const causesSelect = document.getElementById('causes');
    const selectedOptions = Array.from(causesSelect.selectedOptions);
    const errorDiv = document.getElementById('causes-error');
    
    if (selectedOptions.length < 1) {
        errorDiv.textContent = 'Please select at least 1 cause';
        errorDiv.classList.add('show');
        return false;
    }
    
    if (selectedOptions.length > 3) {
        errorDiv.textContent = 'Please select maximum 3 causes';
        errorDiv.classList.add('show');
        return false;
    }
    
    errorDiv.classList.remove('show');
    return true;
}

// Add validation on selection change
document.addEventListener('DOMContentLoaded', () => {
    loadCauses();
    
    const causesSelect = document.getElementById('causes');
    causesSelect.addEventListener('change', validateCauseSelection);
});
