from typing import Dict, List, Tuple
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import Engine


def get_engine(db_url: str) -> Engine:
    return create_engine(db_url, future=True)


def introspect_schema(engine: Engine) -> Dict:
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    columns = {t: inspector.get_columns(t) for t in tables}
    fks = {t: inspector.get_foreign_keys(t) for t in tables}
    return {
        "tables": tables,
        "columns": columns,  # list of dicts with name/type
        "foreign_keys": fks,  # list of dicts with constrained_columns/referred_table/referred_columns
    }


def run_select(engine: Engine, sql: str, params: Dict = None, limit: int = 200) -> List[Dict]:
    # Guard rails: only allow SELECT and enforce LIMIT
    sql_norm = sql.strip().lower()
    if not sql_norm.startswith("select"):
        raise ValueError("Only SELECT statements are allowed")
    if " limit " not in sql_norm:
        sql = sql.rstrip(" ;") + f" LIMIT {limit}"

    with engine.connect() as conn:
        result = conn.execute(text(sql), params or {})
        rows = [dict(r._mapping) for r in result]
    return rows
