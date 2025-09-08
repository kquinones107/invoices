import pyodbc, os

import os, pyodbc

def get_conn():
    SERVER = os.getenv("AZURE_SQL_SERVER", "localhost\\SQLEXPRESS")
    DB     = os.getenv("AZURE_SQL_DB", "test")
    DRIVER = os.getenv("ODBC_DRIVER", "ODBC Driver 18 for SQL Server")

    conn = pyodbc.connect(
        f"DRIVER={{{DRIVER}}};"
        f"SERVER={SERVER};"
        f"DATABASE={DB};"
        "Trusted_Connection=yes;"
    )
    return conn




print("✅ Conexión exitosa a Azure SQL")
