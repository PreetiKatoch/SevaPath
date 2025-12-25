/**
 * Recommendation Cards Component
 * Displays remedy recommendations with matching NGOs and auspicious dates
 * Requirements: 3.3, 3.4, 3.6
 */

/**
 * Fetch and display remedy recommendations
 * @param {string} containerId - ID of the container element
 */
async function displayRecommendations(containerId) {
    const container = document.getElementById(containerId);
    if (!container) {
        console.error('Recommendations container not found:', containerId);
        return;
    }

    try {
        // Show loading state
        container.innerHTML = `
            <div class="text-center p-3">
                <div class="loading" style="width: 40px; height: 40px; border-width: 4px;"></div>
                <p style="margin-top: 1rem; color: var(--text-secondary);">Loading recommendations...</p>
            </div>
        `;

        // Fetch recommendations
        const response = await fetch('/api/dasha/recommendations', {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
            }
        });

        if (response.status === 404) {
            // No birth details or no recommendations
            container.innerHTML = `
                <div style="text-align: center; padding: 2rem;">
                    <svg style="width: 64px; height: 64px; color: var(--text-secondary); margin-bottom: 1rem;" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
                    </svg>
                    <h3 style="margin-bottom: 0.5rem;">No Recommendations Available</h3>
                    <p style="color: var(--text-secondary); margin-bottom: 1.5rem;">
                        Add your birth details to receive personalized donation recommendations based on your planetary periods.
                    </p>
                    <a href="/birth-details" class="btn btn-primary">Add Birth Details</a>
                </div>
            `;
            return;
        }

        if (!response.ok) {
            throw new Error('Failed to fetch recommendations');
        }

        const data = await response.json();
        const recommendations = data.recommendations || data;

        if (!recommendations || recommendations.length === 0) {
            container.innerHTML = `
                <div style="text-align: center; padding: 2rem;">
                    <p style="color: var(--text-secondary);">No active recommendations at this time.</p>
                    <button onclick="refreshRecommendations('${containerId}')" class="btn btn-primary" style="margin-top: 1rem;">
                        Generate Recommendations
                    </button>
                </div>
            `;
            return;
        }

        // Display recommendations
        container.innerHTML = recommendations.map(rec => createRecommendationCard(rec)).join('');

    } catch (error) {
        console.error('Error loading recommendations:', error);
        container.innerHTML = `
            <div style="text-align: center; padding: 2rem;">
                <p style="color: var(--danger-color);">Failed to load recommendations</p>
                <button onclick="displayRecommendations('${containerId}')" class="btn btn-outline" style="margin-top: 1rem;">
                    Retry
                </button>
            </div>
        `;
    }
}

/**
 * Create HTML for a single recommendation card
 * @param {Object} recommendation - Recommendation data
 * @returns {string} HTML string
 */
