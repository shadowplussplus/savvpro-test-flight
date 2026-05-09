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
    const d = new Date(flight.departure_datetime);
    const dateOptions = { weekday: 'short', day: 'numeric', month: 'short' };
    const flightDate = d.toLocaleDateString('en-GB', dateOptions);
    const depTime = d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
    
    const arr = new Date(d.getTime() + flight.duration_minutes * 60000);
    const arrTime = arr.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });

    const seatsHtml = flight.seats_available <= 5 
        ? `<span class="badge-seats-low">${flight.seats_available} seats left</span>`
        : `<span style="color: var(--muted); font-size: 0.9rem;">${flight.seats_available} seats available</span>`;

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

// Modal elements
const modalOverlay = document.getElementById('booking-modal');
const closeModalBtn = document.getElementById('close-modal');
const bookingForm = document.getElementById('booking-form');
const bookFlightIdInput = document.getElementById('book-flight-id');
const bookNameInput = document.getElementById('book-name');
const bookPassportInput = document.getElementById('book-passport');
const bookSeatInput = document.getElementById('book-seat');
const submitBookingBtn = bookingForm.querySelector('button[type="submit"]');

let currentBookingCard = null;

function openBookingModal(flightId, flightLabel, cardElement) {
    document.querySelector('#booking-modal h2').innerText = `Book: ${flightLabel}`;
    bookFlightIdInput.value = flightId;
    bookNameInput.value = '';
    bookPassportInput.value = '';
    bookSeatInput.value = '';
    bookSeatInput.placeholder = '12A';
    
    const existingError = document.getElementById('modal-error');
    if (existingError) existingError.remove();
    
    currentBookingCard = cardElement;
    modalOverlay.classList.remove('hidden');
}

closeModalBtn.addEventListener('click', () => {
    modalOverlay.classList.add('hidden');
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

    try {
        const payload = {
            flight_id: parseInt(bookFlightIdInput.value, 10),
            passenger_name: bookNameInput.value.trim(),
            passport_number: bookPassportInput.value.trim(),
            seat_number: bookSeatInput.value.trim()
        };

        const res = await fetch(`${API}/bookings`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (res.status === 201) {
            modalOverlay.classList.add('hidden');
            if (currentBookingCard) {
                const msg = document.createElement('div');
                msg.style.color = '#10B981';
                msg.style.fontWeight = 'bold';
                msg.style.marginTop = '12px';
                msg.innerText = `✓ Booked! Reference: ${data.booking_reference}`;
                currentBookingCard.appendChild(msg);
            }
            // Reload flights to update seats
            setTimeout(() => {
                const origin = document.getElementById('origin').value.trim();
                const destination = document.getElementById('destination').value.trim();
                const date = document.getElementById('date').value;
                loadFlights({ origin, destination, date });
            }, 3000);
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
const lookupForm = document.getElementById('lookup-form');
const lookupRefInput = document.getElementById('lookup-ref');
const lookupNameInput = document.getElementById('lookup-name');
const bookingsResults = document.getElementById('bookings-results');

function renderBookingCard(booking) {
    const flight = booking.flight;
    const statusBadge = booking.status === 'confirmed' 
        ? '<span class="badge-confirmed">Confirmed</span>'
        : '<span class="badge-cancelled">Cancelled</span>';
        
    const cancelBtn = booking.status === 'confirmed'
        ? `<button class="btn-danger cancel-booking-btn" data-ref="${booking.booking_reference}" style="margin-top:16px;">Cancel Booking</button>`
        : '';
        
    return `
        <div class="card booking-card">
            <div style="display:flex; justify-content:space-between; margin-bottom:12px;">
                <div class="price" style="font-size:1.1rem;">Ref: ${booking.booking_reference}</div>
                ${statusBadge}
            </div>
            <div class="route" style="font-size:1.2rem; font-weight:700;">${flight.origin} &rarr; ${flight.destination}</div>
            <div style="color:var(--muted); margin-bottom:12px;">${formatDate(flight.departure_datetime)}</div>
            
            <div style="margin-bottom:6px;"><strong>Passenger:</strong> ${booking.passenger_name}</div>
            <div><strong>Seat:</strong> ${booking.seat_number}</div>
            
            <div class="cancel-error" style="color:#EF4444; font-weight:600; margin-top:8px;"></div>
            ${cancelBtn}
        </div>
    `;
}

async function loadBookings(ref, name) {
    bookingsResults.innerHTML = '<div class="empty-state">Loading bookings...</div>';
    let url = `${API}/bookings`;
    if (ref) {
        url += `?ref=${encodeURIComponent(ref)}`;
    } else if (name) {
        url += `?name=${encodeURIComponent(name)}`;
    } else {
        bookingsResults.innerHTML = '<div class="empty-state">Please provide a booking reference or passenger name</div>';
        return;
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

lookupForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const ref = lookupRefInput.value.trim();
    const name = lookupNameInput.value.trim();
    loadBookings(ref, name);
});

bookingsResults.addEventListener('click', async (e) => {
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
