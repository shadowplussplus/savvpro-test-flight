console.log("FlightHub loaded");

const API = "http://localhost:8000";

const searchSection = document.getElementById('search-section');
const bookingsSection = document.getElementById('bookings-section');
const navSearch = document.getElementById('nav-search');
const navBookings = document.getElementById('nav-bookings');

const greeting = document.getElementById('section-greeting');
const flightsGrid = document.getElementById('flights-grid');
const searchForm = document.getElementById('search-form');
const clearSearchBtn = document.getElementById('clear-search');

const lookupForm = document.getElementById('lookup-form');
const clearLookupBtn = document.getElementById('clear-lookup');
const bookingsResults = document.getElementById('bookings-results');
const lookupRefInput = document.getElementById('lookup-ref');
const lookupNameInput = document.getElementById('lookup-name');
const toast = document.getElementById('toast');

function showToast(message, type = 'success') {
    toast.innerText = message;
    toast.className = `toast show ${type}`;
    setTimeout(() => {
        toast.className = 'toast hidden';
    }, 5000);
}

navSearch.addEventListener('click', (e) => {
    e.preventDefault();
    searchSection.classList.remove('hidden');
    bookingsSection.classList.add('hidden');
    navSearch.classList.add('active');
    navBookings.classList.remove('active');
    greeting.innerText = "Welcome back! Where would you like to go?";
    
    // Auto-reload search results
    const origin = document.getElementById('origin').value.trim();
    const destination = document.getElementById('destination').value.trim();
    const date = document.getElementById('date').value;
    loadFlights({ origin, destination, date });
});

navBookings.addEventListener('click', (e) => {
    e.preventDefault();
    bookingsSection.classList.remove('hidden');
    searchSection.classList.add('hidden');
    navBookings.classList.add('active');
    navSearch.classList.remove('active');
    greeting.innerText = "Here are your bookings.";
    
    // Auto-reload bookings results
    const ref = lookupRefInput.value.trim();
    const name = lookupNameInput.value.trim();
    loadBookings(ref, name);
});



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

function renderSkeleton(count = 3) {
    let html = '';
    for (let i = 0; i < count; i++) {
        html += '<div class="skeleton-card skeleton"></div>';
    }
    return html;
}

function renderFlightCard(flight) {
    const d = new Date(flight.departure_datetime);
    const dateOptions = { weekday: 'short', day: 'numeric', month: 'short' };
    const flightDate = d.toLocaleDateString('en-GB', dateOptions);
    const depTime = d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });

    const arr = new Date(d.getTime() + flight.duration_minutes * 60000);
    const arrTime = arr.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });

    const seatsHtml = flight.seats_available <= 5
        ? `<span class="badge-seats-low">${flight.seats_available} seats left</span>`
        : `<span class="badge-seats-normal">${flight.seats_available} seats available</span>`;

    return `
        <div class="card flight-card">
            <div class="card-left">
                <span class="flight-number">${flight.flight_number}</span>
                <span class="flight-date">${flightDate}</span>
                <span class="badge-direct">Direct</span>
            </div>
            <div class="card-center">
                <div class="departure-block">
                    <span class="time">${depTime}</span>
                    <span class="city-name">${flight.origin}</span>
                    <span class="city-code">${flight.origin_code}</span>
                </div>
                <div class="flight-line">
                    <span class="stops-text">Direct</span>
                    <div class="line-with-icon">──────✈──────</div>
                    <span class="duration">${formatDuration(flight.duration_minutes)}</span>
                </div>
                <div class="arrival-block">
                    <span class="time">${arrTime}</span>
                    <span class="city-name">${flight.destination}</span>
                    <span class="city-code">${flight.destination_code}</span>
                </div>
            </div>
            <div class="card-right">
                ${seatsHtml}
                <span class="price"><span class="price-currency">PKR </span>${flight.price_per_seat.toLocaleString()}</span>
                <button class="btn-orange book-now-btn" data-flight-id="${flight.id}" style="width: 100%;">Book Now</button>
            </div>
        </div>
    `;
}