function createRecommendationCard(recommendation) {
    const {
        id,
        mahadasha_planet,
        antardasha_planet,
        remedy_item,
        equivalent_amount,
        currency,
        recommended_cause,
        description,
        auspicious_dates,
        matching_ngos,
        priority
    } = recommendation;

    // Determine planet color
    const planetColor = getPlanetColor(antardasha_planet || mahadasha_planet);

    return `
        <div class="card" style="margin-bottom: 1.5rem; border-left: 4px solid ${planetColor};">
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 1rem;">
                <div>
                    <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
                        <span style="background-color: ${planetColor}; color: white; padding: 0.25rem 0.75rem; border-radius: 1rem; font-size: 0.875rem; font-weight: 600;">
                            ${antardasha_planet || mahadasha_planet}
                        </span>
                        ${priority === 1 ? '<span style="background-color: #fbbf24; color: #92400e; padding: 0.25rem 0.75rem; border-radius: 1rem; font-size: 0.875rem; font-weight: 600;">Priority</span>' : ''}
                    </div>
                    <h3 style="margin: 0; font-size: 1.25rem;">${remedy_item.name}</h3>
                    <p style="color: var(--text-secondary); margin: 0.25rem 0 0 0; font-size: 0.875rem;">
                        ${remedy_item.quantity} ${remedy_item.unit} • ${recommended_cause}
                    </p>
                </div>
                <div style="text-align: right;">
                    <p style="font-size: 1.75rem; font-weight: bold; color: var(--primary-color); margin: 0;">
                        ${formatCurrency(equivalent_amount)}
                    </p>
                    <p style="font-size: 0.75rem; color: var(--text-secondary); margin: 0;">
                        Equivalent Amount
                    </p>
                </div>
            </div>

            ${description ? `
                <div style="background-color: var(--background); padding: 1rem; border-radius: 0.375rem; margin-bottom: 1rem;">
                    <p style="margin: 0; font-size: 0.875rem; line-height: 1.5; color: var(--text-secondary);">
                        ${description}
                    </p>
                </div>
            ` : ''}

            ${auspicious_dates && auspicious_dates.length > 0 ? `
                <div style="margin-bottom: 1rem;">
                    <p style="font-size: 0.875rem; font-weight: 600; margin-bottom: 0.5rem;">
                        <svg style="width: 16px; height: 16px; display: inline; vertical-align: text-bottom;" fill="currentColor" viewBox="0 0 20 20">
                            <path fill-rule="evenodd" d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z" clip-rule="evenodd"></path>
                        </svg>
                        Auspicious Dates:
                    </p>
                    <div style="display: flex; gap: 0.5rem; flex-wrap: wrap;">
                        ${auspicious_dates.slice(0, 5).map(date => `
                            <span style="background-color: #dbeafe; color: #1e40af; padding: 0.25rem 0.75rem; border-radius: 0.25rem; font-size: 0.875rem;">
                                ${formatDate(date)}
                            </span>
                        `).join('')}
                    </div>
                </div>
            ` : ''}

            ${matching_ngos && matching_ngos.length > 0 ? `
                <div style="margin-bottom: 1rem;">
                    <p style="font-size: 0.875rem; font-weight: 600; margin-bottom: 0.5rem;">
                        <svg style="width: 16px; height: 16px; display: inline; vertical-align: text-bottom;" fill="currentColor" viewBox="0 0 20 20">
                            <path d="M10.394 2.08a1 1 0 00-.788 0l-7 3a1 1 0 000 1.84L5.25 8.051a.999.999 0 01.356-.257l4-1.714a1 1 0 11.788 1.838L7.667 9.088l1.94.831a1 1 0 00.787 0l7-3a1 1 0 000-1.838l-7-3zM3.31 9.397L5 10.12v4.102a8.969 8.969 0 00-1.05-.174 1 1 0 01-.89-.89 11.115 11.115 0 01.25-3.762zM9.3 16.573A9.026 9.026 0 007 14.935v-3.957l1.818.78a3 3 0 002.364 0l5.508-2.361a11.026 11.026 0 01.25 3.762 1 1 0 01-.89.89 8.968 8.968 0 00-5.35 2.524 1 1 0 01-1.4 0zM6 18a1 1 0 001-1v-2.065a8.935 8.935 0 00-2-.712V17a1 1 0 001 1z"></path>
                        </svg>
                        Matching NGOs (${matching_ngos.length}):
                    </p>
                    <div id="ngos-${id}" style="font-size: 0.875rem; color: var(--text-secondary);">
                        Loading NGO details...
                    </div>
                </div>
            ` : ''}

            <div style="display: flex; gap: 1rem;">
                <button onclick="donateFromRecommendation('${id}', ${equivalent_amount}, '${recommended_cause}')" class="btn btn-primary" style="flex: 1;">
                    Donate Now
                </button>
                <button onclick="viewMatchingNGOs('${recommended_cause}', '${antardasha_planet || mahadasha_planet}')" class="btn btn-outline">
                    Browse NGOs
                </button>
            </div>
        </div>
    `;
}

/**
 * Get color for planet
 * @param {string} planet - Planet name
 * @returns {string} Hex color code
 */
function getPlanetColor(planet) {
    const colors = {
        'Sun': '#f59e0b',
        'Moon': '#e5e7eb',
        'Mars': '#ef4444',
        'Mercury': '#10b981',
        'Jupiter': '#fbbf24',
        'Venus': '#ec4899',
        'Saturn': '#6b7280',
        'Rahu': '#3b82f6',
        'Ketu': '#8b5cf6'
    };
    return colors[planet] || '#667eea';
}

/**
 * Refresh recommendations
 * @param {string} containerId - Container ID to refresh
 */
async function refreshRecommendations(containerId) {
    try {
        showAlert('Generating new recommendations...', 'info');

        const response = await fetch('/api/dasha/recommendations/refresh', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
            }
        });

        if (!response.ok) {
            throw new Error('Failed to refresh recommendations');
        }

        showAlert('Recommendations refreshed successfully', 'success');
        await displayRecommendations(containerId);

    } catch (error) {
        console.error('Error refreshing recommendations:', error);
        showAlert('Failed to refresh recommendations: ' + error.message, 'error');
    }
}

/**
 * Navigate to donation page with pre-filled data
 * @param {string} recommendationId - Recommendation ID
 * @param {number} amount - Suggested amount
 * @param {string} cause - Recommended cause
 */
