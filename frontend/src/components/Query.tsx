import React, { useState } from 'react'
import { apiQuery } from '../api'

export default function Query() {
  const [query, setQuery] = useState('List employees who joined in 2024')
  const [dbUrl, setDbUrl] = useState('')
  const [topK, setTopK] = useState(5)
  const [res, setRes] = useState<any | null>(null)
  const [loading, setLoading] = useState(false)

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setRes(null)
    try {
      const r = await apiQuery({ query, db_url: dbUrl || undefined, top_k: topK })
      setRes(r)
    } catch (e: any) {
      setRes({ error: e.message })
    } finally {
      setLoading(false)
    }
  }

  return (
    <section>
      <h2>Query</h2>
      <form onSubmit={submit} className="card">
        <label>
          Natural Language Query
          <textarea value={query} onChange={e=>setQuery(e.target.value)} rows={3} />
        </label>
        <div className="row">
          <label>
            DB URL (optional)
            <input value={dbUrl} onChange={e=>setDbUrl(e.target.value)} placeholder="sqlite:///./data/employee.db" />
          </label>
          <label>
            Top K
            <input type="number" min={1} max={50} value={topK} onChange={e=>setTopK(parseInt(e.target.value || '5'))} />
          </label>
        </div>
        <button type="submit" disabled={loading}>{loading ? 'Running...' : 'Run Query'}</button>
      </form>

      {res && (
        <div className="grid">
          <div>
            <h3>SQL Result</h3>
            {res.sql_result?.length ? (
              <table>
                <thead>
                  <tr>
                    {Object.keys(res.sql_result[0]).map((k) => (
                      <th key={k}>{k}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {res.sql_result.map((row: any, i: number) => (
                    <tr key={i}>
                      {Object.values(row).map((v: any, j: number) => (
                        <td key={j}>{String(v)}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <p>No SQL rows</p>
            )}
            {res.notes && (
              <details>
                <summary>Generated SQL</summary>
                <pre>{res.notes}</pre>
              </details>
            )}
          </div>

          <div>
            <h3>Docs Result</h3>
            {res.docs_result?.length ? (
              <ul>
                {res.docs_result.map((d: any, i: number) => (
                  <li key={i}>
                    <div className="doc">
                      <div className="meta">
                        <strong>{d.name}</strong>
                        <small>{d.path}</small>
                      </div>
                      <div className="score">Score: {d.score?.toFixed(3)}</div>
                      <pre>{d.text}</pre>
                    </div>
                  </li>
                ))}
              </ul>
            ) : (
              <p>No matching docs</p>
            )}
          </div>
        </div>
      )}
    </section>
  )
}
