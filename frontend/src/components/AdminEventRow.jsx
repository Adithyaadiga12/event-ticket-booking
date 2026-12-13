import { useState } from 'react'
import { dateTime, money } from '../format'

export default function AdminEventRow({ event, onEdit, onDelete, onAddSeats }) {
  const [seats, setSeats] = useState('10')

  return (
    <li className="card flex flex-wrap items-center gap-3">
      <div className="mr-auto">
        <h3 className="font-bold">
          {event.name} <span className="text-xs font-normal text-slate-400">{event.event_code}</span>
        </h3>
        <p className="text-sm text-slate-500">
          {event.venue} · {dateTime(event.date_time)} · {money(event.ticket_price)} · {event.seats_available} seats
        </p>
      </div>
      <input
        className="input !w-24"
        type="number"
        min="1"
        value={seats}
        onChange={(e) => setSeats(e.target.value)}
        aria-label={`Seats to add to ${event.name}`}
      />
      <button className="btn-secondary" onClick={() => onAddSeats(event, Number(seats))}>Add seats</button>
      <button className="btn-secondary" onClick={() => onEdit(event)}>Edit</button>
      <button className="btn-danger" onClick={() => onDelete(event)}>Delete</button>
    </li>
  )
}
