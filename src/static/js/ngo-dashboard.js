/**
 * NGO Dashboard JavaScript
 */

// Logout handler
document.getElementById('logoutBtn')?.addEventListener('click', async () => {
    await ngoAPI.logout();
});

// Load dashboard data
async function loadDashboard() {
    try {
        // Load NGO profile
        const profile = await ngoAPI.getProfile();
        document.getElementById('ngoName').textContent = profile.name;
        
        // Show verification status
        const statusBadge = document.getElementById('verificationStatus');
        if (profile.status === 'VERIFIED') {
            statusBadge.textContent = '✓ Verified';
            statusBadge.className = 'status-badge status-verified';
        } else if (profile.status === 'PENDING') {
            statusBadge.textContent = '⏳ Pending Verification';
            statusBadge.className = 'status-badge status-pending';
        } else if (profile.status === 'REJECTED') {
            statusBadge.textContent = '✗ Rejected';
            statusBadge.className = 'status-badge status-rejected';
        } else if (profile.status === 'SUSPENDED') {
            statusBadge.textContent = '⚠ Suspended';
            statusBadge.className = 'status-badge status-suspended';
        }

        // Show rating
        document.getElementById('overallRating').textContent = profile.rating.overall.toFixed(1);

        // Load analytics
        const analytics = await ngoAPI.getAnalytics();
        
        // Update stats
        document.getElementById('totalDonations').textContent = 
            `₹${analytics.total_amount?.toLocaleString('en-IN') || 0}`;
        document.getElementById('totalDonors').textContent = 
            analytics.unique_donors || 0;
        document.getElementById('monthlyDonations').textContent = 
            `₹${analytics.monthly_amount?.toLocaleString('en-IN') || 0}`;
        
        // Calculate monthly change
        const monthlyChange = analytics.monthly_change || 0;
        const changeElement = document.getElementById('monthlyChange');
        changeElement.textContent = `${monthlyChange >= 0 ? '+' : ''}${monthlyChange.toFixed(1)}%`;
        changeElement.className = `stat-change ${monthlyChange >= 0 ? 'positive' : 'negative'}`;

        // Load recent donations
        await loadRecentDonations();

        // Load active campaigns
        await loadActiveCampaigns();

    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// Load recent donations
async function loadRecentDonations() {
    try {
        const donations = await ngoAPI.getDonations(5, 0);
        const container = document.getElementById('recentDonations');
        
        if (!donations || donations.length === 0) {
            container.innerHTML = '<p class="text-muted">No donations yet</p>';
            return;
        }

        container.innerHTML = donations.map(donation => `
            <div class="donation-item">
                <div class="donation-info">
                    <strong>₹${donation.amount.toLocaleString('en-IN')}</strong>
                    <span class="text-muted">${new Date(donation.created_at).toLocaleDateString()}</span>
                </div>
                <div class="donation-status status-${donation.status.toLowerCase()}">
                    ${donation.status}
                </div>
            </div>
        `).join('');

    } catch (error) {
        console.error('Error loading donations:', error);
        document.getElementById('recentDonations').innerHTML = 
            '<p class="text-muted">Failed to load donations</p>';
    }
}

// Load active campaigns
async function loadActiveCampaigns() {
    try {
        const campaigns = await ngoAPI.getCampaigns('ACTIVE');
        const container = document.getElementById('activeCampaigns');
        
        if (!campaigns || campaigns.length === 0) {
            container.innerHTML = '<p class="text-muted">No active campaigns</p>';
            return;
        }

        container.innerHTML = campaigns.slice(0, 3).map(campaign => {
            const progress = campaign.goal_amount > 0 
                ? (campaign.raised_amount / campaign.goal_amount * 100).toFixed(1)
                : 0;
            
            return `
                <div class="campaign-item">
                    <h4>${campaign.title}</h4>
                    <div class="campaign-progress">
                        <div class="progress-bar">
                            <div class="progress-fill" style="width: ${Math.min(progress, 100)}%"></div>
                        </div>
                        <div class="progress-text">
                            <span>₹${campaign.raised_amount.toLocaleString('en-IN')}</span>
                            <span>₹${campaign.goal_amount.toLocaleString('en-IN')}</span>
                        </div>
                    </div>
                    <small class="text-muted">${progress}% of goal</small>
                </div>
            `;
        }).join('');

    } catch (error) {
        console.error('Error loading campaigns:', error);
        document.getElementById('activeCampaigns').innerHTML = 
            '<p class="text-muted">Failed to load campaigns</p>';
    }
}

// Initialize dashboard
document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
});
