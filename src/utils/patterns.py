import re

# Cantidad/consumo: contempla variantes frecuentes y unidades
PAT_CONSUMO = re.compile(
    r"(?:Consumo(?:\s+del\s+mes)?|Energ[ií]a\s+consumida|Cantidad|Volumen|Lectura\s+consumo)"
    r"\D+(\d+(?:[\.,]\d+)*)\s*(kwh|kW?h|m3|m³|m\^3)",
    re.I
)

# Tarifa / precio unitario
PAT_TARIFA = re.compile(
    r"(?:Tarifa|Precio\s*unitario|Cargo\s*unitario|Valor\s*unitario)"
    r"\D+\$?\s*(\d+(?:[\.,]\d+)*)",
    re.I
)

# Subtotal / base
PAT_SUBTOT = re.compile(
    r"(?:Subtotal|Base\s*gravable|Valor\s*antes\s*de\s*impuestos|Valor\s*neto)"
    r"\D+\$?\s*(\d+(?:[\.,]\d+)*)",
    re.I
)

# Impuestos / IVA
PAT_IMP = re.compile(
    r"(?:IVA|Impuestos?|Cargos?\s*impuestos?)"
    r"\D+\$?\s*(\d+(?:[\.,]\d+)*)",
    re.I
)

# Total a pagar
PAT_TOTAL = re.compile(
    r"(?:Total\s*(?:a\s*pagar)?|Importe\s*total|Total\s*factura|Total\s*facturable)"
    r"\D+\$?\s*(\d+(?:[\.,]\d+)*)",
    re.I
)

# Consumo de gas natural (ej. "CONSUMO DE GAS NATURAL und 1 1,962,265 ...")
PAT_CONSUMO_GAS = re.compile(
    r"CONSUMO\s+DE\s+GAS\s+NATURAL.*?(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?)",
    re.I
)

# Equivalente con M3 (ej. "653 M3")
PAT_CONSUMO_M3 = re.compile(
    r"(\d+(?:[.,]\d+)*)\s*(m3|m³|m\^3)",
    re.I
)

def extract_first(pat, text):
    m = pat.search(text)
    return m.groups() if m else None

