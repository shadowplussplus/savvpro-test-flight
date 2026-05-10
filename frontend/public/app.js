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

function setPill(el, text, variant) {
  const label = el.querySelector(".pill-text") || el;
  if (label.classList?.contains("pill-text")) label.textContent = text;
  else el.textContent = text;
  el.classList.toggle("ok", variant === "ok");
  el.classList.toggle("bad", variant === "bad");
}

function clearBookResult() {
  $("#book-result").innerHTML = "";
}

function clearLookupResult() {
  $("#lookup-result").innerHTML = "";
}

function clearCancelResult() {
  $("#cancel-result").innerHTML = "";
}

function clearAllTransientMessages() {
  clearBookResult();
  clearLookupResult();
  clearCancelResult();
}

async function copyText(text) {
  if (navigator.clipboard?.writeText) {
    await navigator.clipboard.writeText(text);
    return;
  }
  const input = document.createElement("input");
  input.value = text;
  document.body.appendChild(input);
  input.select();
  document.execCommand("copy");
  document.body.removeChild(input);
}

async function pingApi() {
  const el = $("#api-status");
  try {
    const data = await apiJson("/health");
    const msg = data.status === "ok" ? "API connected" : "API responded";
    setPill(el, msg, "ok");
  } catch {
    setPill(el, "API offline. Start backend (uvicorn).", "bad");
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
    $(".from", node).textContent = f.origin;
    $(".to", node).textContent = f.destination;
    $(".flight-id", node).textContent = `#${f.id}`;
    $(".departs", node).textContent = formatDeparture(f.departure_at);
    $(".duration", node).textContent = formatDuration(f.duration_minutes);
    $(".price", node).textContent = formatMoney(f.price_per_seat);
    $(".seats", node).textContent = `${f.seats_available} / ${f.total_seats}`;
    const pct =
      f.total_seats > 0 ? Math.min(100, Math.round((f.seats_available / f.total_seats) * 100)) : 0;
    $(".seat-meter-fill", node).style.width = `${pct}%`;
    $(".btn-book-flight", node).addEventListener("click", () => focusBookingForFlight(f.id));
    grid.appendChild(node);
  }
}

function populateFlightSelect(flights) {
  const select = $("#flight-select");
  if (!select) return;
  const previous = select.value;
  const options = flights
    .map((f) => {
      const soldOut = f.seats_available <= 0;
      const label = `${f.origin} to ${f.destination} | ${formatDeparture(f.departure_at)} | Seats ${f.seats_available}`;
      return `<option value="${f.id}" ${soldOut ? "disabled" : ""}>${escapeHtml(label)}</option>`;
    })
    .join("");
  select.innerHTML = `<option value="" disabled>Select a flight</option>${options}`;
  if (previous && flights.some((f) => String(f.id) === previous && f.seats_available > 0)) {
    select.value = previous;
  } else {
    select.value = "";
  }
}

function focusBookingForFlight(flightId) {
  clearAllTransientMessages();
  const select = $("#flight-select");
  if (!select) return;
  select.value = String(flightId);
  select.focus();
  $("#book-form").scrollIntoView({ behavior: "smooth", block: "center" });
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
  populateFlightSelect(flights);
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
      <div class="booking-card-head">
        <h4><span class="muted tiny">Reference</span> ${escapeHtml(b.reference)}</h4>
        <button type="button" class="secondary copy-ref-btn" data-ref="${escapeHtml(b.reference)}">Copy</button>
      </div>
      <p class="muted tiny booking-status">Status: ${escapeHtml(b.status)}</p>
      <dl>
        <div><dt>Passenger</dt> <dd>${escapeHtml(b.passenger_name)}</dd></div>
        <div><dt>Passport</dt> <dd>${escapeHtml(b.passport_number)}</dd></div>
        <div><dt>Seat</dt> <dd>${escapeHtml(b.seat_number)}</dd></div>
        <div><dt>Flight</dt> <dd>${escapeHtml(b.flight.origin)} to ${escapeHtml(b.flight.destination)}, ${formatDeparture(b.flight.departure_at)}</dd></div>
      </dl>`;
    const copyBtn = div.querySelector(".copy-ref-btn");
    copyBtn.addEventListener("click", async () => {
      const ref = copyBtn.getAttribute("data-ref") || "";
      try {
        await copyText(ref);
        copyBtn.textContent = "Copied";
        setTimeout(() => {
          copyBtn.textContent = "Copy";
        }, 1000);
      } catch {
        copyBtn.textContent = "Failed";
        setTimeout(() => {
          copyBtn.textContent = "Copy";
        }, 1200);
      }
    });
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
  clearAllTransientMessages();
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
  clearAllTransientMessages();
  $("#search-form").reset();
  await loadFlights();
});

$("#book-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  clearAllTransientMessages();
  const box = $("#book-result");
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
    e.target.reset();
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
  clearAllTransientMessages();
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
  clearAllTransientMessages();
  const out = $("#cancel-result");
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

$("#book-form").addEventListener("input", clearBookResult);
$("#lookup-form").addEventListener("input", clearLookupResult);
$("#cancel-form").addEventListener("input", clearCancelResult);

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
