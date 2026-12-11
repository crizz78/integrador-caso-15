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
```

---

## 2. Diagrama de Clases (Estructura Lógica)

```mermaid
classDiagram
    class Insumo {
        +String id_insumo
        +String nombre
        +String unidad_inventario
        +Float stock_actual
        +Float stock_minimo
        +Float merma_acumulada
        +Float costo_unitario
        +descontar(Float consumo, Float merma) void
        +requiereReposicion() Boolean
    }

    class Receta {
        +String platillo
        +List~IngredientePorcion~ ingredientes
        +validarDisponibilidad(Map inventario, Float cantidad) Boolean
    }

    class VentaDia {
        +String id_venta
        +Date fecha
        +String platillo
        +Float cantidad_vendida
        +Float merma_reportada
        +String estado
        +marcarEstado(String nuevo_estado) void
    }

    class MovimientoMerma {
        +Date fecha
        +String semana_iso
        +String id_insumo
        +Float consumo_base
        +Float merma_base
        +calcularPorcentajeMerma() Float
    }

    class GeneradorReportesPDF {
        +generarOrdenCompra(List items, String ruta) String
        +generarReporteMermaSemanal(String semana, Map resumen, String ruta) Float
        +enviarCorreoSMTP(String destino, String asunto, List adjuntos) void
    }

    Receta "1" *-- "1..*" Insumo : consume
    VentaDia "1" --> "1" Receta : referencia
    VentaDia "1" --> "1..*" MovimientoMerma : genera
    Insumo "1" --> "0..*" MovimientoMerma : registra
    GeneradorReportesPDF ..> Insumo : consulta
    GeneradorReportesPDF ..> MovimientoMerma : consolida
```

---

## 3. Matriz de Trazabilidad (Requisitos -> Diseño -> Implementación -> Prueba)

| ID Requisito | Descripción resumida | Caso de Uso / Clase | Función / Módulo en Código | Caso de Prueba (`7-calidad.md`) |
| :--- | :--- | :--- | :--- | :---: |
| **RF1** | Lectura de lote diario de ventas pendientes en Google Sheets | `UC1` / `VentaDia` | `main()` — lectura de `Ventas_Dia` | `CP-01` |
| **RF2** | Conversión exacta de unidades (`g->kg`, `ml->L`) y rechazo de incompatibles | `UC2` / `Receta` | `convertir_a_unidad_base()` | `CP-02` |
| **RF3** | Validación atómica de receta completa y descuento de stock + merma | `UC3` / `Insumo` | `main()` — fases de validación y aplicación | `CP-03` |
| **RF4** | Aislamiento de platillos inexistentes, stock insuficiente y ventas duplicadas | `UC4` / `VentaDia` | Bloque `try-except` + `Bitacora_Errores` | `CP-04` |
| **RF5** | Detección de stock mínimo y generación de orden de compra sin duplicados | `UC5` / `GeneradorReportesPDF` | `generar_pdf_compras()` + filtro `PENDIENTE` | `CP-05` |
| **RF6** | Corte semanal dominical de merma, cálculo de % respecto al consumo y reinicio | `UC6` / `MovimientoMerma` | `generar_pdf_merma_semanal()` + `Control_Reportes` | `CP-06` |
| **RNF1** | Ejecución desatendida en servidores Linux de GitHub Actions | Orquestador Cloud | `.github/workflows/flujo.yml` (`cron`) | `CP-07` |
| **RNF2** | Tiempo de ejecución total del lote menor a 20 segundos | Rendimiento Cloud | Pipeline `ubuntu-24.04` + Python `3.12.4` | `CP-08` |
| **RNF3** | Protección de credenciales mediante variables de entorno cifradas | Seguridad Cloud | `os.environ` + `GitHub Secrets` | `CP-09` |
