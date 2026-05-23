/**
 * Planetary Mappings - Single Pane of Glass
 * Shows Planet → Causes → Remedies → NGO mappings
 */

let allPlanetsData = [];

const PLANET_EMOJI = {
    'Sun': '☀️', 'Moon': '🌙', 'Mars': '♂', 'Mercury': '☿',
    'Jupiter': '♃', 'Venus': '♀', 'Saturn': '♄', 'Rahu': '☊', 'Ketu': '☋'
};

const PLANET_SANSKRIT = {
    'Sun': 'Surya', 'Moon': 'Chandra', 'Mars': 'Mangal', 'Mercury': 'Budha',
    'Jupiter': 'Guru', 'Venus': 'Shukra', 'Saturn': 'Shani', 'Rahu': 'Rahu', 'Ketu': 'Ketu'
};

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    const username = localStorage.getItem('admin_username');
    if (username) {
        document.getElementById('adminUsername').textContent = username;
    }
    fetchMappings();
});

/**
 * Fetch all planetary mapping data
 */
async function fetchMappings() {
    const loading = document.getElementById('loading');
    const content = document.getElementById('mappingsContent');
    const noResults = document.getElementById('noResults');
    const summaryCards = document.getElementById('summaryCards');

    try {
        loading.style.display = 'block';
        content.style.display = 'none';
        noResults.style.display = 'none';
        summaryCards.style.display = 'none';

        const response = await fetchWithAuth(`${API_BASE_URL}/api/admin/planets/mappings`);
        if (!response) return;

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch mappings');
        }

        allPlanetsData = data.planets || [];
        loading.style.display = 'none';

        // Show summary
        displaySummary(data);
        summaryCards.style.display = 'grid';

        // Render
        applyFilters();

    } catch (error) {
        loading.style.display = 'none';
        showError(error.message);
    }
}

/**
 * Display summary cards
 */
function displaySummary(data) {
    const container = document.getElementById('summaryCards');
    const totalNGOs = new Set();
    data.planets.forEach(p => {
        p.remedies.forEach(r => {
            r.mapped_ngos.forEach(n => totalNGOs.add(n.ngo_id));
        });
    });

    container.innerHTML = `
        <div class="summary-card">
            <div class="value">${data.total_planets}</div>
            <div class="label">Planets</div>
        </div>
        <div class="summary-card">
            <div class="value">${data.total_remedies}</div>
            <div class="label">Active Remedies</div>
        </div>
        <div class="summary-card">
            <div class="value">${data.total_mappings}</div>
            <div class="label">NGO Mappings</div>
        </div>
        <div class="summary-card">
            <div class="value">${totalNGOs.size}</div>
            <div class="label">Mapped NGOs</div>
        </div>
    `;
}

/**
 * Apply filters and re-render
 */
function applyFilters() {
    const planetFilter = document.getElementById('planetFilter').value;
    const searchText = document.getElementById('searchFilter').value.toLowerCase().trim();
    const onlyMapped = document.getElementById('onlyMapped').checked;

    let filtered = allPlanetsData;

    // Planet filter
    if (planetFilter) {
        filtered = filtered.filter(p => p.planet === planetFilter);
    }

    // Search filter - search across causes, remedy names, NGO names
    if (searchText) {
        filtered = filtered.map(planet => {
            const causesMatch = planet.associated_causes.some(c => c.toLowerCase().includes(searchText));

            const matchedRemedies = planet.remedies.filter(r => {
                const remedyMatch = r.item.toLowerCase().includes(searchText) ||
                    (r.recipient_type && r.recipient_type.toLowerCase().includes(searchText));
                const ngoMatch = r.mapped_ngos.some(n => n.ngo_name.toLowerCase().includes(searchText));
                return remedyMatch || ngoMatch;
            });

            // Include planet if causes match or any remedies match
            if (causesMatch || matchedRemedies.length > 0) {
                return {
                    ...planet,
                    remedies: causesMatch ? planet.remedies : matchedRemedies,
                    remedy_count: causesMatch ? planet.remedy_count : matchedRemedies.length
                };
            }
            return null;
        }).filter(Boolean);
    }

    // Only mapped filter
    if (onlyMapped) {
        filtered = filtered.map(planet => {
            const mappedRemedies = planet.remedies.filter(r => r.mapped_ngos.length > 0);
            if (mappedRemedies.length > 0) {
                return { ...planet, remedies: mappedRemedies, remedy_count: mappedRemedies.length };
            }
            return null;
        }).filter(Boolean);
    }

    renderMappings(filtered);
}

