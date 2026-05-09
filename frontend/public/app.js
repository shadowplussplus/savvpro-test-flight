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
