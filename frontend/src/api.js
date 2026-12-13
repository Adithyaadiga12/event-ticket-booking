const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'
const TOKEN_KEY = 'tickethub.token'

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token) => localStorage.setItem(TOKEN_KEY, token),
  clear: () => localStorage.removeItem(TOKEN_KEY),
}

/** Call the API with the stored JWT; throws an Error carrying the API's message. */
async function request(path, { method = 'GET', body } = {}) {
  const token = tokenStore.get()
  const response = await fetch(`${BASE_URL}/api${path}`, {
    method,
    headers: {
      ...(body && { 'Content-Type': 'application/json' }),
      ...(token && { Authorization: `Bearer ${token}` }),
    },
    body: body && JSON.stringify(body),
  }).catch(() => {
    throw new Error('Cannot reach the server. Is the backend running?')
  })

  if (response.status === 204) return null
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    // An expired or invalid session sends the user back to the login page.
    if (response.status === 401 && token) window.dispatchEvent(new Event('session-expired'))
    throw new Error(data.detail ?? 'Something went wrong')
  }
  return data
}

function toQuery(filters) {
  const entries = Object.entries(filters).filter(([, value]) => value !== '')
  return new URLSearchParams(entries).toString()
}

export const api = {
  register: (credentials) => request('/auth/register', { method: 'POST', body: credentials }),
  login: (credentials) => request('/auth/login', { method: 'POST', body: credentials }),
  me: () => request('/auth/me'),
  upcomingEvents: () => request('/events'),
  searchEvents: (filters = {}) => request(`/events/search?${toQuery(filters)}`),
  createEvent: (event) => request('/events', { method: 'POST', body: event }),
  updateEvent: (id, event) => request(`/events/${id}`, { method: 'PUT', body: event }),
  deleteEvent: (id) => request(`/events/${id}`, { method: 'DELETE' }),
  addSeats: (id, seats) => request(`/events/${id}/add-seats`, { method: 'POST', body: { seats } }),
  book: (id, tickets) => request(`/events/${id}/book`, { method: 'POST', body: { tickets } }),
  myBookings: () => request('/bookings/me'),
  cancelBooking: (id) => request(`/bookings/${id}/cancel`, { method: 'POST' }),
}
