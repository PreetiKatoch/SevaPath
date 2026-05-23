/**
 * Planets Information Page Logic
 * Displays information about the 9 Navagraha planets
 */

// Planet descriptions and Sanskrit names
const PLANET_INFO = {
    'Sun': {
        sanskrit: 'Surya',
        description: 'The Sun represents the soul, vitality, and authority. It governs leadership, confidence, and self-expression.'
    },
    'Moon': {
        sanskrit: 'Chandra',
        description: 'The Moon represents the mind, emotions, and nurturing. It governs intuition, feelings, and maternal energy.'
    },
    'Mars': {
        sanskrit: 'Mangal',
        description: 'Mars represents energy, courage, and action. It governs strength, determination, and warrior spirit.'
    },
    'Mercury': {
        sanskrit: 'Budha',
        description: 'Mercury represents intellect, communication, and commerce. It governs learning, speech, and analytical thinking.'
    },
    'Jupiter': {
        sanskrit: 'Guru',
        description: 'Jupiter represents wisdom, expansion, and spirituality. It governs knowledge, teaching, and good fortune.'
    },
    'Venus': {
        sanskrit: 'Shukra',
        description: 'Venus represents love, beauty, and luxury. It governs relationships, art, and material comforts.'
    },
    'Saturn': {
        sanskrit: 'Shani',
        description: 'Saturn represents discipline, karma, and limitations. It governs responsibility, hard work, and life lessons.'
    },
    'Rahu': {
        sanskrit: 'Rahu',
        description: 'Rahu represents desires, illusions, and worldly attachments. It governs ambition, innovation, and unconventional paths.'
    },
    'Ketu': {
        sanskrit: 'Ketu',
        description: 'Ketu represents spirituality, detachment, and liberation. It governs moksha, intuition, and past life karma.'
    }
};

// Initialize page
document.addEventListener('DOMContentLoaded', function() {
    // Display admin username
    const username = localStorage.getItem('admin_username');
    if (username) {
        document.getElementById('adminUsername').textContent = username;
    }
    
    // Load planets data
    fetchPlanets();
});

/**
 * Fetch planets information from API
 */
async function fetchPlanets() {
    const loading = document.getElementById('loading');
    const planetsGrid = document.getElementById('planetsGrid');
    const noResults = document.getElementById('noResults');
    
    try {
        loading.style.display = 'block';
        planetsGrid.style.display = 'none';
        noResults.style.display = 'none';
        
        const response = await fetchWithAuth(`${API_BASE_URL}/api/admin/planets`);
        
        if (!response) return;
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch planets');
        }
        
        loading.style.display = 'none';
        
        if (data.planets && data.planets.length > 0) {
            displayPlanets(data.planets);
            planetsGrid.style.display = 'grid';
        } else {
            noResults.style.display = 'block';
        }
        
    } catch (error) {
        loading.style.display = 'none';
        showError(error.message);
    }
}

/**
 * Display planets in grid layout
 */
function displayPlanets(planets) {
    const planetsGrid = document.getElementById('planetsGrid');
    planetsGrid.innerHTML = '';
    
    planets.forEach(planet => {
        const planetCard = createPlanetCard(planet);
        planetsGrid.appendChild(planetCard);
    });
}

/**
 * Create a planet card element
 */
function createPlanetCard(planet) {
    const card = document.createElement('div');
    card.className = 'planet-card';
    
    const info = PLANET_INFO[planet.planet] || {
        sanskrit: planet.planet,
        description: 'Information not available'
    };
    
    card.innerHTML = `
        <div class="planet-header">
            <h2 class="planet-name">${planet.planet}</h2>
            <span class="planet-sanskrit">${info.sanskrit}</span>
        </div>
        
        <div class="planet-description">
            <p>${info.description}</p>
        </div>
        
        <div class="planet-stats">
            <div class="planet-stat">
                <div class="stat-value">${planet.remedy_count}</div>
                <div class="stat-label">Active Remedies</div>
            </div>
            <div class="planet-stat">
                <div class="stat-value">${planet.ngo_count}</div>
                <div class="stat-label">Mapped NGOs</div>
            </div>
        </div>
        
        <div class="planet-actions">
            <a href="remedies.html?planet=${encodeURIComponent(planet.planet)}" class="btn-link">
                View Remedies →
            </a>
        </div>
    `;
    
    return card;
}
