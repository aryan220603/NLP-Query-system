import React, { useEffect, useState } from 'react'
import { apiHealth } from '../api'

export default function Health() {
  const [status, setStatus] = useState('checking...')

  useEffect(() => {
    apiHealth().then(ok => setStatus(ok ? 'ok' : 'down')).catch(() => setStatus('down'))
  }, [])

  return (
    <section>
      <h2>Health</h2>
      <p>API status: <strong className={status === 'ok' ? 'ok' : 'down'}>{status}</strong></p>
    </section>
  )
}
