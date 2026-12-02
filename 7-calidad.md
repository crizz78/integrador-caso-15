# Misión 7: Pruebas, Métricas de Calidad y Revisión Cruzada

## 1. Medición de Indicadores (Antes vs. Después)

Tiempos y errores medidos cronometrando 5 cortes diarios realizados manualmente en hoja de cálculo frente a 5 ejecuciones automatizadas en GitHub Actions:

| Indicador | Antes (a mano — 5 registros) | Después (automatizado) | Mejora obtenida |
| :--- | :---: | :---: | :---: |
| **Tiempo por corte diario** | `44 min`, `47 min`, `42 min`, `46 min`, `45 min` (**Promedio: 44.8 min**) | **14.2 segundos** (promedio de ejecución en nube) | **99.4% de reducción** en tiempo operativo |
| **Errores de conversión / cálculo** | `2`, `1`, `3`, `1`, `2` (**Promedio: 1.8 errores/día**) | **0 errores** (conversión exacta `g→kg` y `ml→L`) | **100% de precisión** en descuentos |
| **Tiempo de detección y envío de lista de compras** | `18 min`, `20 min`, `15 min`, `19 min`, `18 min` (**Promedio: 18.0 min**) | **0 segundos manuales** (correo + PDF automático al bajar del mínimo) | Notificación inmediata sin intervención humana |

---

## 2. Matriz de Pruebas de Requisitos

| ID | Caso de prueba ejecutado | Criterio «Se cumple si…» | Resultado |
| :--- | :--- | :--- | :---: |
| **RF1** | Lectura de lote de ventas diarias en `Ventas_Dia` | Lee todos los registros pendientes sin omitir filas válidas. | **Pasa** |
| **RF2** | Venta de 30 Hamburguesas Clásicas (`250 g` carne y `150 ml` aderezo c/u) | Descuenta exactamente `7.5 kg` de carne y `4.5 L` de aderezo en `Inventario`. | **Pasa** |
| **RF3** | Actualización automática de stock + merma reportada (`0.1 kg`) | `Stock_Actual` pasa de `10.0` a `2.4 kg` y `Merma_Acumulada` a `0.1 kg`. | **Pasa** |
| **RF4** | Registro inválido en `Ventas_Dia` (`Tacos de Pastor`, platillo inexistente) | Anota el detalle en `Bitacora_Errores`, marca la fila `ERROR` y termina el resto del lote. | **Pasa** |
| **RF5** | Insumos por debajo de `Stock_Minimo` (`2.4 <= 3.0` y `0.5 <= 1.5`) | Llena `Lista_Compras`, genera `lista_compras.pdf` y envía alerta por correo. | **Pasa** |
| **RF6** | Consolidación de merma acumulada con costo unitario | Genera `reporte_merma_semanal.pdf` calculando la pérdida económica en MXN. | **Pasa** |
| **RNF1** | Ejecución en GitHub Actions (`workflow_dispatch`) sin PC local activa | El flujo completa los pasos en servidores de GitHub y actualiza Google Sheets. | **Pasa** |
| **RNF2** | Tiempo total de ejecución del workflow en la nube | Completa instalación y procesamiento en menos de 20 segundos (~14 s). | **Pasa** |
| **RNF3** | Revisión del código fuente en el repositorio público | 0 contraseñas o llaves en texto plano; uso exclusivo de `GitHub Secrets`. | **Pasa** |

---

## 3. Revisión Cruzada de Código

| Revisor (Compañero de otro equipo) | Hallazgo detectado | Acción correctiva aplicada | Commit de corrección |
| :--- | :--- | :--- | :---: |
| Andrés Molina Espinosa (`AndMolina25`) | Al ejecutar el flujo dos veces seguidas el mismo día, se volvían a descontar las ventas anteriores. | Se agregó la columna `Estado` (`PENDIENTE` / `PROCESADO` / `ERROR`) en `Ventas_Dia` para garantizar idempotencia. | `f4f644c` |
