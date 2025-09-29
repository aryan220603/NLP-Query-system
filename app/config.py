import os
from dotenv import load_dotenv

load_dotenv()

DEFAULT_DB_URL = os.getenv("DB_URL", "sqlite:///./data/employee.db")
DEFAULT_DOCS_DIR = os.getenv("DOCS_DIR", "./docs")
DEFAULT_EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
MAX_SQL_ROWS = int(os.getenv("MAX_SQL_ROWS", "200"))

DATA_DIR = os.getenv("DATA_DIR", "./data")
VSTORE_PATH = os.getenv("VSTORE_PATH", os.path.join(DATA_DIR, "embeddings.npz"))
VSTORE_META = os.getenv("VSTORE_META", os.path.join(DATA_DIR, "embeddings_meta.json"))
SEED_VERSION_FILE = os.getenv("SEED_VERSION_FILE", os.path.join(DATA_DIR, "seed_version.txt"))
