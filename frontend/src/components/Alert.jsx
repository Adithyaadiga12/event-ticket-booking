const STYLES = {
  error: 'border-rose-200 bg-rose-50 text-rose-700',
  success: 'border-emerald-200 bg-emerald-50 text-emerald-700',
}

export default function Alert({ type = 'error', message }) {
  if (!message) return null
  return (
    <p role="alert" className={`rounded-lg border px-3 py-2 text-sm ${STYLES[type]}`}>
      {message}
    </p>
  )
}
