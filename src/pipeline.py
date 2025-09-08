import hashlib, os
from .parsers.pdf_text import extract_text as pdf_text
from .parsers.pdf_ocr import extract_text_ocr as ocr_text
from .utils.patterns import extract_first, PAT_CONSUMO, PAT_TARIFA, PAT_SUBTOT, PAT_IMP, PAT_TOTAL
from .utils.text_clean import numbers
from .validators import validate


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

    try:
        txt_path = os.path.splitext(path)[0] + ".txt"
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(text)
    except Exception:
        pass

    consumo = unidad = tarifa = subtotal = impuestos = total = None

    if (m := extract_first(PAT_CONSUMO, text)):
        consumo, unidad = numbers(m[0]), (m[1] or "").lower()
    if (m := extract_first(PAT_TARIFA, text)):
        tarifa = numbers(m[0])
    if (m := extract_first(PAT_SUBTOT, text)):
        subtotal = numbers(m[0])
    if (m := extract_first(PAT_IMP, text)):
        impuestos = numbers(m[0])
    if (m := extract_first(PAT_TOTAL, text)):
        total = numbers(m[0])

    servicio = servicio_hint or infer_service(text)  # opcional
    doc_hash = hashlib.sha256((os.path.basename(path) + str(total)).encode()).hexdigest()

    row = {
        "servicio": servicio or "desconocido",
        "consumo": consumo,
        "unidad": unidad or "N/A",
        "tarifa": tarifa,
        "subtotal": subtotal,
        "impuestos": impuestos,
        "total": total,
        "fuente": path,
        "hash": doc_hash,
    }
    return row, text

def infer_service(text: str) -> str | None:
    t = text.lower()
    if any(w in t for w in ["kwh","energía","energia","kilovatio"]): return "energia"
    if any(w in t for w in ["m3","metros cúbicos","gas natural"]): return "gas"
    if any(w in t for w in ["acueducto","agua potable","alcantarillado"]): return "agua"
    return None

def run_on_folder(folder: str, db_insert):
    from .db import ensure_schema, insert_rechazo
    ensure_schema()
    errors = []
    for name in os.listdir(folder):
        if not name.lower().endswith((".pdf",".png",".jpg",".jpeg")): 
            continue
        path = os.path.join(folder, name)
        row, _ = parse_invoice(path)
        errs = validate(row)
        if errs:
            errors.append((path, errs))
            insert_rechazo(path, errs)
            continue
        db_insert(row)
    return errors
