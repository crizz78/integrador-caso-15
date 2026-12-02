# Misión 4: Modelo de Análisis y Planos del Sistema

## 1. Diagrama de Casos de Uso

```mermaid
flowchart LR
    Cron(["🕒 Temporizador Cron / GitHub Actions"])
    Admin(["👤 Encargado / Docente"])
    Sheets[("☁️ Google Sheets API")]
    Correo(["📧 Servicio Gmail SMTP"])

    subgraph Sistema ["Sistema de Automatización de Inventario - Caso 15"]
        CU1(["CU1: Leer ventas y mermas del día"])
        CU2(["CU2: Convertir porciones (g/ml) a almacén (kg/L)"])
        CU3(["CU3: Validar datos y registrar errores"])
        CU4(["CU4: Descontar insumos del inventario"])
        CU5(["CU5: Generar y enviar lista de compras por mínimo"])
        CU6(["CU6: Generar reporte semanal de merma"])
    end

    Cron --> CU1
    Admin -.->|Disparo manual| CU1
    Admin -->|Captura ventas y merma| Sheets
    CU1 <--> Sheets
    CU1 --> CU2
    CU1 --> CU3
    CU2 --> CU4
    CU4 <--> Sheets
    CU4 --> CU5
    CU5 --> Correo
    Cron --> CU6
    CU6 <--> Sheets
    CU6 --> Correo
