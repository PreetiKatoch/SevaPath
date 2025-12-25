/**
 * Dasha Filter Component
 * Planet selector and remedy type filter for NGO search
 * Requirements: 11.2, 11.3
 */

// Planet data with colors and descriptions
const PLANETS = [
    {
        name: 'Sun',
        sanskrit: 'Surya',
        color: '#f59e0b',
        description: 'Leadership, Education, Authority',
        icon: '☀️'
    },
    {
        name: 'Moon',
        sanskrit: 'Chandra',
        color: '#e5e7eb',
        description: 'Healthcare, Women, Children',
        icon: '🌙'
    },
    {
        name: 'Mars',
        sanskrit: 'Mangal',
        color: '#ef4444',
        description: 'Disaster Relief, Emergency',
        icon: '🔴'
    },
    {
        name: 'Mercury',
        sanskrit: 'Budh',
        color: '#10b981',
        description: 'Education, Communication',
        icon: '💚'
    },
    {
        name: 'Jupiter',
        sanskrit: 'Brihaspati',
        color: '#fbbf24',
        description: 'Education, Child Welfare, Religious',
        icon: '🟡'
    },
    {
        name: 'Venus',
        sanskrit: 'Shukra',
        color: '#ec4899',
        description: 'Arts, Culture, Women Empowerment',
        icon: '💗'
    },
    {
        name: 'Saturn',
        sanskrit: 'Shani',
        color: '#6b7280',
        description: 'Labor Welfare, Elderly Care',
        icon: '⚫'
    },
    {
        name: 'Rahu',
        sanskrit: 'Rahu',
        color: '#3b82f6',
        description: 'Technology, Innovation',
        icon: '🔵'
    },
    {
        name: 'Ketu',
        sanskrit: 'Ketu',
        color: '#8b5cf6',
        description: 'Spiritual, Meditation',
        icon: '🟣'
    }
];

/**
 * Render dasha filter component
 * @param {string} containerId - Container element ID
 * @param {Function} onFilterChange - Callback when filter changes
 */
function renderDashaFilter(containerId, onFilterChange) {
    const container = document.getElementById(containerId);
    if (!container) {
        console.error('Dasha filter container not found:', containerId);
        return;
    }

    container.innerHTML = `
        <div class="dasha-filter">
            <div style="margin-bottom: 1.5rem;">
                <h3 style="margin-bottom: 1rem; font-size: 1.125rem;">Filter by Planet (Graha)</h3>
                <div id="planet-selector" style="display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 0.75rem;">
                    ${PLANETS.map(planet => `
                        <button 
                            class="planet-button" 
                            data-planet="${planet.name}"
                            style="
                                padding: 1rem;
                                border: 2px solid var(--border-color);
                                border-radius: 0.5rem;
                                background-color: white;
                                cursor: pointer;
                                transition: all 0.2s;
                                text-align: center;
                            "
                            onmouseover="this.style.borderColor='${planet.color}'; this.style.backgroundColor='${planet.color}15';"
                            onmouseout="if(!this.classList.contains('active')) { this.style.borderColor='var(--border-color)'; this.style.backgroundColor='white'; }"
                        >
                            <div style="font-size: 2rem; margin-bottom: 0.5rem;">${planet.icon}</div>
                            <div style="font-weight: 600; margin-bottom: 0.25rem;">${planet.name}</div>
                            <div style="font-size: 0.75rem; color: var(--text-secondary);">${planet.sanskrit}</div>
                        </button>
                    `).join('')}
                </div>
            </div>

            <div style="margin-bottom: 1.5rem;">
                <h3 style="margin-bottom: 1rem; font-size: 1.125rem;">Remedy Type (Optional)</h3>
                <select id="remedy-type-select" class="form-select">
                    <option value="">All Remedy Types</option>
                    <option value="food_grains">Food Grains</option>
                    <option value="clothing">Clothing</option>
                    <option value="education">Education Materials</option>
                    <option value="medical">Medical Supplies</option>
                    <option value="infrastructure">Infrastructure</option>
                    <option value="other">Other</option>
                </select>
            </div>

            <div id="selected-planet-info" style="display: none; background-color: var(--background); padding: 1rem; border-radius: 0.5rem; margin-bottom: 1rem;">
                <div style="display: flex; justify-content: space-between; align-items: start;">
                    <div>
                        <h4 style="margin: 0 0 0.5rem 0;" id="planet-info-name"></h4>
                        <p style="margin: 0; font-size: 0.875rem; color: var(--text-secondary);" id="planet-info-desc"></p>
                    </div>
                    <button onclick="clearPlanetFilter()" class="btn btn-outline" style="padding: 0.25rem 0.75rem; font-size: 0.875rem;">
                        Clear
                    </button>
                </div>
            </div>

            <div style="display: flex; gap: 1rem;">
                <button onclick="applyDashaFilter()" class="btn btn-primary" style="flex: 1;">
                    Apply Filter
                </button>
                <button onclick="clearAllFilters()" class="btn btn-outline">
                    Clear All
                </button>
            </div>
        </div>
    `;

    // Setup event listeners
    setupPlanetButtons(onFilterChange);
    setupRemedyTypeSelect(onFilterChange);

    // Check URL parameters and pre-select
    const urlParams = new URLSearchParams(window.location.search);
    const planetParam = urlParams.get('dasha_planet');
    if (planetParam) {
        selectPlanet(planetParam);
    }
}