/**
 * Render the mapping sections
 */
function renderMappings(planets) {
    const content = document.getElementById('mappingsContent');
    const noResults = document.getElementById('noResults');

    if (planets.length === 0) {
        content.style.display = 'none';
        noResults.style.display = 'block';
        return;
    }

    noResults.style.display = 'none';
    content.style.display = 'block';
    content.innerHTML = '';

    planets.forEach((planet, index) => {
        const section = createPlanetSection(planet, index === 0);
        content.appendChild(section);
    });
}

/**
 * Create a collapsible planet section
 */
function createPlanetSection(planet, expandByDefault) {
    const section = document.createElement('div');
    section.className = 'planet-section';

    const emoji = PLANET_EMOJI[planet.planet] || '';
    const sanskrit = PLANET_SANSKRIT[planet.planet] || '';
    const totalNGOs = new Set();
    planet.remedies.forEach(r => r.mapped_ngos.forEach(n => totalNGOs.add(n.ngo_id)));

    section.innerHTML = `
        <div class="planet-header-bar" onclick="togglePlanetSection(this)">
            <h2>${emoji} ${planet.planet} (${sanskrit})</h2>
            <div class="planet-stats-inline">
                <span>${planet.associated_causes.length} Causes</span>
                <span>${planet.remedy_count} Remedies</span>
                <span>${totalNGOs.size} NGOs</span>
                <span class="collapse-icon ${expandByDefault ? 'expanded' : ''}">▼</span>
            </div>
        </div>
        <div class="planet-body ${expandByDefault ? 'expanded' : ''}">
            ${planet.description ? `<p style="color:#666; font-size:13px; margin-bottom:15px;">${escapeHtml(planet.description)}</p>` : ''}
            
            <div class="causes-row">
                <div class="section-label">Associated Causes</div>
                ${planet.associated_causes.length > 0
                    ? planet.associated_causes.map(c => `<span class="badge badge-info">${escapeHtml(c)}</span>`).join(' ')
                    : '<span style="color:#999; font-size:13px;">No causes defined</span>'}
            </div>
            
            <div class="section-label" style="margin-top:15px;">Remedies & NGO Mappings</div>
            ${createRemediesTable(planet.remedies)}
        </div>
    `;

    return section;
}

/**
 * Create remedies table with NGO chips
 */
function createRemediesTable(remedies) {
    if (remedies.length === 0) {
        return '<p style="color:#999; font-size:13px; padding:10px;">No active remedies</p>';
    }

    let rows = remedies.map(remedy => {
        const ngosHtml = remedy.mapped_ngos.length > 0
            ? remedy.mapped_ngos.map(ngo => {
                const chipClass = ngo.ngo_status === 'approved' ? '' : 'pending';
                return `<span class="ngo-chip ${chipClass}" 
                    onclick="window.location.href='ngo-detail.html?id=${ngo.ngo_id}'" 
                    title="Reason: ${escapeHtml(ngo.mapping_reason)}&#10;Status: ${ngo.mapping_status}&#10;Mapped: ${formatDate(ngo.mapped_at)}">
                    ${escapeHtml(ngo.ngo_name)}
                </span>`;
            }).join('')
            : '<span class="no-ngo-label">No NGOs mapped</span>';

        return `
            <tr>
                <td>
                    <div style="font-weight:600;">${escapeHtml(remedy.item)}</div>
                    <div style="font-size:11px; color:#888;">${remedy.quantity} ${remedy.unit}${remedy.recipient_type ? ' • ' + escapeHtml(remedy.recipient_type) : ''}</div>
                </td>
                <td style="text-align:right; white-space:nowrap;">₹${Number(remedy.base_price_inr).toLocaleString('en-IN')}</td>
                <td>${ngosHtml}</td>
            </tr>
        `;
    }).join('');

    return `
        <table class="remedies-table">
            <thead>
                <tr>
                    <th style="width:30%;">Remedy Item</th>
                    <th style="width:10%; text-align:right;">Price</th>
                    <th style="width:60%;">Mapped NGOs</th>
                </tr>
            </thead>
            <tbody>${rows}</tbody>
        </table>
    `;
}

/**
 * Toggle planet section expand/collapse
 */
function togglePlanetSection(headerEl) {
    const body = headerEl.nextElementSibling;
    const icon = headerEl.querySelector('.collapse-icon');
    body.classList.toggle('expanded');
    icon.classList.toggle('expanded');
}

/**
 * Escape HTML
 */
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
