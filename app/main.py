from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict

from .config import DEFAULT_DB_URL, DEFAULT_DOCS_DIR
from .schemas import IngestRequest, QueryRequest, QueryResponse
from .dispatcher import dispatch_query
from .vector_store import LocalVectorStore
from .sample_data import ensure_sample_db, ensure_sample_docs
import os
from .sample_data import DB_PATH

app = FastAPI(title="NLP Query Engine for Employee Data")

# CORS for local dev frontends (Vite default port 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*",  # adjust for production
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    # Initialize sample db and docs for quick start
    ensure_sample_db()
    ensure_sample_docs()

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/ingest", response_model=Dict)
async def ingest(req: IngestRequest):
    vstore = LocalVectorStore(model_name=req.model)
    count = vstore.ingest_files(req.source_dir or DEFAULT_DOCS_DIR)
    return {"ingested": count}

@app.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest):
    db_url = req.db_url or DEFAULT_DB_URL
    sql_rows, docs, used_sql = dispatch_query(req.query, db_url=db_url, top_k=req.top_k)
    return QueryResponse(sql_result=sql_rows, docs_result=docs, used_db_url=db_url, notes=used_sql)

@app.post("/admin/reseed", response_model=Dict)
async def admin_reseed():
    # Force reseed: remove existing SQLite file, then run ensure_sample_db
    try:
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)
    except Exception:
        pass
    db_url = ensure_sample_db()
    return {"status": "ok", "db_url": db_url}