/**
 * Setup planet button click handlers
 * @param {Function} onFilterChange - Callback function
 */
function setupPlanetButtons(onFilterChange) {
    const buttons = document.querySelectorAll('.planet-button');
    buttons.forEach(button => {
        button.addEventListener('click', () => {
            const planet = button.dataset.planet;
            
            // Toggle selection
            if (button.classList.contains('active')) {
                deselectPlanet(button);
            } else {
                // Deselect all others
                buttons.forEach(b => deselectPlanet(b));
                // Select this one
                selectPlanet(planet);
            }
        });
    });
}

/**
 * Select a planet
 * @param {string} planetName - Name of planet to select
 */
function selectPlanet(planetName) {
    const button = document.querySelector(`.planet-button[data-planet="${planetName}"]`);
    if (!button) return;

    const planet = PLANETS.find(p => p.name === planetName);
    if (!planet) return;

    // Update button style
    button.classList.add('active');
    button.style.borderColor = planet.color;
    button.style.backgroundColor = planet.color + '15';
    button.style.fontWeight = '700';

    // Show planet info
    const infoDiv = document.getElementById('selected-planet-info');
    const nameEl = document.getElementById('planet-info-name');
    const descEl = document.getElementById('planet-info-desc');

    if (infoDiv && nameEl && descEl) {
        infoDiv.style.display = 'block';
        nameEl.textContent = `${planet.name} (${planet.sanskrit})`;
        nameEl.style.color = planet.color;
        descEl.textContent = planet.description;
    }

    // Store selection
    window.selectedPlanet = planetName;
}

/**
 * Deselect a planet button
 * @param {HTMLElement} button - Button element
 */
function deselectPlanet(button) {
    button.classList.remove('active');
    button.style.borderColor = 'var(--border-color)';
    button.style.backgroundColor = 'white';
    button.style.fontWeight = '600';

    // Hide planet info
    const infoDiv = document.getElementById('selected-planet-info');
    if (infoDiv) {
        infoDiv.style.display = 'none';
    }

    window.selectedPlanet = null;
}

/**
 * Setup remedy type select handler
 * @param {Function} onFilterChange - Callback function
 */
function setupRemedyTypeSelect(onFilterChange) {
    const select = document.getElementById('remedy-type-select');
    if (select) {
        select.addEventListener('change', () => {
            window.selectedRemedyType = select.value;
        });
    }
}

/**
 * Apply dasha filter
 */
