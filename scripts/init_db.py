# scripts/init_db.py
from src.db import ensure_schema

if __name__ == "__main__":
    ensure_schema()
    print("Esquema OK")
