const API_BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000'

type QueryRequest = {
  query: string
  db_url?: string
  top_k?: number
}

export async function apiHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/health`)
    return res.ok
  } catch {
    return false
  }
}

export async function apiIngest(source_dir: string, model: string): Promise<{ingested: number}> {
  const res = await fetch(`${API_BASE}/ingest`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ source_dir, model })
  })
  if (!res.ok) throw new Error(`Ingest failed: ${res.status}`)
  return res.json()
}

export async function apiQuery(req: QueryRequest) {
  const res = await fetch(`${API_BASE}/query`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req)
  })
  if (!res.ok) throw new Error(`Query failed: ${res.status}`)
  return res.json()
}
