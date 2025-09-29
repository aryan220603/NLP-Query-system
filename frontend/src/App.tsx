import React, { useEffect, useState } from 'react'
import { apiHealth } from './api'
import Health from './components/Health'
import Ingest from './components/Ingest'
import Query from './components/Query'

export default function App() {
  const [active, setActive] = useState<'health'|'ingest'|'query'>('query')
  const [status, setStatus] = useState<string>('checking...')

  useEffect(() => {
    apiHealth().then(ok => setStatus(ok ? 'ok' : 'down')).catch(() => setStatus('down'))
  }, [])

  return (
    <div className="container">
      <header>
        <h1>NLP Employee Query</h1>
        <div className={`status ${status === 'ok' ? 'ok' : 'down'}`}>API: {status}</div>
      </header>

      <nav>
        <button className={active==='query'? 'active':''} onClick={()=>setActive('query')}>Query</button>
        <button className={active==='ingest'? 'active':''} onClick={()=>setActive('ingest')}>Ingest Docs</button>
        <button className={active==='health'? 'active':''} onClick={()=>setActive('health')}>Health</button>
      </nav>

      <main>
        {active === 'health' && <Health />}
        {active === 'ingest' && <Ingest />}
        {active === 'query' && <Query />}
      </main>

      <footer>
        <small>API Base: {import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000'}</small>
      </footer>
    </div>
  )
}
