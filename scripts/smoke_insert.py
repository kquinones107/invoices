import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from src.db import insert_factura

row = {
    "servicio": "energia",
    "proveedor": "DemoCo",
    "periodo": "2025-09",
    "consumo": 120.5,
    "unidad": "kWh",
    "tarifa": 500.0,
    "subtotal": 60250.0,
    "impuestos": 11447.5,
    "total": 71697.5,
    "moneda": "COP",
    "fuente": "demo.pdf",
    "hash": "demo-hash-001"
}
insert_factura(row)
print("Inserción OK")
