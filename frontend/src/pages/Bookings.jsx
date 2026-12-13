import { useCallback, useEffect, useState } from 'react'
import { api } from '../api'
import Alert from '../components/Alert'
import { dateTime, money } from '../format'

export default function Bookings() {
  const [bookings, setBookings] = useState(null)
  const [notice, setNotice] = useState({})

  const load = useCallback(
    () =>
      api.myBookings()
        .then(setBookings)
        .catch((error) => setNotice({ type: 'error', message: error.message })),
    [],
  )

  useEffect(() => {
    load()
  }, [load])

  async function cancel(booking) {
    if (!window.confirm(`Cancel your booking for ${booking.event.name}?`)) return
    try {
      await api.cancelBooking(booking.id)
      setNotice({ type: 'success', message: 'Booking cancelled and seats released.' })
    } catch (error) {
      setNotice({ type: 'error', message: error.message })
    }
    load()
  }

  return (
    <>
      <h1 className="text-3xl font-extrabold tracking-tight">My Bookings</h1>
      <Alert {...notice} />
      {bookings === null && <p className="text-slate-500">Loading bookings…</p>}
      {bookings?.length === 0 && <p className="text-slate-500">You have no bookings yet.</p>}
      <ul className="space-y-3">
        {bookings?.map((booking) => (
          <li key={booking.id} className="card flex flex-wrap items-center gap-4">
            <div className="mr-auto">
              <h2 className="font-bold">{booking.event.name}</h2>
              <p className="text-sm text-slate-500">
                {booking.event.venue} · {dateTime(booking.event.date_time)}
              </p>
              <p className="text-sm text-slate-500">
                {booking.tickets} ticket(s) · {money(booking.total_price)} · booked {dateTime(booking.booked_at)}
              </p>
            </div>
            <span
              className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${
                booking.status === 'confirmed' ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-100 text-slate-500'
              }`}
            >
              {booking.status}
            </span>
            {booking.can_cancel && (
              <button className="btn-danger" onClick={() => cancel(booking)}>Cancel</button>
            )}
          </li>
        ))}
      </ul>
    </>
  )
}
