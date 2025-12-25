/**
 * Birth Details Form Component
 * Handles birth details input for Vedic astrology calculations
 * Requirements: 1.1
 */

// Set max date to today
document.addEventListener('DOMContentLoaded', () => {
    const dateInput = document.getElementById('date-of-birth');
    const today = new Date().toISOString().split('T')[0];
    dateInput.setAttribute('max', today);
});

// Place autocomplete suggestions (common Indian cities)
const commonPlaces = [
    'Mumbai, Maharashtra, India',
    'Delhi, India',
    'Bangalore, Karnataka, India',
    'Hyderabad, Telangana, India',
    'Chennai, Tamil Nadu, India',
    'Kolkata, West Bengal, India',
    'Pune, Maharashtra, India',
    'Ahmedabad, Gujarat, India',
    'Jaipur, Rajasthan, India',
    'Lucknow, Uttar Pradesh, India',
    'Chandigarh, India',
    'Bhopal, Madhya Pradesh, India',
    'Patna, Bihar, India',
    'Indore, Madhya Pradesh, India',
    'Nagpur, Maharashtra, India',
    'Surat, Gujarat, India',
    'Vadodara, Gujarat, India',
    'Coimbatore, Tamil Nadu, India',
    'Kochi, Kerala, India',
    'Thiruvananthapuram, Kerala, India'
];

// Setup place autocomplete
const placeInput = document.getElementById('place-of-birth');
const datalist = document.getElementById('place-suggestions');

placeInput.addEventListener('input', (e) => {
    const value = e.target.value.toLowerCase();
    datalist.innerHTML = '';
    
    if (value.length >= 2) {
        const matches = commonPlaces.filter(place => 
            place.toLowerCase().includes(value)
        );
        
        matches.slice(0, 10).forEach(place => {
            const option = document.createElement('option');
            option.value = place;
            datalist.appendChild(option);
        });
    }
});

// Load existing birth details if available
async function loadExistingBirthDetails() {
    try {
        const response = await fetch('/api/donors/me/birth-details', {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            
            // Populate form with existing data
            document.getElementById('date-of-birth').value = data.date_of_birth;
            document.getElementById('time-of-birth').value = data.time_of_birth;
            document.getElementById('place-of-birth').value = data.place_of_birth;
            
            // Show current details section
            document.getElementById('current-details').style.display = 'block';
            document.getElementById('current-dob').textContent = formatDate(data.date_of_birth);
            document.getElementById('current-tob').textContent = formatTime(data.time_of_birth);
            document.getElementById('current-pob').textContent = data.place_of_birth;
            
            if (data.dasha_last_calculated) {
                document.getElementById('current-calculated').textContent = formatDate(data.dasha_last_calculated);
            } else {
                document.getElementById('current-calculated').textContent = 'Not yet calculated';
            }
        }
    } catch (error) {
        // Birth details not found - this is okay for first-time users
        console.log('No existing birth details found');
    }
}

// Format time for display (convert 24h to 12h format)
function formatTime(timeString) {
    const [hours, minutes] = timeString.split(':');
    const hour = parseInt(hours);
    const ampm = hour >= 12 ? 'PM' : 'AM';
    const displayHour = hour % 12 || 12;
    return `${displayHour}:${minutes} ${ampm}`;
}

// Handle form submission
document.getElementById('birth-details-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const submitBtn = e.target.querySelector('button[type="submit"]');
    const hideLoading = showLoading(submitBtn);
    
    try {
        // Get form values
        const dateOfBirth = document.getElementById('date-of-birth').value;
        const timeOfBirth = document.getElementById('time-of-birth').value;
        const placeOfBirth = document.getElementById('place-of-birth').value;
        
        // Validate date is not in future
        const birthDate = new Date(dateOfBirth);
        const today = new Date();
        today.setHours(0, 0, 0, 0);
        
        if (birthDate > today) {
            showAlert('Date of birth cannot be in the future', 'error');
            hideLoading();
            return;
        }
        
        // Validate date is not before 1900
        if (birthDate.getFullYear() < 1900) {
            showAlert('Date of birth cannot be before 1900', 'error');
            hideLoading();
            return;
        }
        
        // Prepare request data
        const requestData = {
            date_of_birth: dateOfBirth,
            time_of_birth: timeOfBirth,
            place_of_birth: placeOfBirth
        };
        
        // Send to API
        const response = await fetch('/api/donors/me/birth-details', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
            },
            body: JSON.stringify(requestData)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to save birth details');
        }
        
        const data = await response.json();
        
        showAlert('Birth details saved successfully! Your dasha periods are being calculated.', 'success');
        
        // Reload existing details
        await loadExistingBirthDetails();
        
        // Redirect to dashboard after 2 seconds
        setTimeout(() => {
            window.location.href = '/dashboard';
        }, 2000);
        
    } catch (error) {
        console.error('Error saving birth details:', error);
        showAlert(error.message || 'Failed to save birth details. Please try again.', 'error');
    } finally {
        hideLoading();
    }
});

// Handle cancel button
document.getElementById('cancel-btn').addEventListener('click', () => {
    window.location.href = '/dashboard';
});

// Check authentication and load existing details
if (!isAuthenticated()) {
    window.location.href = '/login';
} else {
    loadExistingBirthDetails();
}
