import hashlib, os
from .parsers.pdf_text import extract_text as pdf_text
from .parsers.pdf_ocr import extract_text_ocr as ocr_text

# Patrones (comunes + específicos de proveedor)
from .utils.patterns import (
    # comunes
    extract_first, PAT_CONSUMO, PAT_TARIFA, PAT_SUBTOT, PAT_IMP, PAT_TOTAL,
    PAT_NUMERO_UNIDAD, PAT_CONSUMO_VENTANA,
    # gas
    PAT_CONSUMO_GAS, PAT_CONSUMO_M3,
    # AAA
    PAT_CONSUMO_AAA, PAT_TOTAL_AAA,
    # AIRE
    PAT_CONSUMO_AIRE_1, PAT_CONSUMO_AIRE_2, PAT_TARIFA_AIRE, PAT_TOTAL_AIRE,
    # BIA
    PAT_CONSUMO_BIA,
    # CELSIA
    PAT_CONSUMO_CELSIA, PAT_TARIFA_CELSIA,
)

from .utils.text_clean import numbers
from .validators import validate


# ---------- Extractor “inteligente” de consumo (fallbacks) ----------
def smart_extract_consumo(text: str, servicio_hint: str | None):
    """
    Estrategia robusta para obtener consumo y unidad.
    Orden:
      1) Regex general (PAT_CONSUMO)
      2) Ventana alrededor de 'Consumo' (PAT_CONSUMO_VENTANA)
      3) Caso específico GAS (GASCARIBE): 'CONSUMO DE GAS NATURAL ... <número>'
      4) 'número + m3'
      5) Primer 'número + unidad' que aparezca (muy general)
    """
    # 1) General (etiqueta + número + unidad)
    m = extract_first(PAT_CONSUMO, text)
    if m:
        return numbers(m[0]), (m[1] or "").lower()

    # 2) Ventana alrededor de 'Consumo'
    m = extract_first(PAT_CONSUMO_VENTANA, text)
    if m:
        return numbers(m[0]), (m[1] or "").lower()

    # 3) Caso GAS específico (GASCARIBE)
    m = PAT_CONSUMO_GAS.search(text)
    if m:
        return numbers(m.group(1)), "m3"

    # 4) “número + m3”
    m = PAT_CONSUMO_M3.search(text)
    if m:
        return numbers(m.group(1)), m.group(2).lower()

    # 5) Fallback: primer “número + unidad” que aparezca
    m = PAT_NUMERO_UNIDAD.search(text)
    if m:
        # grupo 1 = número, grupo 2 = unidad
        return numbers(m.group(1)), (m.group(2) or "").lower()

    return None, None


