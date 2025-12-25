/**
 * Dasha Display Component
 * Shows current Mahadasha and Antardasha periods with descriptions
 * Requirements: 4.1, 4.2
 */

/**
 * Fetch and display donor's current dasha information
 * @param {string} containerId - ID of the container element
 */
async function displayDashaInfo(containerId) {
    const container = document.getElementById(containerId);
    if (!container) {
        console.error('Dasha display container not found:', containerId);
        return;
    }

    try {
        // Show loading state
        container.innerHTML = `
            <div class="text-center p-3">
                <div class="loading" style="width: 40px; height: 40px; border-width: 4px;"></div>
                <p style="margin-top: 1rem; color: var(--text-secondary);">Loading dasha information...</p>
            </div>
        `;

        // Fetch dasha information
        const response = await fetch('/api/donors/me/dasha', {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
            }
        });

        if (response.status === 404) {
            // Birth details not provided
            container.innerHTML = `
                <div style="text-align: center; padding: 2rem;">
                    <svg style="width: 64px; height: 64px; color: var(--text-secondary); margin-bottom: 1rem;" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                    </svg>
                    <h3 style="margin-bottom: 0.5rem;">Birth Details Required</h3>
                    <p style="color: var(--text-secondary); margin-bottom: 1.5rem;">
                        Add your birth details to see your current planetary periods and get personalized donation recommendations.
                    </p>
                    <a href="/birth-details" class="btn btn-primary">Add Birth Details</a>
                </div>
            `;
            return;
        }

        if (!response.ok) {
            throw new Error('Failed to fetch dasha information');
        }

        const data = await response.json();
        
        // Display dasha information
        container.innerHTML = createDashaDisplay(data);

    } catch (error) {
        console.error('Error loading dasha info:', error);
        container.innerHTML = `
            <div style="text-align: center; padding: 2rem;">
                <p style="color: var(--danger-color);">Failed to load dasha information</p>
                <button onclick="displayDashaInfo('${containerId}')" class="btn btn-outline" style="margin-top: 1rem;">
                    Retry
                </button>
            </div>
        `;
    }
}

/**
 * Create HTML for dasha display
 * @param {Object} dashaData - Dasha information from API
 * @returns {string} HTML string
 */
function createDashaDisplay(dashaData) {
    const { mahadasha, antardasha, calculated_at } = dashaData;

    return `
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem;">
            <!-- Mahadasha Card -->
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 1.5rem; border-radius: 0.5rem; color: white;">
                <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                    <svg style="width: 24px; height: 24px; margin-right: 0.5rem;" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M10 2a1 1 0 011 1v1.323l3.954 1.582 1.599-.8a1 1 0 01.894 1.79l-1.233.616 1.738 5.42a1 1 0 01-.285 1.05A3.989 3.989 0 0115 15a3.989 3.989 0 01-2.667-1.019 1 1 0 01-.285-1.05l1.738-5.42-1.233-.617a1 1 0 01.894-1.788l1.599.799L11 4.323V3a1 1 0 011-1zm-5.5 9.5A1.5 1.5 0 003 13v2a1.5 1.5 0 003 0v-2a1.5 1.5 0 00-1.5-1.5zM15 13a1.5 1.5 0 00-1.5 1.5v2a1.5 1.5 0 003 0v-2A1.5 1.5 0 0015 13z"></path>
                    </svg>
                    <h3 style="margin: 0; font-size: 0.875rem; opacity: 0.9;">MAHADASHA (Major Period)</h3>
                </div>
                <p style="font-size: 1.75rem; font-weight: bold; margin: 0.5rem 0;">${mahadasha.planet}</p>
                <p style="font-size: 0.875rem; opacity: 0.9; margin: 0.5rem 0;">
                    ${formatDate(mahadasha.start_date)} - ${formatDate(mahadasha.end_date)}
                </p>
                ${mahadasha.description ? `
                    <p style="font-size: 0.875rem; margin-top: 1rem; opacity: 0.95; line-height: 1.5;">
                        ${mahadasha.description}
                    </p>
                ` : ''}
            </div>

            <!-- Antardasha Card -->
            <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); padding: 1.5rem; border-radius: 0.5rem; color: white;">
                <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                    <svg style="width: 24px; height: 24px; margin-right: 0.5rem;" fill="currentColor" viewBox="0 0 20 20">
                        <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clip-rule="evenodd"></path>
                    </svg>
                    <h3 style="margin: 0; font-size: 0.875rem; opacity: 0.9;">ANTARDASHA (Sub-Period)</h3>
                </div>
                <p style="font-size: 1.75rem; font-weight: bold; margin: 0.5rem 0;">${antardasha.planet}</p>
                <p style="font-size: 0.875rem; opacity: 0.9; margin: 0.5rem 0;">
                    ${formatDate(antardasha.start_date)} - ${formatDate(antardasha.end_date)}
                </p>
                ${antardasha.description ? `
                    <p style="font-size: 0.875rem; margin-top: 1rem; opacity: 0.95; line-height: 1.5;">
                        ${antardasha.description}
                    </p>
                ` : ''}
            </div>
        </div>

        <div style="margin-top: 1rem; padding: 1rem; background-color: var(--background); border-radius: 0.375rem; font-size: 0.875rem; color: var(--text-secondary);">
            <p style="margin: 0;">
                <strong>Last Calculated:</strong> ${formatDateTime(calculated_at)}
            </p>
            <p style="margin: 0.5rem 0 0 0;">
                Your dasha periods are automatically recalculated every 30 days to ensure accuracy.
            </p>
        </div>

        <div style="margin-top: 1rem; text-align: center;">
            <a href="/recommendations" class="btn btn-primary">View Remedy Recommendations</a>
        </div>
    `;
}