function donateFromRecommendation(recommendationId, amount, cause) {
    // Store recommendation context in session storage
    sessionStorage.setItem('donation_context', JSON.stringify({
        recommendation_id: recommendationId,
        suggested_amount: amount,
        cause: cause,
        from_recommendation: true
    }));

    // Navigate to search page with cause filter
    window.location.href = `/search?cause=${encodeURIComponent(cause)}`;
}

/**
 * View NGOs matching the recommendation
 * @param {string} cause - Cause to filter by
 * @param {string} planet - Planet to filter by
 */
function viewMatchingNGOs(cause, planet) {
    window.location.href = `/search?cause=${encodeURIComponent(cause)}&dasha_planet=${encodeURIComponent(planet)}`;
}

/**
 * Load NGO details for a recommendation
 * @param {string} recommendationId - Recommendation ID
 * @param {Array} ngoIds - Array of NGO IDs
 */
async function loadNGOsForRecommendation(recommendationId, ngoIds) {
    const container = document.getElementById(`ngos-${recommendationId}`);
    if (!container || !ngoIds || ngoIds.length === 0) return;

    try {
        const ngos = await Promise.all(
            ngoIds.slice(0, 3).map(id => api.getNGO(id).catch(() => null))
        );

        const validNGOs = ngos.filter(ngo => ngo !== null);

        if (validNGOs.length === 0) {
            container.innerHTML = '<p style="margin: 0;">No matching NGOs found</p>';
            return;
        }

        container.innerHTML = validNGOs.map(ngo => `
            <div style="padding: 0.5rem; background-color: var(--background); border-radius: 0.25rem; margin-bottom: 0.5rem;">
                <a href="/donate?ngo_id=${ngo.id}" style="font-weight: 600; color: var(--primary-color); text-decoration: none;">
                    ${ngo.name}
                </a>
                <p style="margin: 0.25rem 0 0 0; font-size: 0.75rem; color: var(--text-secondary);">
                    ${ngo.city}, ${ngo.state}
                </p>
            </div>
        `).join('');

        if (ngoIds.length > 3) {
            container.innerHTML += `
                <p style="margin: 0.5rem 0 0 0; font-size: 0.75rem;">
                    <a href="/search?cause=${encodeURIComponent(ngo.primary_cause)}" style="color: var(--primary-color);">
                        View ${ngoIds.length - 3} more NGOs →
                    </a>
                </p>
            `;
        }

    } catch (error) {
        console.error('Error loading NGOs:', error);
        container.innerHTML = '<p style="margin: 0; color: var(--danger-color);">Failed to load NGOs</p>';
    }
}

/**
 * Display compact recommendations widget for dashboard
 * @param {string} containerId - Container ID
 * @param {number} limit - Maximum number of recommendations to show
 */
async function displayRecommendationsWidget(containerId, limit = 3) {
    const container = document.getElementById(containerId);
    if (!container) return;

    try {
        const response = await fetch('/api/dasha/recommendations', {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
            }
        });

        if (response.status === 404) {
            container.innerHTML = `
                <p style="text-align: center; color: var(--text-secondary); margin: 1rem 0;">
                    Add birth details to see recommendations
                </p>
            `;
            return;
        }

        if (!response.ok) throw new Error('Failed to fetch');

        const data = await response.json();
        const recommendations = (data.recommendations || data).slice(0, limit);

        if (recommendations.length === 0) {
            container.innerHTML = `
                <p style="text-align: center; color: var(--text-secondary); margin: 1rem 0;">
                    No recommendations available
                </p>
            `;
            return;
        }

        container.innerHTML = recommendations.map(rec => `
            <div style="padding: 1rem; background-color: var(--background); border-radius: 0.375rem; margin-bottom: 0.75rem; border-left: 3px solid ${getPlanetColor(rec.antardasha_planet || rec.mahadasha_planet)};">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div style="flex: 1;">
                        <p style="font-weight: 600; margin: 0 0 0.25rem 0;">${rec.remedy_item.name}</p>
                        <p style="font-size: 0.75rem; color: var(--text-secondary); margin: 0;">
                            ${rec.antardasha_planet || rec.mahadasha_planet} • ${rec.recommended_cause}
                        </p>
                    </div>
                    <div style="text-align: right;">
                        <p style="font-weight: bold; color: var(--primary-color); margin: 0;">
                            ${formatCurrency(rec.equivalent_amount)}
                        </p>
                    </div>
                </div>
            </div>
        `).join('') + `
            <a href="/recommendations" class="btn btn-outline" style="width: 100%; margin-top: 0.5rem;">
                View All Recommendations
            </a>
        `;

    } catch (error) {
        console.error('Error loading recommendations widget:', error);
        container.innerHTML = `
            <p style="text-align: center; color: var(--text-secondary); margin: 1rem 0;">
                Unable to load recommendations
            </p>
        `;
    }
}
