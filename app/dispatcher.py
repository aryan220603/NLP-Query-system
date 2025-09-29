from typing import Dict, List

from .db_introspect import get_engine, introspect_schema, run_select
from .nl2sql import generate_sql
from .config import DEFAULT_DB_URL, MAX_SQL_ROWS
from .vector_store import LocalVectorStore


def dispatch_query(query: str, db_url: str = DEFAULT_DB_URL, top_k: int = 5):
    # Always try both sources, then merge
    sql_rows = []
    used_sql = None
    try:
        engine = get_engine(db_url)
        schema = introspect_schema(engine)
        sql = generate_sql(schema, query, limit=min(MAX_SQL_ROWS, max(10, top_k * 20)))
        sql_rows = run_select(engine, sql, limit=min(MAX_SQL_ROWS, max(10, top_k * 20)))
        used_sql = sql
    except Exception as e:
        sql_rows = [{"error": str(e)}]

    vstore = LocalVectorStore()
    docs = vstore.query(query, top_k=top_k)

    return sql_rows, docs, used_sql
