# Misión 4: Planos del Sistema (Modelado UML y Trazabilidad)

## 1. Diagrama de Casos de Uso

```mermaid
flowchart LR
    Encargado(["👤 Encargado de Cocina / Almacén"])
    Cron(["🕒 Reloj Cron (GitHub Actions)"])
    Correo(["📧 Servicio Gmail SMTP"])

    subgraph Sistema ["Sistema Automatizado de Inventario - Caso 15"]
        UC1(["RF1: Leer lote de ventas diarias"])
        UC2(["RF2: Convertir porciones (g/ml -> kg/L)"])
        UC3(["RF3: Validar receta atómica y descontar stock"])
        UC4(["RF4: Aislar errores y duplicados en bitácora"])
        UC5(["RF5: Generar orden de compra sin duplicados"])
        UC6(["RF6: Consolidar reporte semanal de merma (%)"])
    end

    Encargado --> UC1
    Cron --> UC1
    UC1 --> UC2
    UC2 --> UC3
    UC3 -.->|si falla validación| UC4
    UC3 --> UC5
    UC3 --> UC6
    UC5 --> Correo
    UC6 --> Correo
