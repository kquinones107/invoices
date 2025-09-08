import argparse
from src.pipeline import run_on_folder
from src.db import insert_factura

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="Carpeta con facturas PDF/imagen")
    args = ap.parse_args()

    errs = run_on_folder(args.input, insert_factura)
    if errs:
        print("Archivos con errores de validación:")
        for path, e in errs:
            print("-", path, "=>", "; ".join(e))
    else:
        print("Procesamiento completado sin errores")
