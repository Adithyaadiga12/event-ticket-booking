import { useCallback, useEffect, useState } from 'react'
import { api } from '../api'
import Alert from '../components/Alert'
import EventCard from '../components/EventCard'
import EventFilters from '../components/EventFilters'
import { money } from '../format'

export default function Home() {
  const [events, setEvents] = useState(null)
  const [filters, setFilters] = useState(null)
  const [notice, setNotice] = useState({})

  const load = useCallback(
    () =>
      (filters ? api.searchEvents(filters) : api.upcomingEvents())
        .then(setEvents)
        .catch((error) => setNotice({ type: 'error', message: error.message })),
    [filters],
  )

  useEffect(() => {
    load()
  }, [load])

  async function book(event, tickets) {
    try {
      const booking = await api.book(event.id, tickets)
      setNotice({
        type: 'success',
        message: `Booked ${booking.tickets} ticket(s) for ${event.name}: ${money(booking.total_price)}`,
      })
    } catch (error) {
      setNotice({ type: 'error', message: error.message })
    }
    load() // seat counts may have changed either way
  }

  function search(next) {
    setNotice({})
    setFilters(next)
  }

  return (
    <>
      <h1 className="text-3xl font-extrabold tracking-tight">{filters ? 'Search results' : 'Upcoming events'}</h1>
      <EventFilters onSearch={search} onReset={() => search(null)} />
      <Alert {...notice} />
      {events === null && <p className="text-slate-500">Loading events…</p>}
      {events?.length === 0 && <p className="text-slate-500">No events found.</p>}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {events?.map((event) => <EventCard key={event.id} event={event} onBook={book} />)}
      </div>
    </>
  )
}
