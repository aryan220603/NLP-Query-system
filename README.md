# NLP Query Engine for Employee Data

A natural language query system that dynamically adapts to any employee database schema (no hard-coded table/column names) and can also search unstructured documents. Exposed via FastAPI.

## Features
- Dynamic database schema introspection using SQLAlchemy Inspector
- NL-to-SQL generation guided by schema and semantic similarity
- Simple JOIN path discovery from foreign keys (no hard-coded relationships)
- Unstructured document retrieval via Sentence Transformers + cosine NN
- Dispatcher that runs SQL and/or docs search and merges results
- Sample SQLite DB and sample docs for quick start
 - React + Vite frontend UI to ingest docs and run queries

## Endpoints
- `GET /health` – service health
- `POST /ingest` – ingest documents from a directory
  - Body: `{ "source_dir": "./docs", "model": "all-MiniLM-L6-v2" }`
- `POST /query` – natural language query
  - Body: `{ "query": "How many employees joined in 2024?", "db_url": "sqlite:///./data/employee.db", "top_k": 5 }`

## Quickstart
1. Create and activate a virtual environment (recommended)
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the API:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
4. Open docs: http://127.0.0.1:8000/docs

## Frontend (React + Vite)
1. Set API base (optional; defaults to http://127.0.0.1:8000):
   - `frontend/.env.development` contains:
     ```env
     VITE_API_BASE=http://127.0.0.1:8000
     ```
2. Install Node dependencies:
   ```bash
   cd frontend
   npm install
   ```
3. Start Vite dev server:
   ```bash
   npm run dev
   ```
4. Open the UI at http://127.0.0.1:5173

The UI provides tabs for Health, Ingest, and Query. Ensure the backend is running first.

## Configuration
- Default DB: `sqlite:///./data/employee.db` (auto-initialized with sample data on first run)
- Default docs directory: `./docs`
- Environment variables can be set in a `.env` file in the project root:
  - `DB_URL` – e.g., `postgresql+psycopg2://user:pass@host:5432/dbname`
  - `EMBED_MODEL` – e.g., `sentence-transformers/all-MiniLM-L6-v2`

## Notes
- NL→SQL is heuristic and safe-limited to `SELECT` with `LIMIT`.
- The system never hard-codes schema identifiers. It introspects tables, columns, and FKs at runtime.
