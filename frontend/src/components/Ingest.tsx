import React, { useState } from 'react'
import { apiIngest } from '../api'

export default function Ingest() {
  const [sourceDir, setSourceDir] = useState('./docs')
  const [model, setModel] = useState('sentence-transformers/all-MiniLM-L6-v2')
  const [result, setResult] = useState<string>('')
  const [loading, setLoading] = useState(false)

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setResult('')
    try {
      const r = await apiIngest(sourceDir, model)
      setResult(`Ingested ${r.ingested} documents`)
    } catch (e: any) {
      setResult(`Error: ${e.message}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section>
      <h2>Ingest Documents</h2>
      <form onSubmit={submit} className="card">
        <label>
          Source Directory
          <input value={sourceDir} onChange={e=>setSourceDir(e.target.value)} placeholder="./docs" />
        </label>
        <label>
          Model
          <input value={model} onChange={e=>setModel(e.target.value)} />
        </label>
        <button type="submit" disabled={loading}>{loading ? 'Ingesting...' : 'Ingest'}</button>
      </form>
      {result && <div className="result">{result}</div>}
    </section>
  )
}
