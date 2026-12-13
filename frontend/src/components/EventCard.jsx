import { useState } from 'react'
import { dateTime, hasStarted, money } from '../format'

export default function EventCard({ event, onBook }) {
  const [tickets, setTickets] = useState('1')
  const soldOut = event.seats_available === 0
  const started = hasStarted(event.date_time)
  const unavailable = soldOut || started

  return (
    <article className="card flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold capitalize text-indigo-700">
          {event.category}
        </span>
        <span className="text-xs text-slate-400">{event.event_code}</span>
      </div>
      <h2 className="text-lg font-bold">{event.name}</h2>
      <p className="text-sm text-slate-500">
        📍 {event.venue}
        <br />
        🗓 {dateTime(event.date_time)}
      </p>
      <div className="mt-auto flex items-end justify-between">
        <span className="text-xl font-extrabold">{money(event.ticket_price)}</span>
        <span className={`text-sm ${unavailable ? 'text-rose-600' : 'text-emerald-600'}`}>
          {started ? 'Already started' : soldOut ? 'Sold out' : `${event.seats_available} seats left`}
        </span>
      </div>
      <div className="flex gap-2">
        <input
          className="input !w-20"
          type="number"
          min="1"
          max={event.seats_available}
          value={tickets}
          onChange={(e) => setTickets(e.target.value)}
          disabled={unavailable}
          aria-label={`Tickets for ${event.name}`}
        />
        <button className="btn flex-1" disabled={unavailable} onClick={() => onBook(event, Number(tickets))}>
          Book
        </button>
      </div>
    </article>
  )
}
