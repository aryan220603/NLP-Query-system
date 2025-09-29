from typing import Dict, List, Tuple, Optional
import re
import itertools
from collections import deque, defaultdict

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def _tokenize(text: str) -> List[str]:
    text = re.sub(r"[^a-zA-Z0-9_ ]+", " ", text.lower())
    return [t for t in text.split() if t]


def build_schema_corpus(schema: Dict) -> Dict:
    # Build corpus of identifiers for similarity
    table_texts = {}
    col_texts = {}
    for t in schema["tables"]:
        table_texts[t] = " ".join(_tokenize(t))
        for c in schema["columns"][t]:
            name = c["name"]
            col_texts[(t, name)] = " ".join(_tokenize(f"{t} {name}"))
    return {"tables": table_texts, "columns": col_texts}


def choose_relevant(schema: Dict, query: str, top_tables: int = 2, top_cols: int = 5):
    corp = build_schema_corpus(schema)
    q = [" ".join(_tokenize(query))]
    # Tables
    table_keys = list(corp["tables"].keys())
    tv = TfidfVectorizer().fit([corp["tables"][k] for k in table_keys] + q)
    tmat = tv.transform([corp["tables"][k] for k in table_keys])
    tq = tv.transform(q)
    t_scores = cosine_similarity(tmat, tq).ravel()
    top_t_idx = t_scores.argsort()[::-1][:top_tables]
    chosen_tables = [table_keys[i] for i in top_t_idx]

    # Columns
    col_keys = list(corp["columns"].keys())
    cv = TfidfVectorizer().fit([corp["columns"][k] for k in col_keys] + q)
    cmat = cv.transform([corp["columns"][k] for k in col_keys])
    cq = cv.transform(q)
    c_scores = cosine_similarity(cmat, cq).ravel()
    top_c_idx = c_scores.argsort()[::-1][:top_cols]
    chosen_cols = [col_keys[i] for i in top_c_idx]

    return chosen_tables, chosen_cols


def _build_fk_graph(schema: Dict):
    graph = defaultdict(list)
    for t, fk_list in schema["foreign_keys"].items():
        for fk in fk_list:
            rt = fk.get("referred_table")
            if not rt:
                continue
            graph[t].append(rt)
            graph[rt].append(t)
    return graph


def _find_join_path(graph, start: str, goal: str) -> Optional[List[str]]:
    if start == goal:
        return [start]
    q = deque([(start, [start])])
    seen = {start}
    while q:
        node, path = q.popleft()
        for nb in graph.get(node, []):
            if nb in seen:
                continue
            if nb == goal:
                return path + [nb]
            seen.add(nb)
            q.append((nb, path + [nb]))
    return None


def _extract_numeric_filters(query: str) -> List[Tuple[str, str]]:
    # naive patterns for year and numbers
    q = query.lower()
    filters = []
    m = re.search(r"(\d{4})", q)
    if m:
        filters.append(("year", m.group(1)))
    m2 = re.search(r"(\d+)", q)
    if m2:
        filters.append(("num", m2.group(1)))
    return filters


def generate_sql(schema: Dict, query: str, limit: int = 100) -> str:
    tables, cols = choose_relevant(schema, query)
    # Choose a primary table by table similarity
    main_table = tables[0] if tables else schema["tables"][0]

    # Columns for SELECT
    select_cols = []
    for (t, c) in cols:
        if t == main_table:
            select_cols.append(f"{t}.{c}")
    if not select_cols:
        # fallback select star limited
        select_cols = [f"{main_table}.*"]

    # Simple joins to include other top table if needed
    join_tables = [t for t in tables if t != main_table]
    joins = []
    if join_tables:
        graph = _build_fk_graph(schema)
        for jt in join_tables:
            path = _find_join_path(graph, main_table, jt)
            if not path or len(path) < 2:
                continue
            # Build join chain from path using FK metadata
            for i in range(len(path) - 1):
                a, b = path[i], path[i + 1]
                # find FK between a and b
                fk = None
                for x in schema["foreign_keys"][a]:
                    if x.get("referred_table") == b:
                        fk = (a, x)
                        break
                if not fk:
                    for x in schema["foreign_keys"][b]:
                        if x.get("referred_table") == a:
                            fk = (b, x)
                            break
                if not fk:
                    continue
                src_table, fkinfo = fk
                tgt_table = fkinfo["referred_table"]
                src_cols = fkinfo["constrained_columns"]
                tgt_cols = fkinfo.get("referred_columns") or ["id"]
                on_clause = " AND ".join([
                    f"{src_table}.{s} = {tgt_table}.{t}" for s, t in zip(src_cols, tgt_cols)
                ])
                joins.append(f"JOIN {tgt_table} ON {on_clause}")

    where_clauses = []
    # Heuristic numeric filters (e.g., year, counts)
    nums = _extract_numeric_filters(query)
    if nums:
        for k, v in nums:
            # try to map to likely date/year columns
            for c in schema["columns"][main_table]:
                name = c["name"].lower()
                if k == "year" and ("year" in name or "date" in name or name.endswith("_at")):
                    where_clauses.append(f"strftime('%Y', {main_table}.{c['name']}) = '{v}'")
                    break

    where_sql = (" WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

    sql = f"SELECT {', '.join(select_cols)} FROM {main_table} "
    if joins:
        sql += " ".join(joins) + " "
    sql += where_sql
    sql = sql.strip() + f" LIMIT {limit}"
    return sql
