📄 README.md
#  Proyecto de Extracción y Validación de Facturas

Este proyecto implementa un **pipeline completo** para procesar facturas en PDF/imagen:

1. Lee el archivo (texto directo o escaneo vía OCR con Tesseract).
2. Extrae campos clave:  
   - servicio (energía, gas, agua, etc.)  
   - consumo + unidad  
   - tarifa  
   - subtotal  
   - impuestos  
   - total  
3. Valida reglas de negocio (consistencia matemática, valores positivos, etc.).
4. Inserta registros en **SQL Server** (tabla `facturas`) o en caso de error en **`facturas_rechazadas`**.

---

##  Requisitos

- **Python 3.10+** (se usó 3.10.3 en pruebas).
- **SQL Server Express** (local).  
  - Se conectará por defecto a `localhost\SQLEXPRESS`.
- **Tesseract OCR** (≥ 5.4).  
  - Descargar: [UB Mannheim builds](https://github.com/UB-Mannheim/tesseract/wiki)
  - Durante la instalación, seleccionar **Spanish (spa)** como idioma.

---

##  Instalación

1. Clonar o copiar el proyecto en tu máquina.  
2. Crear entorno virtual:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate


## Instalar dependencias:

pip install -r requirements.txt


## Configurar la conexión en .env (ejemplo para SQL Server Express local):

AZURE_SQL_SERVER=localhost\SQLEXPRESS
AZURE_SQL_DB=test
AZURE_SQL_USER=tu_usuario
AZURE_SQL_PASSWORD=tu_password
ODBC_DRIVER=ODBC Driver 18 for SQL Server


 Si usas autenticación de Windows, ajusta db.py para omitir UID y PWD.

##  Inicializar la Base de Datos

Crear tablas y esquema:

python -m scripts.init_db


Verás: Esquema OK.

## Insertar datos de prueba:

python scripts\smoke_insert.py


Verás: Inserción OK.

## Ejecución

Coloca tus facturas (PDF o imágenes) en una carpeta, por ejemplo facturas/.

Ejecuta:

python run.py --input "C:\ruta\a\facturas"