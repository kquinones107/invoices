IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'facturas')
BEGIN
  CREATE TABLE dbo.facturas (
    id INT IDENTITY(1,1) PRIMARY KEY,
    servicio NVARCHAR(20) NOT NULL,           -- energia | gas | agua
    proveedor NVARCHAR(100) NULL,             -- opcional
    periodo NVARCHAR(20) NULL,                -- ej. 2025-02
    consumo DECIMAL(18,4) NOT NULL,
    unidad NVARCHAR(10) NOT NULL,             -- kWh, m3, etc.
    tarifa DECIMAL(18,6) NULL,
    subtotal DECIMAL(18,2) NULL,
    impuestos DECIMAL(18,2) NULL,
    total DECIMAL(18,2) NOT NULL,
    moneda NVARCHAR(5) DEFAULT 'COP',
    fuente NVARCHAR(255) NULL,                -- ruta archivo
    hash NVARCHAR(64) NULL,                   -- para evitar duplicados
    created_at DATETIME2 DEFAULT SYSUTCDATETIME()
  );
END

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'facturas_rechazadas')
BEGIN
  CREATE TABLE dbo.facturas_rechazadas (
    id INT IDENTITY(1,1) PRIMARY KEY,
    fuente NVARCHAR(255) NOT NULL,
    motivo NVARCHAR(4000) NOT NULL,
    created_at DATETIME2 DEFAULT SYSUTCDATETIME()
  );
END

