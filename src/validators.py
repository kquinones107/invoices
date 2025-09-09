from .utils.text_clean import numbers

def approx_equal(a, b, rel_tol=0.15, abs_tol=5000.0):
    """
    Compara con tolerancia relativa y absoluta (pesos).
    rel_tol=15% y abs_tol=$5.000 para absorber cargos fijos, subsidios y redondeos.
    """
    if a is None or b is None:
        return True
    if b == 0:
        return abs(a) <= abs_tol
    return abs(a - b) <= max(rel_tol * abs(b), abs_tol)

def validate(row: dict) -> list[str]:
    errs = []

    servicio  = row.get("servicio")
    consumo   = row.get("consumo")
    tarifa    = row.get("tarifa")
    subtotal  = row.get("subtotal")
    impuestos = row.get("impuestos", 0.0)
    total     = row.get("total")

    # 0) Campos críticos
    if consumo is None:
        errs.append("consumo no detectado")
    if total is None:
        errs.append("total no detectado")
    if errs:
        return errs

    # 1) Saneo de subtotal / impuestos respecto a total
    subtotal_est = subtotal
    if subtotal_est is None and total is not None:
        subtotal_est = (total or 0) - (impuestos or 0)

    # Si por OCR/impuestos raros da negativo, usa total como base
    if subtotal_est is not None and subtotal_est < 0:
        subtotal_est = total

    # 2) Regla “consumo × tarifa ≈ subtotal”
    # - No aplica para agua (AAA): la “tarifa” suele ser cargo base/mixto.
    # - Solo aplica si hay tarifa y es razonable.
    if servicio != "agua" and tarifa is not None and subtotal_est is not None:
        if 0 < tarifa < (subtotal_est * 10):  # filtro anti-OCR absurdo
            if not approx_equal(consumo * tarifa, subtotal_est, rel_tol=0.15, abs_tol=5000.0):
                errs.append("consumo*tarifa != subtotal (posibles cargos fijos/subsidios/redondeos)")

    # 3) Regla “subtotal + impuestos ≈ total” con tolerancias
    if subtotal_est is not None and total is not None:
        if not approx_equal((subtotal_est or 0) + (impuestos or 0), total, rel_tol=0.15, abs_tol=5000.0):
            errs.append("subtotal + impuestos != total (fuera de tolerancia)")

    # 4) Positividad (suave)
    for k in ["consumo", "tarifa", "subtotal", "impuestos", "total"]:
        if row.get(k) is not None and row[k] < 0:
            if k in ("consumo", "total"):
                errs.append(f"{k} negativo")

    return errs