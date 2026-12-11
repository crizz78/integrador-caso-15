# Misión 1: Visión del Proyecto y Definición del Problema

## 1. Contexto del Negocio
**Restaurante El Sazón del Altiplano** opera un control diario de insumos perecederos y no perecederos basado en hojas de cálculo manuales. Al cierre de cada jornada, el encargado de cocina y almacén debe convertir manualmente las porciones vendidas (`g` y `ml`) a unidades de inventario (`kg` y `L`), descontar existencias, calcular mermas acumuladas y redactar órdenes de compra cuando un insumo cae por debajo de su mínimo.

---

## 2. Planteamiento del Problema
El proceso manual actual genera cuatro cuellos de botella críticos que afectan directamente la rentabilidad y continuidad operativa del restaurante:

1. **Tiempo operativo excesivo:** El cierre diario y cálculo de reposición consume **44.8 minutos** por jornada en cálculos repetitivos y revisión de recetas.
2. **Errores de conversión e inconsistencia de stock:** Al convertir porciones (`250 g`, `150 ml`) a unidades base (`kg`, `L`) de forma manual, ocurren desfases entre el inventario físico y el registrado, además de descuentos parciales cuando una receta falla a mitad de lectura.
3. **Compras duplicadas o tardías:** Sin control automatizado de pedidos pendientes, se emiten órdenes de reposición repetidas o se detecta el desabasto cuando el insumo ya se agotó.
4. **Falta de trazabilidad financiera en mermas:** No existe un corte semanal consolidado por semana ISO que relacione la merma con el consumo real (`% Merma`) y su impacto económico en pesos mexicanos (`MXN`).

---

## 3. Objetivo General y Alcance
Desarrollar e implementar un flujo automatizado desatendido (**Caso 15**) que conecte la base operativa en **Google Sheets** (`Base_Datos_Restaurante_Caso15`) con un motor de procesamiento en **Python 3.12.4** orquestado en **GitHub Actions** (`ubuntu-24.04`) y notificaciones vía **Gmail SMTP**.

### Dentro del alcance
* Lectura y validación atómica de ventas diarias (`Ventas_Dia`) con control de idempotencia mediante `ID_Venta` y `Estado`.
* Conversión exacta de unidades (`g -> kg`, `ml -> L`) y aislamiento de errores (ventas duplicadas, platillos inexistentes o unidades incompatibles) en `Bitacora_Errores` sin alterar el inventario.
* Generación automática de órdenes de compra en `Lista_Compras` con reporte PDF (`lista_compras.pdf`) sin duplicar solicitudes en estado `PENDIENTE`.
* Consolidación semanal por semana ISO (`Movimientos_Merma` y `Control_Reportes`) con reporte PDF (`reporte_merma_<Semana_ISO>.pdf`), cálculo de `% Merma` respecto al consumo y reinicio automático de `Merma_Acumulada`.

### Fuera del alcance
* Facturación electrónica (CFDI) o integración con terminales punto de venta (POS) bancarias.
* Gestión de nómina, turnos de personal o reservaciones de mesas.

---

## 4. Indicadores de Éxito (KPIs)

| Indicador | Línea Base (Manual) | Meta del Sistema Automatizado | Resultado Verificado |
| :--- | :---: | :---: | :---: |
| **Tiempo de ejecución del corte** | `44.8 minutos` | `< 30 segundos` | `~15–31 segundos` en GitHub Actions |
| **Errores de conversión de unidades** | Frecuentes (manual) | `0%` (conversión exacta y atómica) | `0%` (`g->kg`, `ml->L` validados) |
| **Duplicidad en órdenes de compra** | Sin control | `0` órdenes duplicadas | `0` duplicados (idempotencia `PENDIENTE`) |
| **Trazabilidad semanal de merma** | Inexistente | Reporte PDF automático por semana ISO | `100%` auditado (`% Merma` y total MXN) |

---

## 5. Actores e Interesados (Stakeholders)
* **Encargado de Cocina / Almacén:** Registra las ventas del día y la merma base en Google Sheets; recibe en su correo las órdenes de compra sugeridas y el reporte semanal de pérdidas.
* **Gerencia / Administración:** Audita el porcentaje semanal de merma y autoriza las compras sugeridas.
* **Sistema Automatizado (GitHub Actions + Python):** Ejecuta el corte diario programado (`cron`) o bajo demanda (`workflow_dispatch`) sin intervención humana.
