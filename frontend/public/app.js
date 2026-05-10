const API_BASE = window.API_BASE || "http://127.0.0.1:8000";

const $ = (sel, root = document) => root.querySelector(sel);

function formatDuration(minutes) {
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return `${h}h ${m}m`;
}

function formatMoney(amount) {
  const n = Number(amount);
  return new Intl.NumberFormat(undefined, { style: "currency", currency: "USD" }).format(n);
}

function formatDeparture(iso) {
  const d = new Date(iso);
  return new Intl.DateTimeFormat(undefined, {
    weekday: "short",
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "UTC",
    timeZoneName: "short",
  }).format(d);
}

async function apiJson(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { Accept: "application/json", "Content-Type": "application/json" },
    ...options,
  });
  const text = await res.text();
  let body = null;
  try {
    body = text ? JSON.parse(text) : null;
  } catch {
    body = { detail: text || "Invalid JSON from server" };
  }
  if (!res.ok) {
    const err = new Error("API error");
    err.status = res.status;
    err.body = body;
    throw err;
  }
  return body;
}

function renderDetailMessage(container, detail) {
  if (detail == null) {
    container.textContent = "";
    return;
  }
  if (typeof detail === "string") {
    container.textContent = detail;
    return;
  }
  if (Array.isArray(detail)) {
    container.innerHTML = detail
      .map((d) => `<div>${d.msg || d.message || JSON.stringify(d)}</div>`)
      .join("");
    return;
  }
  container.textContent = JSON.stringify(detail);
}

async function pingApi() {
  const el = $("#api-status");
  try {
    const data = await apiJson("/health");
    el.textContent = data.status === "ok" ? "API connected" : "API responded";
    el.classList.add("ok");
    el.classList.remove("bad");
  } catch {
    el.textContent = "API offline — start backend (uvicorn)";
    el.classList.add("bad");
    el.classList.remove("ok");
  }
}

function renderFlights(flights) {
  const grid = $("#flights-grid");
  const empty = $("#flights-empty");
  const count = $("#flight-count");
  const tpl = $("#flight-card-tpl");

  grid.innerHTML = "";
  count.textContent = `${flights.length} flight${flights.length === 1 ? "" : "s"}`;
  if (!flights.length) {
    empty.classList.remove("hidden");
    return;
  }
  empty.classList.add("hidden");

  for (const f of flights) {
    const node = tpl.content.cloneNode(true);
    $(".route", node).textContent = `${f.origin} → ${f.destination}`;
    $(".badge", node).textContent = `ID ${f.id}`;
    $(".departs", node).textContent = formatDeparture(f.departure_at);
    $(".duration", node).textContent = formatDuration(f.duration_minutes);
    $(".price", node).textContent = formatMoney(f.price_per_seat);
    $(".seats", node).textContent = `${f.seats_available} / ${f.total_seats}`;
    grid.appendChild(node);
  }
}

async function loadFlights(query = {}) {
  const params = new URLSearchParams();
  if (query.origin) params.set("origin", query.origin);
  if (query.destination) params.set("destination", query.destination);
  if (query.departure_date) params.set("departure_date", query.departure_date);
  const qs = params.toString();
  const path = `/api/flights${qs ? `?${qs}` : ""}`;
  const flights = await apiJson(path);
  renderFlights(flights);
}

function renderBookingLookup(bookings) {
  const root = $("#lookup-result");
  root.innerHTML = "";
  if (!bookings.length) {
    root.innerHTML = `<p class="muted">No bookings found.</p>`;
    return;
  }
  for (const b of bookings) {
    const div = document.createElement("article");
    div.className = `card booking-card${b.status === "CANCELLED" ? " cancelled" : ""}`;
    div.innerHTML = `
      <h4>${b.reference} · ${b.status}</h4>
      <dl>
        <div><dt>Passenger</dt> <dd>${escapeHtml(b.passenger_name)}</dd></div>
        <div><dt>Passport</dt> <dd>${escapeHtml(b.passport_number)}</dd></div>
        <div><dt>Seat</dt> <dd>${escapeHtml(b.seat_number)}</dd></div>
        <div><dt>Flight</dt> <dd>${escapeHtml(b.flight.origin)} → ${escapeHtml(b.flight.destination)} · ${formatDeparture(b.flight.departure_at)}</dd></div>
      </dl>`;
    root.appendChild(div);
  }
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

$("#search-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  try {
    await loadFlights({
      origin: fd.get("origin")?.trim() || "",
      destination: fd.get("destination")?.trim() || "",
      departure_date: fd.get("departure_date") || "",
    });
  } catch (err) {
    renderFlights([]);
    $("#flights-empty").classList.remove("hidden");
    $("#flight-count").textContent = "Error loading flights";
    console.error(err);
  }
});

$("#clear-search").addEventListener("click", async () => {
  $("#search-form").reset();
  await loadFlights();
});

$("#book-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const box = $("#book-result");
  box.innerHTML = "";
  const fd = new FormData(e.target);
  const payload = {
    flight_id: Number(fd.get("flight_id")),
    passenger_name: fd.get("passenger_name"),
    passport_number: fd.get("passport_number"),
    seat_number: fd.get("seat_number"),
  };
  try {
    const booking = await apiJson("/api/bookings", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    box.innerHTML = `<p class="success">Booking confirmed.</p>
      <p><strong>Reference:</strong> ${escapeHtml(booking.reference)}</p>
      <p class="muted tiny">Keep this reference for lookup or cancellation.</p>`;
    await loadFlights();
  } catch (err) {
    box.innerHTML = `<p class="error">Could not book</p>`;
    const detail = document.createElement("div");
    detail.className = "muted tiny";
    renderDetailMessage(detail, err.body?.detail || err.message);
    box.appendChild(detail);
  }
});

$("#lookup-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const reference = fd.get("reference")?.trim();
  const passenger_name = fd.get("passenger_name")?.trim();
  const params = new URLSearchParams();
  if (reference) params.set("reference", reference);
  if (passenger_name) params.set("passenger_name", passenger_name);
  try {
    const bookings = await apiJson(`/api/bookings?${params.toString()}`);
    renderBookingLookup(bookings);
  } catch (err) {
    $("#lookup-result").innerHTML = `<p class="error">Lookup failed</p>`;
    const detail = document.createElement("div");
    detail.className = "muted tiny";
    renderDetailMessage(detail, err.body?.detail || err.message);
    $("#lookup-result").appendChild(detail);
  }
});

$("#cancel-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const out = $("#cancel-result");
  out.textContent = "";
  const fd = new FormData(e.target);
  const reference = fd.get("reference")?.trim();
  try {
    const data = await apiJson(`/api/bookings/${encodeURIComponent(reference)}`, {
      method: "DELETE",
    });
    out.innerHTML = `<span class="success">Cancelled ${escapeHtml(data.reference)}.</span> Seats available on flight: ${data.seats_available_on_flight}`;
    await loadFlights();
  } catch (err) {
    out.innerHTML = `<span class="error">Cancellation failed</span>`;
    const detail = document.createElement("div");
    detail.className = "muted tiny";
    renderDetailMessage(detail, err.body?.detail || err.message);
    out.appendChild(detail);
  }
});

(async function init() {
  await pingApi();
  try {
    await loadFlights();
  } catch {
    renderFlights([]);
    $("#flights-empty").classList.remove("hidden");
    $("#flight-count").textContent = "Could not load flights";
  }
})();