async function loadFlights(params = {}) {
    flightsGrid.innerHTML = renderSkeleton(3);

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

// Modal elements
const modalOverlay = document.getElementById('booking-modal');
const closeModalBtn = document.getElementById('close-modal');
const bookingForm = document.getElementById('booking-form');
const bookFlightIdInput = document.getElementById('book-flight-id');
const bookNameInput = document.getElementById('book-name');
const bookPassportInput = document.getElementById('book-passport');
const seatMapArea = document.getElementById('seat-map-area');
const submitBookingBtn = bookingForm.querySelector('button[type="submit"]');

let currentBookingCard = null;
let selectedSeat = null;

async function openBookingModal(flightId, flightLabel, cardElement) {
    document.querySelector('#booking-modal h2').innerText = `Book: ${flightLabel}`;
    bookFlightIdInput.value = flightId;
    bookNameInput.value = '';
    bookPassportInput.value = '';
    selectedSeat = null;

    const existingError = document.getElementById('modal-error');
    if (existingError) existingError.remove();

    currentBookingCard = cardElement;
    modalOverlay.classList.remove('hidden');

    seatMapArea.innerHTML = '<div style="color: var(--muted); padding: 12px 0;">Loading seat map...</div>';

    try {
        const res = await fetch(`${API}/flights/${flightId}/seats`);
        if (!res.ok) throw new Error("Failed to load seats");
        const data = await res.json();
        seatMapArea.innerHTML = renderSeatMap(data.seats);
    } catch (e) {
        seatMapArea.innerHTML = '<div style="color: #EF4444; padding: 12px 0;">Error loading seat map. Please try again.</div>';
    }
}

closeModalBtn.addEventListener('click', () => {
    modalOverlay.classList.add('hidden');
});

function renderSeatMap(seats) {
    const rows = [];
    for (let i = 1; i <= 10; i++) {
        rows.push(`
            <div class="seat-row">
                <div class="row-number">${i}</div>
                ${renderSeatBtn(seats.find(s => s.seat === `${i}A`))}
                ${renderSeatBtn(seats.find(s => s.seat === `${i}B`))}
                ${renderSeatBtn(seats.find(s => s.seat === `${i}C`))}
                <div class="aisle-gap"></div>
                ${renderSeatBtn(seats.find(s => s.seat === `${i}D`))}
                ${renderSeatBtn(seats.find(s => s.seat === `${i}E`))}
                ${renderSeatBtn(seats.find(s => s.seat === `${i}F`))}
            </div>
        `);
    }

    const legendHtml = `
        <div class="seat-legend">
            <div class="legend-item"><div class="legend-box available"></div>Available</div>
            <div class="legend-item"><div class="legend-box selected"></div>Selected</div>
            <div class="legend-item"><div class="legend-box booked"></div>Booked</div>
        </div>
    `;

    return `
        <div class="seat-map-container">
            <div class="seat-map-label">Select your seat &mdash; grey = booked</div>
            <div class="cabin-layout">
                ${rows.join('')}
            </div>
            ${legendHtml}
            <div id="seat-selection-text" style="color: var(--blue); font-weight: 600; margin-top: 8px;"></div>
        </div>
    `;
}

function renderSeatBtn(seatObj) {
    if (!seatObj) return '';
    const classStr = seatObj.status === 'booked' ? 'seat-btn booked' : 'seat-btn available';
    const disabled = seatObj.status === 'booked' ? 'disabled' : '';
    return `<button type="button" class="${classStr}" data-seat="${seatObj.seat}" ${disabled}>${seatObj.seat.replace(/^\d+/, '')}</button>`;
}

seatMapArea.addEventListener('click', (e) => {
    if (e.target.classList.contains('seat-btn') && !e.target.classList.contains('booked')) {
        const allSeats = seatMapArea.querySelectorAll('.seat-btn');
        allSeats.forEach(btn => btn.classList.remove('selected'));
        e.target.classList.add('selected');
        selectedSeat = e.target.getAttribute('data-seat');
        const textDiv = document.getElementById('seat-selection-text');
        if (textDiv) textDiv.innerText = `Selected: ${selectedSeat}`;
    }
});


// Event delegation for Book Now buttons
flightsGrid.addEventListener('click', (e) => {
    if (e.target.classList.contains('book-now-btn')) {
        const flightId = e.target.getAttribute('data-flight-id');
        const card = e.target.closest('.flight-card');
        const originName = card.querySelector('.departure-block .city-name').innerText;
        const destName = card.querySelector('.arrival-block .city-name').innerText;
        const routeLabel = `${originName} → ${destName}`;
        openBookingModal(flightId, routeLabel, card);
    }
});

bookingForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const originalText = submitBookingBtn.innerText;
    submitBookingBtn.innerText = 'Booking...';
    submitBookingBtn.disabled = true;

    const existingError = document.getElementById('modal-error');
    if (existingError) existingError.remove();

    if (!selectedSeat) {
        showModalError("Please select a seat");
        submitBookingBtn.innerText = originalText;
        submitBookingBtn.disabled = false;
        return;
    }

    try {
        const payload = {
            flight_id: parseInt(bookFlightIdInput.value, 10),
            passenger_name: bookNameInput.value.trim(),
            passport_number: bookPassportInput.value.trim(),
            seat_number: selectedSeat
        };

        const res = await fetch(`${API}/bookings`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (res.status === 201) {
            modalOverlay.classList.add('hidden');
            
            // Auto-copy to clipboard
            navigator.clipboard.writeText(data.booking_reference);
            
            // Show global toast notification
            showToast(`✓ Booked! Ref: ${data.booking_reference} (Copied to clipboard)`);
            
            // Reload flights immediately to update seat counts
            const origin = document.getElementById('origin').value.trim();
            const destination = document.getElementById('destination').value.trim();
            const date = document.getElementById('date').value;
            loadFlights({ origin, destination, date });
        } else if (res.status === 409) {
            showModalError(data.detail || "Conflict error");
        } else {
            showModalError(data.detail || "Something went wrong. Please try again.");
        }
    } catch (err) {
        showModalError("Something went wrong. Please try again.");
    } finally {
        submitBookingBtn.innerText = originalText;
        submitBookingBtn.disabled = false;
    }
});

