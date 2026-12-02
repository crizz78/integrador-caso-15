# Restaurante El Sazón del Altiplano — Automatización de Inventario y Compras (Caso 15)

Sistema automatizado en la nube para el control de inventario, conversión de porciones (`g`/`ml` a `kg`/`L`), registro de merma y generación automática de órdenes de compra mediante alertas en PDF por correo electrónico.

---

## Datos del Proyecto

* **Institución:** Instituto Tecnológico de Matehuala (TecNM Campus Matehuala)
* **Carrera:** Ingeniería en Sistemas Computacionales
* **Asignatura:** Fundamentos de Ingeniería de Software (SCC-1007)
* **Integrante:** Cristofer Yahir Herrera Rodríguez (Matrícula: `24660462` — GitHub: `@crizz78`)
* **Caso asignado:** Caso 15 — Automatización de inventario y compras en restaurante
* **Tablero Kanban (GitHub Projects):** [Ver tablero de seguimiento](https://github.com/crizz78/integrador-caso-15/projects)
* **Base de datos en la nube (Google Sheets):** `Base_Datos_Restaurante_Caso15`

---

## Demostración en Video (2 min)

* **Video de ejecución en la nube:** [Ver demostración completa (GitHub Actions + Google Sheets + Gmail)](https://pega-aqui-tu-enlace-del-video)
* **Alcance demostrado:** Ejecución desatendida en servidores de GitHub sin intervención local, conversión exacta de unidades (`g→kg`, `ml→L`), idempotencia mediante columna `Estado`, aislamiento de fallas en `Bitacora_Errores` y envío automático de reportes PDF (`lista_compras.pdf` y `reporte_merma_semanal.pdf`).

---

## Arquitectura y Stack Tecnológico

| Componente | Tecnología | Función en el sistema |
| :--- | :--- | :--- |
| **Orquestación CI/CD** | GitHub Actions (`flujo.yml`) | Ejecución programada (`cron`) y manual (`workflow_dispatch`) en `ubuntu-latest`. |
| **Motor de procesamiento** | Python `3.12` (`procesar_inventario.py`) | Validación de registros, conversión de porciones, cálculo de stock y generación de PDFs. |
| **Base de datos en la nube** | Google Sheets API (`gspread`) | Persistencia en tiempo real de `Inventario`, `Recetas`, `Ventas_Dia`, `Lista_Compras` y `Bitacora_Errores`. |
| **Reportes y notificaciones** | `fpdf2` + Gmail SMTP (SSL 465) | Creación dinámica de reportes PDF y envío automático de alertas al encargado. |
| **Seguridad** | GitHub Secrets | Almacenamiento cifrado de credenciales JSON de cuenta de servicio y contraseña de aplicación. |

---

## Índice de Entregables (Misiones 1 – 7)

1. **[Misión 1: Arranque](./README.md)** — Portada, estructura del repositorio, tablero Kanban y enlace al video demostrativo.
2. **[Misión 2: El negocio](./2-negocio.md)** — Canvas de modelo de negocio, actores, problema operativo y propuesta de valor.
3. **[Misión 3: Requisitos](./3-requisitos.md)** — Especificación de requisitos funcionales (`RF1`–`RF6`), no funcionales (`RNF1`–`RNF3`) y reglas de negocio.
4. **[Misión 4: Los planos](./4-planos.md)** — Diagrama de Casos de Uso, Diagrama de Clases en Mermaid y Matriz de Trazabilidad.
5. **[Misión 5: Las herramientas](./5-herramientas.md)** — Justificación de la arquitectura en la nube, estructura de hojas y gestión de secretos.
6. **[Misión 6: Flujo automatizado](./6-flujo.md)** — Diagrama de flujo operativo en Mermaid, control de idempotencia y manejo de errores.
7. **[Misión 7: Calidad y métricas](./7-calidad.md)** — Medición comparativa (*Antes vs. Después*), matriz de pruebas y revisión cruzada de código.

---

## Estructura del Repositorio

```text
integrador-caso-15/
├── .github/
│   └── workflows/
│       └── flujo.yml                 # Workflow de ejecución automática en GitHub Actions
├── flujo/
│   ├── procesar_inventario.py        # Script principal de lógica de inventario, PDFs y correo
│   └── requirements.txt              # Dependencias fijadas (gspread, google-auth, fpdf2)
├── .gitignore                        # Exclusión de credenciales locales y archivos temporales
├── README.md                         # Documentación principal y enlace al video
├── 2-negocio.md                      # Misión 2: Análisis del negocio
├── 3-requisitos.md                   # Misión 3: Requisitos funcionales y no funcionales
├── 4-planos.md                       # Misión 4: Diagramas UML y trazabilidad
├── 5-herramientas.md                 # Misión 5: Arquitectura y herramientas
├── 6-flujo.md                        # Misión 6: Flujo de automatización en la nube
└── 7-calidad.md                      # Misión 7: Métricas, pruebas y revisión cruzada
