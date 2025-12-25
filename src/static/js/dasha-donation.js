/**
 * Dasha Donation Form Handler
 * Handles dasha remedy checkbox and data collection for donations
 */

// Toggle dasha remedy fields visibility
document.getElementById('is-dasha-remedy').addEventListener('change', function() {
    const dashaFields = document.getElementById('dasha-remedy-fields');
    if (this.checked) {
        dashaFields.classList.remove('hidden');
        // Make planet selection required when dasha remedy is checked
        document.getElementById('dasha-planet').setAttribute('required', 'required');
    } else {
        dashaFields.classList.add('hidden');
        // Remove required attribute when unchecked
        document.getElementById('dasha-planet').removeAttribute('required');
        // Clear the fields
        document.getElementById('dasha-planet').value = '';
        document.getElementById('remedy-item-name').value = '';
        document.getElementById('remedy-suggestion').style.display = 'none';
    }
});

// Handle planet selection to show remedy suggestions
document.getElementById('dasha-planet').addEventListener('change', async function() {
    const planet = this.value;
    const remedySuggestion = document.getElementById('remedy-suggestion');
    const remedySuggestionText = document.getElementById('remedy-suggestion-text');
    
    if (!planet) {
        remedySuggestion.style.display = 'none';
        return;
    }
    
    // Show loading state
    remedySuggestionText.textContent = 'Loading remedy suggestions...';
    remedySuggestion.style.display = 'block';
    
    try {
        // Fetch remedy suggestions for the selected planet
        const response = await api.getPlanetRemedies(planet);
        
        if (response && response.remedy_items && response.remedy_items.length > 0) {
            const firstRemedy = response.remedy_items[0];
            const suggestionText = `${firstRemedy.quantity} ${firstRemedy.unit} ${firstRemedy.name} (₹${firstRemedy.equivalent_amount})`;
            remedySuggestionText.textContent = suggestionText;
            
            // Optionally pre-fill the remedy item name
            document.getElementById('remedy-item-name').value = `${firstRemedy.quantity} ${firstRemedy.unit} ${firstRemedy.name}`;
            
            // Optionally pre-fill the amount
            const amountInput = document.getElementById('amount');
            if (!amountInput.value || amountInput.value === '0') {
                amountInput.value = firstRemedy.equivalent_amount;
            }
        } else {
            remedySuggestionText.textContent = 'No specific remedy items found for this planet.';
        }
    } catch (error) {
        console.error('Failed to fetch remedy suggestions:', error);
        remedySuggestionText.textContent = 'Unable to load remedy suggestions. You can still proceed with your donation.';
    }
});

// Function to get dasha remedy data from form
function getDashaRemedyData() {
    const isDashaRemedy = document.getElementById('is-dasha-remedy').checked;
    
    if (!isDashaRemedy) {
        return null;
    }
    
    const planet = document.getElementById('dasha-planet').value;
    const remedyItemName = document.getElementById('remedy-item-name').value;
    
    if (!planet) {
        return null;
    }
    
    return {
        is_dasha_remedy: true,
        dasha_planet: planet,
        remedy_item_name: remedyItemName || null
    };
}

// Function to pre-fill dasha remedy data from URL parameters (e.g., from recommendations page)
function prefillDashaRemedyFromURL() {
    const urlParams = new URLSearchParams(window.location.search);
    const planet = urlParams.get('dasha_planet');
    const remedyItem = urlParams.get('remedy_item');
    const amount = urlParams.get('amount');
    
    if (planet) {
        // Check the dasha remedy checkbox
        document.getElementById('is-dasha-remedy').checked = true;
        document.getElementById('dasha-remedy-fields').classList.remove('hidden');
        
        // Set the planet
        document.getElementById('dasha-planet').value = planet;
        document.getElementById('dasha-planet').setAttribute('required', 'required');
        
        // Trigger change event to load remedy suggestions
        document.getElementById('dasha-planet').dispatchEvent(new Event('change'));
    }
    
    if (remedyItem) {
        document.getElementById('remedy-item-name').value = decodeURIComponent(remedyItem);
    }
    
    if (amount) {
        document.getElementById('amount').value = amount;
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Pre-fill from URL if parameters are present
    prefillDashaRemedyFromURL();
});

// Export function for use in donation form submission
window.getDashaRemedyData = getDashaRemedyData;
