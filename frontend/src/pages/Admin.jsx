import { useCallback, useEffect, useState } from 'react'
import { api } from '../api'
import AdminEventRow from '../components/AdminEventRow'
import Alert from '../components/Alert'
import EventForm from '../components/EventForm'

export default function Admin() {
  const [events, setEvents] = useState([])
  const [editing, setEditing] = useState(null)
  const [notice, setNotice] = useState({})

  // Search without filters returns past events too, so they can still be managed.
  const load = useCallback(
    () =>
      api.searchEvents()
        .then(setEvents)
        .catch((error) => setNotice({ type: 'error', message: error.message })),
    [],
  )

  useEffect(() => {
    load()
  }, [load])

  /** Run an admin action, report the outcome and refresh. Resolves to true on success. */
  async function run(action, success) {
    try {
      await action()
      setNotice({ type: 'success', message: success })
      await load()
      return true
    } catch (error) {
      setNotice({ type: 'error', message: error.message })
      return false
    }
  }

  async function save(data) {
    const saved = await run(
      () => (editing ? api.updateEvent(editing.id, data) : api.createEvent(data)),
      editing ? 'Event updated.' : 'Event created.',
    )
    if (saved) setEditing(null)
    return saved
  }

  function remove(event) {
    if (window.confirm(`Delete ${event.name}? This cannot be undone.`)) {
      run(() => api.deleteEvent(event.id), 'Event deleted.')
    }
  }

  function edit(event) {
    setEditing(event)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  return (
    <>
      <h1 className="text-3xl font-extrabold tracking-tight">Manage events</h1>
      <Alert {...notice} />
      <EventForm key={editing?.id ?? 'new'} event={editing} onSubmit={save} onCancel={() => setEditing(null)} />
      <ul className="space-y-3">
        {events.map((event) => (
          <AdminEventRow
            key={event.id}
            event={event}
            onEdit={edit}
            onDelete={remove}
            onAddSeats={(target, seats) => run(() => api.addSeats(target.id, seats), 'Seats added.')}
          />
        ))}
      </ul>
    </>
  )
}
