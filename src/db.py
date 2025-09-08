# src/db.py
import os
import pyodbc
from .config import (
    AZURE_SQL_SERVER, AZURE_SQL_DB, AZURE_SQL_USER, AZURE_SQL_PASSWORD, ODBC_DRIVER
)

# Opcionales (con defaults sensatos)
SQL_ENCRYPT = os.getenv("SQL_ENCRYPT", "no")               # yes|no
SQL_TRUST_SERVER_CERT = os.getenv("SQL_TRUST_SERVER_CERT", "yes")  # yes|no

def _build_conn_str() -> str:
    """
    Si AZURE_SQL_USER está vacío => Windows Auth (Trusted_Connection=yes).
    Si no, usa SQL Auth (UID/PWD).
    """
    if (AZURE_SQL_USER or "").strip() == "":
        # Windows Authentication 
        return (
            f"DRIVER={{{ODBC_DRIVER}}};"
            f"SERVER={AZURE_SQL_SERVER};"
            f"DATABASE={AZURE_SQL_DB};"
            "Trusted_Connection=yes;"
            f"Encrypt={SQL_ENCRYPT};TrustServerCertificate={SQL_TRUST_SERVER_CERT};"
            "Connection Timeout=30;"
        )
    else:
        # SQL Authentication (Azure o local con usuario/clave)
        return (
            f"DRIVER={{{ODBC_DRIVER}}};"
            f"SERVER={AZURE_SQL_SERVER};"
            f"DATABASE={AZURE_SQL_DB};"
            f"UID={AZURE_SQL_USER};PWD={AZURE_SQL_PASSWORD};"
            f"Encrypt={SQL_ENCRYPT};TrustServerCertificate={SQL_TRUST_SERVER_CERT};"
            "Connection Timeout=30;"
        )

def get_conn():
    return pyodbc.connect(_build_conn_str())

def ensure_schema():
    with get_conn() as c, c.cursor() as cur:
        with open(__file__.replace("db.py", "models.sql"), "r", encoding="utf-8") as f:
            sql = f.read()
        # pyodbc no entiende 'GO', por si algún día lo agregas en el .sql:
        for stmt in [s.strip() for s in sql.split("\nGO") if s.strip()]:
            cur.execute(stmt)
        c.commit()

def insert_factura(row: dict):
    with get_conn() as c, c.cursor() as cur:
        cur.execute("""
            INSERT INTO dbo.facturas
            (servicio, proveedor, periodo, consumo, unidad, tarifa, subtotal, impuestos, total, moneda, fuente, hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            row["servicio"], row.get("proveedor"), row.get("periodo"),
            row["consumo"], row["unidad"], row.get("tarifa"),
            row.get("subtotal"), row.get("impuestos"), row["total"],
            row.get("moneda", "COP"), row.get("fuente"), row.get("hash")
        ))
        c.commit()

def insert_rechazo(fuente: str, motivos: list[str]):
    with get_conn() as c, c.cursor() as cur:
        cur.execute("""
            INSERT INTO dbo.facturas_rechazadas (fuente, motivo)
            VALUES (?, ?)
        """, (fuente, "; ".join(motivos)))
        c.commit()


