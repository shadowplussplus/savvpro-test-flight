console.log("FlightHub loaded");

const API = "http://localhost:8000";

const searchSection = document.getElementById('search-section');
const bookingsSection = document.getElementById('bookings-section');
const navSearch = document.getElementById('nav-search');
const navBookings = document.getElementById('nav-bookings');

navSearch.addEventListener('click', (e) => {
    e.preventDefault();
    searchSection.classList.remove('hidden');
    bookingsSection.classList.add('hidden');
    navSearch.classList.add('active');
    navBookings.classList.remove('active');
});

navBookings.addEventListener('click', (e) => {
    e.preventDefault();
    bookingsSection.classList.remove('hidden');
    searchSection.classList.add('hidden');
    navBookings.classList.add('active');
    navSearch.classList.remove('active');
});

const flightsGrid = document.getElementById('flights-grid');
const searchForm = document.getElementById('search-form');
const clearSearchBtn = document.getElementById('clear-search');

function formatDuration(minutes) {
    const h = Math.floor(minutes / 60);
    const m = minutes % 60;
    return `${h}h ${m}m`;
}

function formatDate(dateString) {
    const d = new Date(dateString);
    const options = { weekday: 'short', day: 'numeric', month: 'short' };
    const datePart = d.toLocaleDateString('en-GB', options);
    const timePart = d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
    return `${datePart} · ${timePart}`;
}

function renderFlightCard(flight) {
    const seatsHtml = flight.seats_available <= 5 
        ? `<span class="badge-seats-low">${flight.seats_available} seats left</span>`
        : `<span style="color: var(--muted); font-size: 0.9rem;">${flight.seats_available} seats available</span>`;

    return `
        <div class="card flight-card">
            <div class="route">${flight.origin} &rarr; ${flight.destination}</div>
            <div style="color: var(--muted); font-size: 0.9rem; margin-bottom: 12px;">Flight ${flight.flight_number}</div>
            
            <div style="margin-bottom: 8px;"><strong>Departure:</strong> ${formatDate(flight.departure_datetime)}</div>
            <div style="margin-bottom: 16px;"><strong>Duration:</strong> ${formatDuration(flight.duration_minutes)}</div>
            
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
                <div class="price">PKR ${flight.price_per_seat.toLocaleString()}</div>
                ${seatsHtml}
            </div>
            
            <button class="btn-orange book-now-btn" data-flight-id="${flight.id}" style="width: 100%;">Book Now</button>
        </div>
    `;
}

async function loadFlights(params = {}) {
    flightsGrid.innerHTML = '<div class="empty-state">Loading flights...</div>';
    
    let url = `${API}/flights`;
    
    const queryParts = [];
    for (const [key, value] of Object.entries(params)) {
        if (value) {
            queryParts.push(`${encodeURIComponent(key)}=${encodeURIComponent(value)}`);
        }
    }
    
    if (queryParts.length > 0) {
        url = `${API}/flights/search?${queryParts.join('&')}`;
    }

    try {
        const response = await fetch(url);
        if (!response.ok) throw new Error('Network response was not ok');
        const data = await response.json();
        
        let flights = Array.isArray(data) ? data : data.flights;
        let message = Array.isArray(data) ? null : data.message;
        
        if (!flights || flights.length === 0) {
            flightsGrid.innerHTML = `<div class="empty-state">${message || "No flights found. Try a different search."}</div>`;
            return;
        }
        
        flightsGrid.innerHTML = flights.map(renderFlightCard).join('');
    } catch (error) {
        console.error("Error fetching flights:", error);
        flightsGrid.innerHTML = '<div class="empty-state">Failed to load flights. Is the backend running?</div>';
    }
}

searchForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const origin = document.getElementById('origin').value.trim();
    const destination = document.getElementById('destination').value.trim();
    const date = document.getElementById('date').value;
    
    loadFlights({ origin, destination, date });
});

clearSearchBtn.addEventListener('click', () => {
    document.getElementById('origin').value = '';
    document.getElementById('destination').value = '';
    document.getElementById('date').value = '';
    loadFlights();
});

// Initial load
loadFlights();
