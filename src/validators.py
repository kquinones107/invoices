from .utils.text_clean import numbers 

def approx_equal(a, b, tol=0.05):
    # tolerancia relativa 5% por redondeos
    if b == 0: 
        return abs(a) < 1e-6
    return abs(a - b) / abs(b) <= tol

def validate(row: dict) -> list[str]:
    errs = []
    consumo, tarifa = row.get("consumo"), row.get("tarifa")
    subtotal, impuestos, total = row.get("subtotal"), row.get("impuestos", 0.0), row.get("total")

    # ✅ Regla 0: campos críticos no pueden ser nulos
    if consumo is None:
        errs.append("consumo no detectado")
    if total is None:
        errs.append("total no detectado")
    
    # Si no hay subtotal pero sí consumo y total e impuestos, intenta estimar:
    if subtotal is None and total is not None and impuestos is not None:
    # Estima un subtotal = total - impuestos (muy común)
        subtotal_est = (total or 0) - (impuestos or 0)
    # Si hay tarifa y consumo, verifica razonabilidad contra la estimación
        if consumo is not None and tarifa is not None:
            from math import isfinite
            if isfinite(consumo) and isfinite(tarifa):
            
                if not approx_equal(consumo * tarifa, subtotal_est):
                    errs.append("consumo*tarifa != subtotal estimado (posibles subsidios/cargos)")
    

    # Regla 1: si hay tarifa -> consumo * tarifa ≈ subtotal
    if consumo is not None and tarifa is not None and subtotal is not None:
        if not approx_equal(consumo * tarifa, subtotal):
            errs.append("consumo*tarifa != subtotal (fuera de tolerancia)")

    # Regla 2: subtotal + impuestos ≈ total
    if subtotal is not None and total is not None:
        if not approx_equal((subtotal or 0) + (impuestos or 0), total):
            errs.append("subtotal + impuestos != total (fuera de tolerancia)")

    # Regla 3: valores positivos
    for k in ["consumo","tarifa","subtotal","impuestos","total"]:
        if row.get(k) is not None and row[k] < 0:
            errs.append(f"{k} negativo")

    return errs