/**
 * Create compact dasha display for dashboard widget
 * @param {string} containerId - ID of the container element
 */
async function displayDashaWidget(containerId) {
    const container = document.getElementById(containerId);
    if (!container) {
        console.error('Dasha widget container not found:', containerId);
        return;
    }

    try {
        const response = await fetch('/api/donors/me/dasha', {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
            }
        });

        if (response.status === 404) {
            // Birth details not provided - show CTA
            container.innerHTML = `
                <div style="text-align: center; padding: 1.5rem;">
                    <p style="color: var(--text-secondary); margin-bottom: 1rem;">
                        Add your birth details to unlock personalized donation recommendations
                    </p>
                    <a href="/birth-details" class="btn btn-primary">Add Birth Details</a>
                </div>
            `;
            return;
        }

        if (!response.ok) {
            throw new Error('Failed to fetch dasha information');
        }

        const data = await response.json();
        
        // Display compact widget
        container.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <div style="flex: 1;">
                    <p style="font-size: 0.75rem; color: var(--text-secondary); margin: 0;">MAHADASHA</p>
                    <p style="font-size: 1.25rem; font-weight: bold; margin: 0.25rem 0; color: #667eea;">${data.mahadasha.planet}</p>
                    <p style="font-size: 0.75rem; color: var(--text-secondary); margin: 0;">
                        Until ${formatDate(data.mahadasha.end_date)}
                    </p>
                </div>
                <div style="width: 1px; height: 60px; background-color: var(--border-color);"></div>
                <div style="flex: 1; text-align: right;">
                    <p style="font-size: 0.75rem; color: var(--text-secondary); margin: 0;">ANTARDASHA</p>
                    <p style="font-size: 1.25rem; font-weight: bold; margin: 0.25rem 0; color: #f5576c;">${data.antardasha.planet}</p>
                    <p style="font-size: 0.75rem; color: var(--text-secondary); margin: 0;">
                        Until ${formatDate(data.antardasha.end_date)}
                    </p>
                </div>
            </div>
            <a href="/dasha" class="btn btn-outline" style="width: 100%;">View Full Details</a>
        `;

    } catch (error) {
        console.error('Error loading dasha widget:', error);
        container.innerHTML = `
            <p style="color: var(--text-secondary); text-align: center;">Unable to load dasha information</p>
        `;
    }
}

/**
 * Format datetime for display
 * @param {string} dateTimeString - ISO datetime string
 * @returns {string} Formatted datetime
 */
function formatDateTime(dateTimeString) {
    const date = new Date(dateTimeString);
    return date.toLocaleString('en-IN', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}
