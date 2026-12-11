# Automatización de Inventario, Compras y Merma — Restaurante El Sazón del Altiplano (Caso 15)

* **Estudiante:** Cristofer Yahir Herrera Rodríguez (`24660462`)
* **Materia:** Fundamentos de Ingeniería de Software (`SCC-1007`) — Instituto Tecnológico de Matehuala
* **Video de demostración (2 min):** [Ver recorrido completo del sistema](https://youtu.be/863Ea71EHWw)
* **Tablero Kanban (Público):** [Ver tablero en GitHub Projects](https://github.com/users/crizz78/projects)

---

## Arquitectura y Stack Tecnológico

* **Orquestación en la nube:** GitHub Actions (`ubuntu-24.04` con `Python 3.12.4` exacto y disparador `cron` + `workflow_dispatch`).
* **Base de datos operativa:** Google Sheets (`Base_Datos_Restaurante_Caso15`) estructurada en 7 pestañas: `Inventario`, `Recetas`, `Ventas_Dia`, `Lista_Compras`, `Bitacora_Errores`, `Movimientos_Merma` y `Control_Reportes`.
* **Reportes y alertas:** Generación de PDFs con `fpdf2` (`lista_compras.pdf` y `reporte_merma_<Semana_ISO>.pdf`) y envío automatizado vía Gmail SMTP con credenciales cifradas en `GitHub Secrets`.

---

## Índice del Repositorio

* [`1-vision.md`](1-vision.md) — Definición del problema, alcance e indicadores de éxito.
* [`2-negocio.md`](2-negocio.md) — Lienzo de Modelo de Negocio (Business Model Canvas) y estimación de ahorros.
* [`3-requisitos.md`](3-requisitos.md) — Requisitos funcionales (`RF1`–`RF6`), no funcionales (`RNF1`–`RNF3`) y reglas de negocio.
* [`4-planos.md`](4-planos.md) — Diagramas UML (Casos de Uso y Clases en Mermaid) y Matriz de Trazabilidad.
* [`5-herramientas.md`](5-herramientas.md) — Justificación técnica del stack y versiones fijadas.
* [`6-flujo.md`](6-flujo.md) — Flujo operativo, arquitectura de automatización y ejecución en la nube.
* [`7-calidad.md`](7-calidad.md) — Métricas Antes vs. Después, matriz de pruebas (`CP-01` a `CP-09`) y revisión cruzada vinculada a commits.
* [`flujo/`](flujo/) — Código fuente en Python (`procesar_inventario.py`) y dependencias (`requirements.txt`).
* [`evidencias/`](evidencias/) — PDFs generados en producción y capturas de las 3 corridas de validación.
