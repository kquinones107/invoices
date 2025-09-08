import re

def normalize_spaces(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip()

def numbers(s: str) -> float:
    # Soporta comas de miles y coma/punto decimal
    s = s.replace(".", "").replace(",", ".")
    return float(re.sub(r"[^\d\.]", "", s))
