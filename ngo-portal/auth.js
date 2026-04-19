const API_BASE_URL = 'http://localhost:8000';

async function handleLogin(event) {
    event.preventDefault();
    
    const phone = document.getElementById('phone').value;
    const password = document.getElementById('password').value;
    const errorDiv = document.getElementById('error');
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/ngo/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                phone_number: phone,
                password: password
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Login failed');
        }
        
        // Store token and user info
        localStorage.setItem('ngo_token', data.access_token);
        localStorage.setItem('ngo_id', data.user_id);
        
        // Redirect to dashboard
        window.location.href = 'dashboard.html';
        
    } catch (error) {
        errorDiv.textContent = error.message;
        errorDiv.classList.add('show');
    }
}

async function handleRegister(event) {
    event.preventDefault();
    
    const errorDiv = document.getElementById('error');
    const successDiv = document.getElementById('success');
    
    // Validate cause selection first
    if (!validateCauseSelection()) {
        errorDiv.textContent = 'Please select between 1 and 3 causes';
        errorDiv.classList.add('show');
        return;
    }
    
    // Get selected causes as array of cause codes
    const causesSelect = document.getElementById('causes');
    const selectedCauses = Array.from(causesSelect.selectedOptions).map(option => 
        option.getAttribute('data-code')
    );
    
    // Get form values
    const formData = {
        name: document.getElementById('name').value,
        registration_number: document.getElementById('registration_number').value,
        pan: document.getElementById('pan').value,
        email: document.getElementById('email').value,
        phone_number: document.getElementById('phone_number').value,
        password: document.getElementById('password').value,
        address: document.getElementById('address').value,
        city: document.getElementById('city').value,
        state: document.getElementById('state').value,
        causes: selectedCauses,
        bank_account: {
            account_number: document.getElementById('account_number').value,
            ifsc_code: document.getElementById('ifsc_code').value,
            account_holder_name: document.getElementById('account_holder_name').value,
            bank_name: document.getElementById('bank_name').value,
            branch_name: document.getElementById('branch_name').value
        }
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/ngo/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            if (data.detail && Array.isArray(data.detail)) {
                const errors = data.detail.map(err => `${err.loc.join('.')}: ${err.msg}`).join(', ');
                throw new Error(errors);
            }
            throw new Error(data.detail || 'Registration failed');
        }
        
        successDiv.textContent = 'Registration successful! Your account is pending approval. You can login once approved.';
        successDiv.classList.add('show');
        errorDiv.classList.remove('show');
        
        // Clear form
        event.target.reset();
        
        // Redirect to login after 3 seconds
        setTimeout(() => {
            window.location.href = 'index.html';
        }, 3000);
        
    } catch (error) {
        errorDiv.textContent = error.message;
        errorDiv.classList.add('show');
        successDiv.classList.remove('show');
    }
}

function handleLogout() {
    localStorage.removeItem('ngo_token');
    localStorage.removeItem('ngo_id');
    window.location.href = 'index.html';
}

// Check if user is logged in
function checkAuth() {
    const token = localStorage.getItem('ngo_token');
    if (!token && window.location.pathname.includes('dashboard')) {
        window.location.href = 'index.html';
    }
    if (token && window.location.pathname.includes('index.html')) {
        window.location.href = 'dashboard.html';
    }
}

// Run auth check on page load
checkAuth();
