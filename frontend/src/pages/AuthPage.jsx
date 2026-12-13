import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api } from '../api'
import Alert from '../components/Alert'
import { useAuth } from '../context/AuthContext'

/** One form for both login and registration. */
export default function AuthPage({ mode }) {
  const isRegister = mode === 'register'
  const [form, setForm] = useState({ email: '', password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const { login } = useAuth()
  const navigate = useNavigate()

  const update = (event) => setForm({ ...form, [event.target.name]: event.target.value })

  async function submit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      if (isRegister) await api.register(form)
      await login(form)
      navigate('/')
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-gradient-to-br from-indigo-600 to-fuchsia-600 p-4">
      <form onSubmit={submit} className="card w-full max-w-sm space-y-4 !p-8">
        <h1 className="text-2xl font-extrabold">🎟 TicketHub</h1>
        <p className="text-sm text-slate-500">{isRegister ? 'Create your account' : 'Log in to book events'}</p>
        <Alert message={error} />
        <label className="block text-sm font-medium">
          Email
          <input className="input mt-1" type="email" name="email" value={form.email} onChange={update} required />
        </label>
        <label className="block text-sm font-medium">
          Password
          <input className="input mt-1" type="password" name="password" value={form.password} onChange={update} minLength={8} required />
        </label>
        <button className="btn w-full" disabled={busy}>{isRegister ? 'Register' : 'Log in'}</button>
        <p className="text-center text-sm text-slate-500">
          {isRegister ? 'Already registered? ' : 'New here? '}
          <Link className="font-semibold text-indigo-600" to={isRegister ? '/login' : '/register'}>
            {isRegister ? 'Log in' : 'Create an account'}
          </Link>
        </p>
      </form>
    </main>
  )
}
