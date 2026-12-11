# Misión 7: Pruebas, Métricas de Calidad y Revisión Cruzada

## 1. Medición de Indicadores (Antes vs. Después)

* **Cronometrista y auditor de registros:** Cristofer Yahir Herrera Rodríguez (`24660462`).
* **Método:** Comparación entre 5 cortes diarios realizados manualmente sobre hoja de cálculo y 5 ejecuciones auditadas en los logs de GitHub Actions.

| Corrida | Tiempo Antes (Manual) | Errores Antes | Tiempo Después (GitHub Actions) | Errores Después |
| :---: | :---: | :---: | :---: | :---: |
| **1** | `44 min 00 s` | `2` | `15.0 s` | `0` |
| **2** | `47 min 00 s` | `1` | `14.0 s` | `0` |
| **3** | `42 min 00 s` | `3` | `13.0 s` | `0` |
| **4** | `46 min 00 s` | `1` | `15.0 s` | `0` |
| **5** | `45 min 00 s` | `2` | `14.0 s` | `0` |
| **Promedio** | **44.8 min (2,688 s)** | **1.8 errores/día** | **14.2 s** | **0 errores** |

* **Mejora en tiempo operativo:** Reducción del **99.47%** (`44.8 min` $\rightarrow$ `14.2 s`).
* **Mejora en precisión:** Reducción del **100%** en errores de conversión y cálculo.
* **Tiempo de envío de alertas:** `0 segundos` de intervención manual; el envío ocurre al cierre de la ejecución automática (~14 s después de iniciar el corte).

---

## 2. Matriz de Pruebas de Requisitos y Casos Borde

| ID Prueba | Req. | Entrada suministrada | Resultado esperado | Resultado obtenido | Estado |
| :---: | :---: | :--- | :--- | :--- | :---: |
| **CP-01** | **RF1** | Lote en `Ventas_Dia` con registros `PENDIENTE` y `PROCESADO` | Lee únicamente las filas con estado `PENDIENTE`. | Filas `PROCESADO` omitidas; lote pendiente cargado completo. | **Pasa** |
| **CP-02** | **RF2** | 30 Hamburguesas (`250 g` carne, `150 ml` aderezo) | Convierte a `7.5 kg` y `4.5 L` respectivamente. | Descuento exacto en unidades base de `Inventario`. | **Pasa** |
| **CP-03** | **RF3** | Receta de 2 ingredientes donde el **2.º ingrediente tiene unidad incompatible** (`metros`) | Rechaza toda la venta sin descontar el 1.º ingrediente (atomicidad). | `Stock_Actual` del 1.º ingrediente intacto; fila marcada `ERROR`. | **Pasa** |
| **CP-04** | **RF4** | Venta con platillo inexistente (`Tacos de Pastor`) y fila con `ID_Venta` duplicado (`VTA-001`) | Registra ambos motivos en `Bitacora_Errores` y marca `ERROR`. | Bitácora documentó platillo inexistente y venta duplicada sin detener el lote. | **Pasa** |
| **CP-05** | **RF5** | 2 corridas seguidas con `Stock_Actual <= Stock_Minimo` y `0` ventas nuevas | Genera 1 sola orden `PENDIENTE` en `Lista_Compras` sin duplicar. | Segunda corrida detectó orden vigente y no duplicó la solicitud. | **Pasa** |
| **CP-06** | **RF6** | Movimientos registrados en 2 semanas ISO distintas (`2026-W49` y `2026-W50`) | Consolida solo la semana del corte, calcula `% Merma` y evita reenvío. | PDF `reporte_merma_2026-W49.pdf` con `%` exacto; bloqueo de duplicado en `Control_Reportes`. | **Pasa** |
| **CP-07** | **RNF1** | Disparador programado `cron: '0 5 * * *'` en GitHub Actions | Ejecución automática en servidor remoto sin PC local encendida. | Logs exitosos comprobados en pestaña `Actions`. | **Pasa** |
| **CP-08** | **RNF2** | Ejecución completa del workflow con generación de PDFs | Duración total menor a 20 segundos. | Promedio cronometrado de `14.2 segundos`. | **Pasa** |
| **CP-09** | **RNF3** | Auditoría estática del repositorio público | Cero credenciales expuestas en código; inyección vía `GitHub Secrets`. | Verificado sin llaves en texto plano. | **Pasa** |

---

## 3. Revisión Cruzada de Código

| Revisor | Hallazgo detectado | Acción correctiva aplicada | Commit verificable |
| :--- | :--- | :--- | :---: |
| Andrés Molina Espinosa (`AndMolina25`) | Al ejecutar el flujo dos veces seguidas el mismo día, se volvían a descontar las ventas anteriores. | Se implementó la columna `Estado` y validación de `ID_Venta` único en `procesar_inventario.py`. | `8ba3393` |
| Revisión Técnica Docente (`SCC-1007`) | El reporte semanal no filtraba por semana ISO ni calculaba porcentaje; faltaba atomicidad en recetas de varios ingredientes. | Se añadieron `Movimientos_Merma`, `Control_Reportes`, validación atómica previa de recetas y fijación de Python `3.12.4`. | *[Pegar hash del nuevo commit]* |
