import { useState } from 'react'
import { CATEGORIES, dayBoundary } from '../format'

const EMPTY = { name: '', venue: '', category: '', date_from: '', date_to: '', price_min: '', price_max: '' }

export default function EventFilters({ onSearch, onReset }) {
  const [form, setForm] = useState(EMPTY)
  const update = (event) => setForm({ ...form, [event.target.name]: event.target.value })
  const field = (name, props) => (
    <input className="input" name={name} value={form[name]} onChange={update} aria-label={props.label} {...props} />
  )

  function submit(event) {
    event.preventDefault()
    onSearch({
      ...form,
      date_from: dayBoundary(form.date_from, '00:00:00'),
      date_to: dayBoundary(form.date_to, '23:59:59'),
    })
  }

  function reset() {
    setForm(EMPTY)
    onReset()
  }

  return (
    <form onSubmit={submit} className="card grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
      {field('name', { label: 'Event name', placeholder: 'Event name' })}
      {field('venue', { label: 'Venue', placeholder: 'Venue' })}
      <select className="input capitalize" name="category" value={form.category} onChange={update} aria-label="Category">
        <option value="">All categories</option>
        {CATEGORIES.map((category) => <option key={category}>{category}</option>)}
      </select>
      <div className="grid grid-cols-2 gap-2">
        {field('price_min', { label: 'Minimum price', placeholder: 'Min ₹', type: 'number', min: 0 })}
        {field('price_max', { label: 'Maximum price', placeholder: 'Max ₹', type: 'number', min: 0 })}
      </div>
      <label className="text-xs text-slate-500">From {field('date_from', { label: 'From date', type: 'date' })}</label>
      <label className="text-xs text-slate-500">To {field('date_to', { label: 'To date', type: 'date' })}</label>
      <div className="flex items-end gap-2 lg:col-span-2">
        <button className="btn">Search</button>
        <button type="button" className="btn-secondary" onClick={reset}>Reset</button>
      </div>
    </form>
  )
}
