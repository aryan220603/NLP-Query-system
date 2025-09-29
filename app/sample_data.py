import os
from sqlalchemy import create_engine, text

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DB_PATH = os.path.join(DATA_DIR, "employee.db")
DB_URL = f"sqlite:///{DB_PATH}"

def ensure_sample_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    if os.path.exists(DB_PATH) and os.path.getsize(DB_PATH) > 0:
        return DB_URL
    engine = create_engine(DB_URL, future=True)
    schema_sql = """
    CREATE TABLE IF NOT EXISTS departments (
        id INTEGER PRIMARY KEY,
        name TEXT
    );
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY,
        first_name TEXT,
        last_name TEXT,
        email TEXT,
        department_id INTEGER,
        title TEXT,
        salary INTEGER,
        hired_at TEXT,
        FOREIGN KEY(department_id) REFERENCES departments(id)
    );
    INSERT INTO departments (id, name) VALUES
        (1, 'Engineering'), (2, 'Sales'), (3, 'HR');
    INSERT INTO employees (first_name, last_name, email, department_id, title, salary, hired_at) VALUES
        ('Alice','Nguyen','alice@example.com',1,'Software Engineer',140000,'2023-03-12'),
        ('Bob','Singh','bob@example.com',1,'Data Engineer',135000,'2024-07-01'),
        ('Carol','Diaz','carol@example.com',2,'Account Executive',120000,'2022-11-02'),
        ('Dan','Ibrahim','dan@example.com',3,'HR Manager',110000,'2021-05-20');
    """
    statements = [s.strip() for s in schema_sql.split(';') if s.strip()]
    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))
    return DB_URL


def ensure_sample_docs():
    docs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs")
    os.makedirs(docs_dir, exist_ok=True)
    p1 = os.path.join(docs_dir, "benefits.txt")
    if not os.path.exists(p1):
        with open(p1, "w", encoding="utf-8") as f:
            f.write("""Benefits Overview\n\nEmployees receive health, dental, and vision coverage. PTO accrues monthly. 401k matching up to 4%.\n""")
    p2 = os.path.join(docs_dir, "policies.md")
    if not os.path.exists(p2):
        with open(p2, "w", encoding="utf-8") as f:
            f.write("""# HR Policies\n\nThe standard work week is 40 hours. Remote work is supported. New hires have a 90-day probation period.\n""")
    return docs_dir
