const API_BASE_URL = 'http://localhost:8000';

async function fetchWithAuth(url, options = {}) {
    const token = localStorage.getItem('ngo_token');
    
    if (!token) {
        window.location.href = 'index.html';
        return;
    }
    
    const headers = {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
        ...options.headers
    };
    
    const response = await fetch(url, {
        ...options,
        headers
    });
    
    if (response.status === 401) {
        localStorage.removeItem('ngo_token');
        localStorage.removeItem('ngo_id');
        window.location.href = 'index.html';
        return;
    }
    
    return response;
}

async function loadNGOProfile() {
    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/ngo/me`);
        const ngo = await response.json();
        
        // Update NGO name in navbar
        document.getElementById('ngoName').textContent = ngo.name;
        
        // Update status
        document.getElementById('ngoStatus').textContent = ngo.status.toUpperCase();
        
        // Display profile info
        const profileInfo = document.getElementById('profileInfo');
        profileInfo.innerHTML = `
            <p><strong>Name:</strong> ${ngo.name}</p>
            <p><strong>Registration Number:</strong> ${ngo.registration_number}</p>
            <p><strong>Email:</strong> ${ngo.email}</p>
            <p><strong>Phone:</strong> ${ngo.phone_number}</p>
            <p><strong>Address:</strong> ${ngo.address}, ${ngo.city}, ${ngo.state}</p>
            <p><strong>Causes:</strong> ${ngo.causes.join(', ')}</p>
            <p><strong>Status:</strong> ${ngo.status}</p>
            <p><strong>Rating:</strong> ${ngo.rating.overall.toFixed(1)}/5.0</p>
        `;
        
    } catch (error) {
        console.error('Error loading profile:', error);
    }
}

async function loadDonations() {
    try {
        const response = await fetchWithAuth(`${API_BASE_URL}/api/donations/ngo/me?limit=10`);
        const data = await response.json();
        
        const donations = data.donations || [];
        
        // Update total donations count
        document.getElementById('totalDonations').textContent = data.total_count || 0;
        
        // Calculate total amount
        const totalAmount = donations.reduce((sum, d) => sum + d.amount, 0);
        document.getElementById('totalAmount').textContent = `₹${totalAmount.toLocaleString()}`;
        
        // Display donations table
        const donationsList = document.getElementById('donationsList');
        
        if (donations.length === 0) {
            donationsList.innerHTML = '<p>No donations received yet.</p>';
            return;
        }
        
        const table = `
            <table>
                <thead>
                    <tr>
                        <th>Date</th>
                        <th>Donor</th>
                        <th>Amount</th>
                        <th>Status</th>
                        <th>Anonymous</th>
                    </tr>
                </thead>
                <tbody>
                    ${donations.map(d => `
                        <tr>
                            <td>${new Date(d.created_at).toLocaleDateString()}</td>
                            <td>${d.is_anonymous ? 'Anonymous' : d.donor_id}</td>
                            <td>₹${d.amount.toLocaleString()}</td>
                            <td>${d.status}</td>
                            <td>${d.is_anonymous ? 'Yes' : 'No'}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
        
        donationsList.innerHTML = table;
        
    } catch (error) {
        console.error('Error loading donations:', error);
        document.getElementById('donationsList').innerHTML = '<p>Error loading donations.</p>';
    }
}

async function loadCampaigns() {
    try {
        const ngoId = localStorage.getItem('ngo_id');
        const response = await fetchWithAuth(`${API_BASE_URL}/api/campaigns?ngo_id=${ngoId}`);
        const data = await response.json();
        const campaigns = data.campaigns || [];

        // Update active campaigns count
        const activeCampaigns = campaigns.filter(c => c.status === 'active').length;
        document.getElementById('activeCampaigns').textContent = activeCampaigns;
        
    } catch (error) {
        console.error('Error loading campaigns:', error);
        document.getElementById('activeCampaigns').textContent = '0';
    }
}

function handleLogout() {
    localStorage.removeItem('ngo_token');
    localStorage.removeItem('ngo_id');
    window.location.href = 'index.html';
}

// Load all data on page load
document.addEventListener('DOMContentLoaded', () => {
    loadNGOProfile();
    loadDonations();
    loadCampaigns();
});