function showModalError(msg) {
    let errDiv = document.getElementById('modal-error');
    if (!errDiv) {
        errDiv = document.createElement('div');
        errDiv.id = 'modal-error';
        errDiv.style.color = '#EF4444';
        errDiv.style.marginBottom = '12px';
        errDiv.style.fontWeight = '600';
        bookingForm.insertBefore(errDiv, bookingForm.firstChild);
    }
    errDiv.innerText = msg;
}

// MY BOOKINGS


function renderBookingCard(booking) {
    const flight = booking.flight;
    const statusClass = booking.status === 'confirmed' ? 'confirmed' : 'cancelled';

    const d = new Date(flight.departure_datetime);
    const dateOptions = { weekday: 'short', day: 'numeric', month: 'short' };
    const flightDate = d.toLocaleDateString('en-GB', dateOptions);
    const depTime = d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });

    const arr = new Date(d.getTime() + flight.duration_minutes * 60000);
    const arrTime = arr.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });

    const cancelBtn = booking.status === 'confirmed'
        ? `<button class="btn-danger cancel-booking-btn" data-ref="${booking.booking_reference}" style="margin-top:auto; width:100%;">Cancel Booking</button>`
        : '';

    return `
        <div class="card booking-card">
            <div class="booking-status-bar ${statusClass}"></div>
            
            <div class="booking-card-left">
                <div class="ref-num">${booking.booking_reference}</div>
                <div style="font-size: 0.75rem; color: var(--muted); text-transform: uppercase; font-weight: 700; letter-spacing: 0.5px;">
                    ${booking.status}
                </div>
                <div style="font-size: 0.8rem; color: var(--muted); margin-top: auto;">
                    Booked: ${new Date(booking.created_at).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })}
                </div>
            </div>

            <div class="booking-card-center">
                <div class="departure-block">
                    <span class="time">${depTime}</span>
                    <span class="city-name">${flight.origin}</span>
                </div>
                <div class="flight-line">
                    <span class="stops-text" style="font-weight: 600; color: var(--blue);">${flight.flight_number}</span>
                    <div class="line-with-icon">───✈───</div>
                    <span class="duration">${flightDate}</span>
                </div>
                <div class="arrival-block">
                    <span class="time">${arrTime}</span>
                    <span class="city-name">${flight.destination}</span>
                </div>
            </div>
            
            <div class="booking-card-right">
                <div style="font-size: 1rem; font-weight: 700; color: var(--dark);">${booking.passenger_name}</div>
                <div style="font-size: 0.9rem; color: var(--muted);">Seat: <strong style="color: var(--blue);">${booking.seat_number}</strong></div>
                
                <div class="cancel-error" style="color:#EF4444; font-size:0.75rem; font-weight:600; margin-top: auto;"></div>
                ${cancelBtn}
            </div>
        </div>
    `;
}