function applyDashaFilter() {
    const planet = window.selectedPlanet;
    const remedyType = window.selectedRemedyType || '';

    if (!planet) {
        showAlert('Please select a planet to filter by', 'warning');
        return;
    }

    // Build URL with filters
    const params = new URLSearchParams(window.location.search);
    params.set('dasha_planet', planet);
    
    if (remedyType) {
        params.set('remedy_type', remedyType);
    } else {
        params.delete('remedy_type');
    }

    // Navigate to search with filters
    window.location.href = `/search?${params.toString()}`;
}

/**
 * Clear planet filter
 */
function clearPlanetFilter() {
    const buttons = document.querySelectorAll('.planet-button');
    buttons.forEach(button => deselectPlanet(button));
    window.selectedPlanet = null;
}

/**
 * Clear all filters
 */
function clearAllFilters() {
    clearPlanetFilter();
    
    const select = document.getElementById('remedy-type-select');
    if (select) {
        select.value = '';
    }
    
    window.selectedRemedyType = null;

    // Remove URL parameters
    const params = new URLSearchParams(window.location.search);
    params.delete('dasha_planet');
    params.delete('remedy_type');

    // Navigate to clean search
    window.location.href = `/search${params.toString() ? '?' + params.toString() : ''}`;
}

/**
 * Get current filter state
 * @returns {Object} Current filter values
 */
function getDashaFilterState() {
    return {
        planet: window.selectedPlanet || null,
        remedyType: window.selectedRemedyType || null
    };
}

/**
 * Render compact dasha filter for search page
 * @param {string} containerId - Container element ID
 */
function renderCompactDashaFilter(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
        <div style="background-color: var(--background); padding: 1rem; border-radius: 0.5rem; margin-bottom: 1rem;">
            <div style="display: flex; align-items: center; gap: 1rem; flex-wrap: wrap;">
                <div style="flex: 1; min-width: 200px;">
                    <label style="font-size: 0.875rem; font-weight: 600; margin-bottom: 0.5rem; display: block;">
                        Filter by Planet
                    </label>
                    <select id="compact-planet-select" class="form-select">
                        <option value="">All Planets</option>
                        ${PLANETS.map(p => `<option value="${p.name}">${p.icon} ${p.name} (${p.sanskrit})</option>`).join('')}
                    </select>
                </div>
                <div style="flex: 1; min-width: 200px;">
                    <label style="font-size: 0.875rem; font-weight: 600; margin-bottom: 0.5rem; display: block;">
                        Remedy Type
                    </label>
                    <select id="compact-remedy-select" class="form-select">
                        <option value="">All Types</option>
                        <option value="food_grains">Food Grains</option>
                        <option value="clothing">Clothing</option>
                        <option value="education">Education Materials</option>
                        <option value="medical">Medical Supplies</option>
                        <option value="infrastructure">Infrastructure</option>
                        <option value="other">Other</option>
                    </select>
                </div>
                <div style="padding-top: 1.5rem;">
                    <button onclick="applyCompactFilter()" class="btn btn-primary">Apply</button>
                </div>
            </div>
        </div>
    `;

    // Pre-select from URL
    const urlParams = new URLSearchParams(window.location.search);
    const planetSelect = document.getElementById('compact-planet-select');
    const remedySelect = document.getElementById('compact-remedy-select');

    if (planetSelect && urlParams.get('dasha_planet')) {
        planetSelect.value = urlParams.get('dasha_planet');
    }
    if (remedySelect && urlParams.get('remedy_type')) {
        remedySelect.value = urlParams.get('remedy_type');
    }
}

/**
 * Apply compact filter
 */
function applyCompactFilter() {
    const planetSelect = document.getElementById('compact-planet-select');
    const remedySelect = document.getElementById('compact-remedy-select');

    const params = new URLSearchParams(window.location.search);

    if (planetSelect && planetSelect.value) {
        params.set('dasha_planet', planetSelect.value);
    } else {
        params.delete('dasha_planet');
    }

    if (remedySelect && remedySelect.value) {
        params.set('remedy_type', remedySelect.value);
    } else {
        params.delete('remedy_type');
    }

    window.location.href = `/search?${params.toString()}`;
}

// Initialize global variables
window.selectedPlanet = null;
window.selectedRemedyType = null;
