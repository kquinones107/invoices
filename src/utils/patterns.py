import re

_CONS_LABELS = r"(?:Consumo(?:\s+del\s+mes|\s+del\s+periodo)?|Energ[ií]a\s+consumida|Cantidad|Volumen|Lectura\s+consumo|Lectura\s+medidor)"
_UNITS = r"(kwh|kW?h|m3|m³|m\^3)"

PAT_CONSUMO = re.compile(rf"{_CONS_LABELS}\D{{0,60}}?(\d+(?:[\.,]\d+)*)\s*{_UNITS}", re.I | re.DOTALL)
PAT_CONSUMO_VENTANA = re.compile(rf"{_CONS_LABELS}\D{{0,60}}?(\d+(?:[\.,]\d+)*)\s*{_UNITS}", re.I | re.DOTALL)
PAT_NUMERO_UNIDAD = re.compile(rf"(\d+(?:[\.,]\d+)*)\s*{_UNITS}", re.I)

PAT_TOTAL   = re.compile(r"(?:Total\s*(?:a\s*pagar)?|Importe\s*total|Total\s*factura|Total\s*mes)\D+\$?\s*(\d+(?:[\.,]\d+)*)", re.I)
PAT_SUBTOT  = re.compile(r"(?:Subtotal|Base\s*gravable|Valor\s*antes\s*de\s*impuestos|Valor\s*neto)\D+\$?\s*(\d+(?:[\.,]\d+)*)", re.I)
PAT_IMP     = re.compile(r"(?:IVA|Impuestos?|Cargos?\s*impuestos?)\D+\$?\s*(\d+(?:[\.,]\d+)*)", re.I)
PAT_TARIFA  = re.compile(r"(?:Tarifa|Precio\s*unitario|Cargo\s*unitario|Valor\s*unitario)\D+\$?\s*(\d+(?:[\.,]\d+)*)", re.I)

# GAS
PAT_CONSUMO_GAS = re.compile(
    r"CONSUMO\s+DE\s+GAS\s+NATURAL.*?(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?)",
    re.I
)
PAT_CONSUMO_M3 = re.compile(
    r"(\d+(?:[.,]\d+)*)\s*(m3|m³|m\^3)",
    re.I
)

# AAA
PAT_CONSUMO_AAA = re.compile(r"CONSUMO\s+DEL\s+MES\s*[:\-]?\s*(\d+(?:[\.,]\d+)*)", re.I)
PAT_TOTAL_AAA   = re.compile(r"(?:TOTAL\s+(?:ACUEDUCTO|ASEO)|TOTAL\s+OTROS\s+COBROS|TOTAL)\D+\$?\s*(\d+(?:[\.,]\d+)*)", re.I)

# AIRE
PAT_CONSUMO_AIRE_1 = re.compile(r"Consumo\s+(?:mes|actual|promedio)?\D{0,40}?(\d+(?:[\.,]\d+)*)\s*kwh", re.I)
PAT_CONSUMO_AIRE_2 = re.compile(r"Consumo\s+activa\D{0,20}?(\d+(?:[\.,]\d+)*)", re.I)
PAT_TARIFA_AIRE    = re.compile(r"Tarifa\s+de\s+energ[ií]a.*?\$?\s*(\d+(?:[\.,]\d+)*)", re.I)
PAT_TOTAL_AIRE = re.compile(r"TOTAL\s+A\s*PAGAR\D+\$?\s*(\d+(?:[\.,]\d+)*)", re.I)

# BIA
PAT_CONSUMO_BIA = re.compile(r"Energ[ií]a\s+activa\s*\(\s*([\d\.,]+)\s*kwh\s*x\s*Cu\s*\$?\s*([\d\.,]+)\s*\)", re.I)

# CELSIA
PAT_CONSUMO_CELSIA = re.compile(r"Consumo\s+mes\s*[:\-]?\s*(\d+(?:[\.,]\d+)*)\s*kwh", re.I)
PAT_TARIFA_CELSIA  = re.compile(r"Tarifa\s+aplicada.*?\$?\s*(\d+(?:[\.,]\d+)*)", re.I)



def extract_first(pat, text):
    m = pat.search(text)
    return m.groups() if m else None

