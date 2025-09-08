import os
import cv2
import pytesseract
from PIL import Image
import numpy as np

# Usaremos pypdfium2 (ya viene con pdfplumber) para rasterizar PDFs
import pypdfium2 as pdfium

from ..utils.text_clean import normalize_spaces

# (Opcional) Si en Windows Tesseract no está en PATH, descomenta y pon la ruta:
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def _preprocess_for_ocr(pil_img: Image.Image) -> Image.Image:
    """Binariza y mejora contraste para Tesseract."""
    img = np.array(pil_img.convert("RGB"))
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    # OTSU binarization
    gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    return Image.fromarray(gray)

def _ocr_pil(pil_img: Image.Image, lang="spa") -> str:
    return pytesseract.image_to_string(pil_img, lang=lang)

def extract_text_ocr(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()

    # Caso 1: Imagen (png/jpg/jpeg) -> OCR directo
    if ext in [".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"]:
        pil = Image.open(path)
        pil_prep = _preprocess_for_ocr(pil)
        text = _ocr_pil(pil_prep)
        return normalize_spaces(text)

    # Caso 2: PDF -> rasterizamos cada página y aplicamos OCR
    if ext == ".pdf":
        pdf = pdfium.PdfDocument(path)
        texts = []
        # 300 DPI aprox: scale = dpi / 72 => 300/72 ~= 4.1667
        scale = 300 / 72
        for i in range(len(pdf)):
            page = pdf[i]
            bitmap = page.render(scale=scale, rotation=0).to_pil()  # PIL Image
            pil_prep = _preprocess_for_ocr(bitmap)
            t = _ocr_pil(pil_prep, lang="spa+eng")
            if t:
                texts.append(t)
        return normalize_spaces(" ".join(texts))

    # Si llega aquí, no es PDF ni imagen
    raise RuntimeError("Formato no soportado para OCR.")