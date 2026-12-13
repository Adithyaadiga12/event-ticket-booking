export const money = (value) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' }).format(value)

export const dateTime = (iso) =>
  new Date(iso).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' })

export const hasStarted = (iso) => new Date(iso) <= new Date()

/** UTC ISO string -> value for <input type="datetime-local"> in the viewer's timezone. */
export const toLocalInput = (iso) => {
  const date = new Date(iso)
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

/** "YYYY-MM-DD" picked locally -> the UTC instant at the start or end of that day. */
export const dayBoundary = (day, time) => (day ? new Date(`${day}T${time}`).toISOString() : '')

export const CATEGORIES = ['concert', 'conference', 'sports', 'theatre']
