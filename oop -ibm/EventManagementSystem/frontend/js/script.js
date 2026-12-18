const API = '/api';
const currency = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });

function escapeHTML(value) {
  return String(value ?? '').replace(/[&<>"']/g, (character) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[character]);
}

async function apiRequest(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { ...(options.body ? { 'Content-Type': 'application/json' } : {}), ...options.headers }
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'Something went wrong. Please try again.');
  return result;
}

function eventCard(event) {
  const id = escapeHTML(event.id);
  return `<article class="event-card">
    <div class="event-image-wrap"><img class="event-image" src="${escapeHTML(event.image_url)}" alt="${escapeHTML(event.name)}" loading="lazy" onerror="this.src='https://placehold.co/800x500/f9e3eb/9e2858?text=Petal+Event'"><span class="event-category">${escapeHTML(event.category)}</span></div>
    <div class="event-body"><h3>${escapeHTML(event.name)}</h3>
      <div class="event-meta"><span><i class="meta-icon">◷</i>${escapeHTML(event.date)} · ${escapeHTML(event.time)}</span><span><i class="meta-icon">⌖</i>${escapeHTML(event.location)}</span><span><i class="meta-icon">♧</i>${Number(event.available_seats)} seats left</span></div>
      <div class="event-bottom"><div class="event-price">${event.ticket_price === 0 ? 'Free' : currency.format(event.ticket_price)} <small>/ ticket</small></div><div class="event-actions"><button class="mini-button details-button" data-event-id="${id}">Details</button><a class="mini-button book" href="/booking?event_id=${encodeURIComponent(event.id)}">Book now</a></div></div>
    </div>
  </article>`;
}

async function loadHome() {
  const featured = document.querySelector('#featured-events');
  const upcoming = document.querySelector('#upcoming-events');
  try {
    const { events } = await apiRequest(`${API}/events`);
    featured.innerHTML = events.slice(0, 3).map(eventCard).join('');
    upcoming.innerHTML = events.slice(3, 9).map(eventCard).join('');
    const dialog = document.querySelector('#event-dialog');
    document.querySelector('main').addEventListener('click', (event) => {
      const button = event.target.closest('.details-button');
      if (button) showEventDetails(button.dataset.eventId, dialog);
    });
    document.querySelector('.dialog-close').addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', (event) => { if (event.target === dialog) dialog.close(); });
  } catch (error) {
    featured.innerHTML = `<div class="loading-card">${escapeHTML(error.message)} Try refreshing the page.</div>`;
    upcoming.innerHTML = '';
  }
}

async function loadExplore() {
  const search = document.querySelector('#event-search');
  const select = document.querySelector('#category-filter');
  const grid = document.querySelector('#all-events');
  const count = document.querySelector('#result-count');
  const query = new URLSearchParams(location.search);
  let categoriesLoaded = false;

  async function renderEvents() {
    const params = new URLSearchParams();
    if (search.value.trim()) params.set('q', search.value.trim());
    if (select.value) params.set('category', select.value);
    try {
      const data = await apiRequest(`${API}/events?${params}`);
      if (!categoriesLoaded) {
        select.innerHTML += data.categories.map((category) => `<option value="${escapeHTML(category)}">${escapeHTML(category)}</option>`).join('');
        categoriesLoaded = true;
      }
      count.textContent = `${data.count} ${data.count === 1 ? 'lovely event' : 'lovely events'} to explore`;
      grid.innerHTML = data.events.length ? data.events.map(eventCard).join('') : '<div class="no-results"><span>✿</span><h3>No plans found just yet.</h3><p>Try a different search or clear the category filter.</p></div>';
    } catch (error) {
      count.textContent = 'Events could not be loaded';
      grid.innerHTML = `<div class="loading-card">${escapeHTML(error.message)}</div>`;
    }
  }

  search.value = query.get('q') || '';
  let initialCategory = query.get('category') || '';
  await renderEvents();
  if (initialCategory) {
    select.value = initialCategory;
    if (select.value !== initialCategory) select.value = '';
    initialCategory = '';
    await renderEvents();
  }
  let debounce;
  search.addEventListener('input', () => {
    clearTimeout(debounce);
    debounce = setTimeout(renderEvents, 220);
  });
  select.addEventListener('change', renderEvents);
  document.querySelector('#clear-filters').addEventListener('click', () => {
    search.value = '';
    select.value = '';
    renderEvents();
  });

  const dialog = document.querySelector('#event-dialog');
  document.querySelector('#all-events').addEventListener('click', (event) => {
    const button = event.target.closest('.details-button');
    if (button) showEventDetails(button.dataset.eventId, dialog);
  });
  document.querySelector('.dialog-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (event) => { if (event.target === dialog) dialog.close(); });
}

async function showEventDetails(eventId, dialog) {
  const content = document.querySelector('#dialog-content');
  content.innerHTML = '<div class="loading-card">Loading event details…</div>';
  dialog.showModal();
  try {
    const { event } = await apiRequest(`${API}/events/${encodeURIComponent(eventId)}`);
    content.innerHTML = `<img class="dialog-image" src="${escapeHTML(event.image_url)}" alt="${escapeHTML(event.name)}"><div class="dialog-copy"><span class="eyebrow">${escapeHTML(event.category)}</span><h2>${escapeHTML(event.name)}</h2><p>Make a day of it. Join us for a lovely time with good people, fresh ideas and memories to take home.</p><div class="dialog-detail"><span>◷ ${escapeHTML(event.date)} · ${escapeHTML(event.time)}</span><span>⌖ ${escapeHTML(event.location)}</span><span>♧ ${Number(event.available_seats)} seats available</span></div><p><strong>${event.ticket_price === 0 ? 'Free entry' : `${currency.format(event.ticket_price)} per ticket`}</strong></p><a class="button button-primary" href="/booking?event_id=${encodeURIComponent(event.id)}">Book your seats <span>→</span></a></div>`;
  } catch (error) {
    content.innerHTML = `<div class="dialog-copy"><p>${escapeHTML(error.message)}</p></div>`;
  }
}

async function loadBookingPage() {
  const eventId = new URLSearchParams(location.search).get('event_id');
  const card = document.querySelector('#booking-event');
  const form = document.querySelector('#booking-form');
  const message = document.querySelector('#booking-message');
  const quantity = document.querySelector('#ticket-count');
  const submit = document.querySelector('.submit-booking');
  let selectedEvent;

  function updateTotal() {
    const requested = Math.max(1, Math.min(10, Number.parseInt(quantity.value, 10) || 1));
    quantity.value = requested;
    document.querySelector('#summary-count').textContent = requested;
    document.querySelector('#total-price').textContent = currency.format((selectedEvent?.ticket_price || 0) * requested);
  }

  function showFieldError(field, text) {
    document.querySelector(`[data-error="${field}"]`).textContent = text;
  }

  if (!eventId) {
    card.innerHTML = '<div class="loading-card">Choose an event before booking. <a class="text-link" href="/events">Explore events →</a></div>';
    form.querySelectorAll('input,button').forEach((item) => { item.disabled = true; });
    return;
  }
  try {
    const data = await apiRequest(`${API}/events/${encodeURIComponent(eventId)}`);
    selectedEvent = data.event;
    document.querySelector('#booking-event-id').value = selectedEvent.id;
    const maxTickets = Math.min(10, selectedEvent.available_seats);
    quantity.max = maxTickets;
    card.innerHTML = `<img class="booking-event-image" src="${escapeHTML(selectedEvent.image_url)}" alt="${escapeHTML(selectedEvent.name)}"><div class="booking-event-copy"><span class="eyebrow">${escapeHTML(selectedEvent.category)}</span><h2>${escapeHTML(selectedEvent.name)}</h2><div class="event-meta"><span><i class="meta-icon">◷</i>${escapeHTML(selectedEvent.date)} · ${escapeHTML(selectedEvent.time)}</span><span><i class="meta-icon">⌖</i>${escapeHTML(selectedEvent.location)}</span></div><div class="seats-note">${maxTickets ? `${selectedEvent.available_seats} seats available` : 'This event is currently sold out.'}</div></div>`;
    document.querySelector('#unit-price').textContent = selectedEvent.ticket_price === 0 ? 'Free' : currency.format(selectedEvent.ticket_price);
    if (maxTickets === 0) {
      quantity.disabled = true;
      submit.disabled = true;
      submit.textContent = 'No seats available';
    }
    updateTotal();
  } catch (error) {
    card.innerHTML = `<div class="loading-card">${escapeHTML(error.message)} <a class="text-link" href="/events">Browse events →</a></div>`;
    form.querySelectorAll('input,button').forEach((item) => { item.disabled = true; });
    return;
  }

  quantity.addEventListener('input', updateTotal);
  document.querySelectorAll('.quantity-button').forEach((button) => button.addEventListener('click', () => {
    const next = Number(quantity.value) + Number(button.dataset.step);
    quantity.value = Math.max(1, Math.min(Number(quantity.max), next));
    updateTotal();
  }));
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    message.textContent = '';
    message.className = 'form-message';
    form.querySelectorAll('.field-error').forEach((field) => { field.textContent = ''; });
    const values = Object.fromEntries(new FormData(form).entries());
    values.tickets = Number(values.tickets);
    let valid = true;
    if (values.name.trim().length < 2) { showFieldError('name', 'Please enter your full name.'); valid = false; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(values.email)) { showFieldError('email', 'Please enter a valid email address.'); valid = false; }
    if ((values.phone.match(/\d/g) || []).length < 7) { showFieldError('phone', 'Please enter a valid phone number.'); valid = false; }
    if (!Number.isInteger(values.tickets) || values.tickets < 1 || values.tickets > Math.min(10, selectedEvent.available_seats)) { showFieldError('tickets', 'Choose a ticket quantity within the available seats (max 10).'); valid = false; }
    if (!valid) return;

    submit.disabled = true;
    submit.textContent = 'Saving your seats…';
    try {
      const result = await apiRequest(`${API}/bookings`, { method: 'POST', body: JSON.stringify(values) });
      message.className = 'form-message success';
      message.innerHTML = `You're all booked! Booking <strong>${escapeHTML(result.booking.id)}</strong> is confirmed. <a href="/my-bookings">See your bookings →</a>`;
      submit.textContent = 'Booking confirmed ✓';
      form.querySelectorAll('input,button').forEach((item) => { if (item.type !== 'hidden') item.disabled = true; });
    } catch (error) {
      message.className = 'form-message error';
      message.textContent = error.message;
      submit.disabled = false;
      submit.innerHTML = 'Confirm my booking <span>→</span>';
    }
  });
}