async function loadBookings(ref, name) {
    bookingsResults.innerHTML = renderSkeleton(2);
    let url = `${API}/bookings`;
    const params = new URLSearchParams();
    if (ref) params.append('ref', ref);
    if (name) params.append('name', name);
    
    if (params.toString()) {
        url += `?${params.toString()}`;
    }

    try {
        const res = await fetch(url);
        if (!res.ok) {
            const errData = await res.json();
            throw new Error(errData.detail || "Failed to load bookings");
        }
        const bookings = await res.json();

        if (!bookings || bookings.length === 0) {
            bookingsResults.innerHTML = '<div class="empty-state">No bookings found.</div>';
            return;
        }

        bookingsResults.innerHTML = bookings.map(renderBookingCard).join('');
    } catch (err) {
        bookingsResults.innerHTML = `<div class="empty-state">${err.message}</div>`;
    }
}

clearLookupBtn.addEventListener('click', () => {
    lookupForm.reset();
    loadBookings('', '');
});

lookupForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const ref = lookupRefInput.value.trim();
    const name = lookupNameInput.value.trim();
    loadBookings(ref, name);
});

bookingsResults.addEventListener('click', async (e) => {
    if (e.target.classList.contains('btn-copy')) {
        const ref = e.target.getAttribute('data-ref');
        navigator.clipboard.writeText(ref).then(() => {
            const originalText = e.target.innerText;
            e.target.innerText = 'Copied!';
            setTimeout(() => { e.target.innerText = originalText; }, 2000);
        });
        return;
    }

    if (e.target.classList.contains('cancel-booking-btn')) {
        const ref = e.target.getAttribute('data-ref');
        const card = e.target.closest('.booking-card');
        const errorDiv = card.querySelector('.cancel-error');

        const originalText = e.target.innerText;
        e.target.innerText = 'Cancelling...';
        e.target.disabled = true;
        errorDiv.innerText = '';

        try {
            const res = await fetch(`${API}/bookings/${ref}`, {
                method: 'DELETE'
            });
            if (res.ok) {
                // Refresh
                const queryRef = lookupRefInput.value.trim();
                const queryName = lookupNameInput.value.trim();
                loadBookings(queryRef, queryName);
            } else {
                const data = await res.json();
                errorDiv.innerText = data.detail || "Failed to cancel booking";
                e.target.innerText = originalText;
                e.target.disabled = false;
            }
        } catch (err) {
            errorDiv.innerText = "Network error while cancelling.";
            e.target.innerText = originalText;
            e.target.disabled = false;
        }
    }
});
