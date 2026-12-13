import { useState } from 'react'
import { CATEGORIES, toLocalInput } from '../format'

const BLANK = {
  event_code: '', name: '', venue: '', category: 'concert',
  date_time: '', ticket_price: '', seats_available: '',
}

const FIELDS = [
  { name: 'event_code', label: 'Event code' },
  { name: 'name', label: 'Name' },
  { name: 'venue', label: 'Venue' },
  { name: 'date_time', label: 'Date and time', type: 'datetime-local' },
  { name: 'ticket_price', label: 'Ticket price (₹)', type: 'number', min: 0, step: '0.01' },
  { name: 'seats_available', label: 'Seats available', type: 'number', min: 0, step: 1 },
]

/** Create form when `event` is null, edit form otherwise. Remount (via key) to switch. */
export default function EventForm({ event, onSubmit, onCancel }) {
  const [form, setForm] = useState(
    event ? { ...event, date_time: toLocalInput(event.date_time) } : BLANK,
  )
  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  async function submit(e) {
    e.preventDefault()
    const saved = await onSubmit({
      ...form,
      date_time: new Date(form.date_time).toISOString(),
      ticket_price: Number(form.ticket_price),
      seats_available: Number(form.seats_available),
    })
    if (saved && !event) setForm(BLANK)
  }

  return (
    <form onSubmit={submit} className="card grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
      <h2 className="text-lg font-bold sm:col-span-2 lg:col-span-4">
        {event ? `Edit ${event.name}` : 'Add an event'}
      </h2>
      {FIELDS.map(({ name, label, ...props }) => (
        <label key={name} className="text-sm font-medium">
          {label}
          <input className="input mt-1" name={name} value={form[name]} onChange={update} required {...props} />
        </label>
      ))}
      <label className="text-sm font-medium">
        Category
        <select className="input mt-1 capitalize" name="category" value={form.category} onChange={update}>
          {CATEGORIES.map((category) => <option key={category}>{category}</option>)}
        </select>
      </label>
      <div className="flex items-end gap-2">
        <button className="btn">{event ? 'Save changes' : 'Add event'}</button>
        {event && <button type="button" className="btn-secondary" onClick={onCancel}>Cancel</button>}
      </div>
    </form>
  )
}