async function loadBookings() {
  const list = document.querySelector('#bookings-list');
  const count = document.querySelector('#booking-count');
  try {
    const { bookings } = await apiRequest(`${API}/bookings`);
    count.textContent = `${bookings.length} ${bookings.length === 1 ? 'booking' : 'bookings'}`;
    if (!bookings.length) {
      list.innerHTML = '<div class="empty-state"><span>✿</span><h2>Nothing on the calendar yet.</h2><p>Your next lovely plan is waiting to be found. Browse what’s coming up and save yourself a seat.</p><a class="button button-primary" href="/events">Explore events <span>→</span></a></div>';
      return;
    }
    list.innerHTML = bookings.map((booking) => {
      const cancelled = booking.status === 'Cancelled';
      return `<article class="booking-row"><div class="booking-row-main"><div class="booking-date-icon">${cancelled ? '♡' : '✿'}</div><div><h3>${escapeHTML(booking.event_name)}</h3><div class="booking-subline">Booking ${escapeHTML(booking.id)} · ${escapeHTML(booking.customer_name)}</div><div class="booking-facts"><span>Tickets <strong>${Number(booking.tickets)}</strong></span><span>Total <strong>${currency.format(booking.total_price)}</strong></span><span>Payment <strong>${escapeHTML(booking.payment.status)}</strong></span></div></div></div><div class="booking-row-side"><span class="status-pill ${cancelled ? 'cancelled' : ''}">${escapeHTML(booking.status)}</span>${cancelled ? '' : `<button class="cancel-button" data-booking-id="${escapeHTML(booking.id)}">Cancel booking</button>`}</div></article>`;
    }).join('');
  } catch (error) {
    list.innerHTML = `<div class="loading-card">${escapeHTML(error.message)}</div>`;
  }

  list.onclick = async (event) => {
    const button = event.target.closest('.cancel-button');
    if (!button || !window.confirm('Cancel this booking? The seats will be returned to the event.')) return;
    button.disabled = true;
    button.textContent = 'Cancelling…';
    try {
      await apiRequest(`${API}/bookings/${encodeURIComponent(button.dataset.bookingId)}`, { method: 'DELETE' });
      await loadBookings();
    } catch (error) {
      window.alert(error.message);
      button.disabled = false;
      button.textContent = 'Cancel booking';
    }
  };
}

function setupNavigation() {
  const toggle = document.querySelector('.menu-toggle');
  const links = document.querySelector('.nav-links');
  if (!toggle || !links) return;
  toggle.addEventListener('click', () => {
    const open = links.classList.toggle('open');
    toggle.setAttribute('aria-expanded', String(open));
  });
}

setupNavigation();
const page = document.body.dataset.page;
if (page === 'home') loadHome();
if (page === 'events') loadExplore();
if (page === 'booking') loadBookingPage();
if (page === 'bookings') loadBookings();