# ---------- Parser principal ----------
def parse_invoice(path: str, servicio_hint: str | None = None) -> dict:
    ext = os.path.splitext(path)[1].lower()
    text = ""
    try:
        if ext == ".pdf":
            text = pdf_text(path)
            if len(text) < 50:  # probablemente escaneado sin texto
                raise ValueError("PDF sin texto, usar OCR")
        else:
            text = ocr_text(path)
    except Exception:
        text = ocr_text(path)

    # Guarda el OCR/text crudo al lado del PDF para depurar
    try:
        txt_path = os.path.splitext(path)[0] + ".txt"
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(text)
    except Exception:
        pass

    # ---------- Extracción ----------
    consumo = unidad = tarifa = subtotal = impuestos = total = None

    # pistas por proveedor (por nombre de archivo y/o texto)
    name_upper = os.path.basename(path).upper()
    text_upper = text.upper()

    # --- AAA: "CONSUMO DEL MES: 4" (m3). Totales: "TOTAL ACUEDUCTO/ASEO/.../TOTAL"
    if ("AAA" in name_upper) or ("TRIPLE A" in text_upper):
        m = PAT_CONSUMO_AAA.search(text)
        if m:
            consumo = numbers(m.group(1))
            unidad = "m3"   # acueducto
        # varios "TOTAL ..."; tomamos el último (suele ser el global)
        totals = list(PAT_TOTAL_AAA.finditer(text))
        if totals:
            total = numbers(totals[-1].group(1))

    # --- AIRE (energía): "Consumo ... kWh" o "Consumo activa ... <num>"
    if consumo is None and (("AIRE" in name_upper) or ("AIR-E" in text_upper) or ("AIRE " in text_upper)):
        m = PAT_CONSUMO_AIRE_1.search(text) or PAT_CONSUMO_AIRE_2.search(text)
        if m:
            consumo = numbers(m.group(1))
            unidad = "kwh"
        m2 = PAT_TARIFA_AIRE.search(text)
        if m2:
            tarifa = numbers(m2.group(1))
        tots = list(PAT_TOTAL_AIRE.finditer(text))
        if tots:
            total = numbers(tots[-1].group(1))

    # --- BIA: "Energía activa (44.746,92 kWh x Cu $724,81)"
    if consumo is None and ("BIA" in name_upper):
        m = PAT_CONSUMO_BIA.search(text)
        if m:
            consumo = numbers(m.group(1))
            unidad = "kwh"
            # la tarifa (Cu) viene en el mismo patrón:
            #   grupo(2) es la tarifa
            try:
                tarifa = numbers(m.group(2))
            except Exception:
                pass

    # --- CELSIA: "Consumo mes: 251 kWh" y "Tarifa aplicada ... $950.67"
    if consumo is None and (("CELSIA" in name_upper) or ("CELSIA" in text_upper)):
        m = PAT_CONSUMO_CELSIA.search(text)
        if m:
            consumo = numbers(m.group(1))
            unidad = "kwh"
        m2 = PAT_TARIFA_CELSIA.search(text)
        if m2:
            tarifa = numbers(m2.group(1))

    # --- Fallbacks: si no capturamos consumo con proveedor, usa el extractor genérico
    if consumo is None:
        consumo, unidad = smart_extract_consumo(text, servicio_hint)

    # --- Resto de campos (comunes)
    if tarifa is None:
        m = extract_first(PAT_TARIFA, text)
        if m:
            tarifa = numbers(m[0])

    m = extract_first(PAT_SUBTOT, text)
    if m:
        subtotal = numbers(m[0])

    m = extract_first(PAT_IMP, text)
    if m:
        impuestos = numbers(m[0])

    if total is None:
        m = extract_first(PAT_TOTAL, text)
        if m:
            total = numbers(m[0])

    # Respaldo: si falta subtotal pero tenemos total/impuestos, estima
    if subtotal is None and total is not None:
        subtotal = (total or 0) - (impuestos or 0)

    servicio = servicio_hint or infer_service(text)  # opcional
    doc_hash = hashlib.sha256((os.path.basename(path) + str(total)).encode()).hexdigest()

    # Respaldo específico AIRE: si tenemos total e impuestos, se fija subtotal = total - impuestos
    if ("AIRE" in name_upper or "AIR-E" in text_upper or "AIRE " in text_upper):
        if total is not None and impuestos is not None:
            # Si no hay subtotal o no cuadra, se usa el estimado
            if subtotal is None or ((subtotal + (impuestos or 0)) != total):
                subtotal = (total or 0) - (impuestos or 0)

    row = {
        "servicio": servicio or "desconocido",
        "consumo": consumo,
        "unidad": (unidad or "N/A"),
        "tarifa": tarifa,
        "subtotal": subtotal,
        "impuestos": impuestos,
        "total": total,
        "fuente": path,
        "hash": doc_hash,
    }
    return row, text


# ---------- Heurística de servicio por texto ----------
def infer_service(text: str) -> str | None:
    t = text.lower()
    if any(w in t for w in ["kwh", "energía", "energia", "kilovatio"]):
        return "energia"
    if any(w in t for w in ["m3", "m³", "metros cúbicos", "gas natural"]):
        return "gas"
    if any(w in t for w in ["acueducto", "agua potable", "alcantarillado"]):
        return "agua"
    return None


# ---------- Heurística de servicio por nombre de archivo ----------
def infer_service_from_filename(filename: str) -> str | None:
    u = filename.upper()
    if any(k in u for k in ["CELSIA", "AIRE", "BIA", "ENERGIA", "ENERGÍA", "EPM_ENERGIA"]):
        return "energia"
    if any(k in u for k in ["GAS", "GASCARIBE", "VANTI", "METROGAS"]):
        return "gas"
    if any(k in u for k in ["AAA", "TRIPLE A", "ACUEDUCTO", "AGUA", "EPM_AGUA"]):
        return "agua"
    return None


# ---------- Runner ----------
def run_on_folder(folder: str, db_insert):
    from .db import ensure_schema, insert_rechazo
    ensure_schema()
    errors = []
    for name in os.listdir(folder):
        if not name.lower().endswith((".pdf", ".png", ".jpg", ".jpeg")):
            continue
        path = os.path.join(folder, name)

        # Paso una “pista” del servicio según el nombre del archivo
        servicio_hint = infer_service_from_filename(name)

        row, _ = parse_invoice(path, servicio_hint)
        errs = validate(row)
        if errs:
            errors.append((path, errs))
            insert_rechazo(path, errs)
            continue
        db_insert(row)
    return errors
