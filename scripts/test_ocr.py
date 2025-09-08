# scripts/test_ocr.py
import pytesseract
from PIL import Image
import os

# (Opcional) Si NO lo agregaste al PATH, descomenta y ajusta la ruta:
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def main():
    print("✅ Versión de Tesseract detectada:")
    print(pytesseract.get_tesseract_version())

    # Crear una imagen simple en memoria para test
    from PIL import ImageDraw
    img = Image.new("RGB", (200, 60), color=(255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((10, 10), "Consumo 123 kWh", fill=(0, 0, 0))

    # Guardar imagen temporal
    temp_path = "test_ocr.png"
    img.save(temp_path)

    # Pasar la imagen por OCR
    text = pytesseract.image_to_string(Image.open(temp_path), lang="spa")
    print("\n📝 Texto OCR detectado:\n", text.strip())

    # Limpiar archivo temporal
    os.remove(temp_path)

if __name__ == "__main__":
    main()
