# Misión 3: Especificación de Requisitos

## Requisitos Funcionales

| ID | Requisito | Se cumple si… | Prioridad |
| :--- | :--- | :--- | :--- |
| **RF1** | **Lectura de ventas diarias:** El sistema lee automáticamente los registros de ventas del día desde la hoja de cálculo de entrada. | Al cargar un lote de 10 ventas de prueba (incluyendo distintos platillos y cantidades), el sistema lee y procesa los 10 registros sin omitir ninguno. | Debe |
| **RF2** | **Conversión de unidades (Restricción del caso):** El sistema convierte las cantidades de cada ingrediente definidas en las recetas (porciones en gramos `g`, mililitros `ml` o piezas `pza`) a las unidades base del inventario (`kg`, `L` o `pza`) antes de realizar el descuento. | Al registrar la venta de 4 hamburguesas cuya receta exige 250 g de carne molida y 150 ml de aderezo cada una, el sistema descuenta exactamente `1.0 kg` de carne y `0.6 L` de aderezo en el inventario. | Debe |
| **RF3** | **Descuento automático de inventario:** El sistema actualiza el stock disponible de cada insumo restando el consumo calculado de las ventas del día. | El `stock_actual` de cada insumo involucrado coincide exactamente con `stock_inicial - consumo_convertido` tras finalizar la ejecución. | Debe |
| **RF4** | **Manejo de datos erróneos o incompletos:** El sistema valida que los platillos vendidos existan en el catálogo de recetas y que los datos numéricos sean válidos, registrando cualquier anomalía sin detener la ejecución. | Si los datos de prueba incluyen un platillo inexistente en el recetario o una cantidad negativa/vacía, el flujo registra el error en la pestaña `Bitacora_Errores` y continúa procesando el resto de las ventas válidas. | Debe |
| **RF5** | **Generación y envío de lista de compras:** Cuando el `stock_actual` de un insumo queda igual o por debajo de su `stock_minimo`, el sistema lo agrega a la lista de compras y envía una alerta al encargado. | Al bajar el stock de tomate de su mínimo configurado (`5.0 kg`), el sistema genera el registro en `Lista_Compras` (con la cantidad sugerida a pedir) y envía el aviso por correo electrónico al responsable. | Debe |
| **RF6** | **Registro y reporte semanal de merma:** El sistema acumula las mermas registradas durante la semana y genera un reporte consolidado cada domingo con el total perdido por insumo. | Al ejecutarse el corte semanal con 7 días de movimientos y mermas capturadas, genera la hoja/PDF `Reporte_Merma_Semanal` con el total en `kg`/`L` y el porcentaje de merma respecto al consumo. | Debe |

---

## Requisitos No Funcionales

| ID | Requisito | Se cumple si… | Prioridad |
| :--- | :--- | :--- | :--- |
| **RNF1** | **Ejecución autónoma en la nube:** El flujo completo se ejecuta en servidores en la nube sin requerir que la computadora del desarrollador o del cliente esté encendida. | Al disparar el flujo de trabajo desde la nube con la computadora local apagada o desconectada, el proceso completa todos los pasos y actualiza los resultados. | Debe |
| **RNF2** | **Rendimiento de procesamiento:** El flujo procesa el lote diario de ventas y actualiza inventario y alertas en tiempo óptimo. | Un lote de prueba de 50 ventas diarias se procesa de principio a fin en menos de 20 segundos. | Debería |
| **RNF3** | **Seguridad de credenciales:** Ninguna contraseña, token o llave de servicio se almacena en texto plano dentro del código fuente del repositorio. | El 100% de las credenciales (JSON de cuenta de servicio de Google y contraseña de aplicación de correo) se inyectan mediante `GitHub Secrets` en tiempo de ejecución. | Debe |
