# Misión 5: Selección de Herramientas y Arquitectura

## 1. Matriz de Decisión (Comparación de Opciones)

Criterios evaluados del 1 al 5 multiplicados por su peso:

| Criterio | Peso | Opción A: Python + GitHub Actions + Google Sheets | Opción B: Google Apps Script + Google Sheets | Opción C: Zapier + Google Sheets |
| :--- | :---: | :---: | :---: | :---: |
| Cumple la restricción del caso (conversión exacta g/ml a kg/L y manejo de errores) | **3** | 5 (15) | 4 (12) | 2 (6) |
| Corre en la nube, sin mi computadora encendida | **3** | 5 (15) | 5 (15) | 5 (15) |
| Tiene el disparador que necesito (horario programado + disparo manual) | **3** | 5 (15) | 5 (15) | 3 (9) |
| La sabemos usar o aprender en el tiempo del proyecto | **2** | 5 (10) | 4 (8) | 3 (6) |
| Es gratis o su versión de prueba alcanza | **1** | 5 (5) | 5 (5) | 1 (1) |
| Se puede exportar y guardar en el repositorio | **1** | 5 (5) | 4 (4) | 1 (1) |
| **Criterio propio:** Facilidad para cálculos matemáticos, pruebas unitarias y generación de PDF | **3** | 5 (15) | 3 (9) | 1 (3) |
| **Total ponderado** | — | **80** | **68** | **41** |

**Herramienta elegida:** **Opción A (Python con GitHub Actions y Google Sheets)**, ya que permite ejecutar cálculos exactos de conversión de unidades en la nube de forma gratuita, versionar todo el código directamente en GitHub sin pasos manuales de exportación y facilitar que el cliente/docente cargue datos de prueba en una hoja de cálculo visual.

---

## 2. Ficha del Stack Tecnológico

| Pieza | Tipo | Versión exacta | Qué hace en mi proyecto | Qué otra opción descarté y por qué |
| :--- | :--- | :--- | :--- | :--- |
| **Python** | Lenguaje de programación | `3.12.4` | Lee ventas, convierte porciones (`g`/`ml`) a (`kg`/`L`), descuenta inventario, detecta stock mínimo y genera reportes. | **Node.js:** Mayor complejidad para manejar hojas de cálculo y generación de PDFs tabulares. |
| **GitHub Actions** | Servicio o API | `v4` (actions/checkout & setup-python v5) | Ejecuta el flujo automáticamente en la nube mediante cron diario/semanal o disparo manual (`workflow_dispatch`). | **n8n Cloud:** La prueba gratuita dura solo 14 días y tiene límite de 1,000 ejecuciones. |
| **Google Sheets API** | Servicio o API | `v4` | Almacena las tablas de `Inventario`, `Recetas`, `Ventas_Dia`, `Lista_Compras` y `Reporte_Merma`. | **CSV/SQLite local:** GitHub Actions borra los archivos locales al terminar cada ejecución; Sheets es persistente y visual. |
| **gspread** | Librería | `6.1.4` | Conecta el script de Python con Google Sheets para leer y actualizar celdas por lotes. | **openpyxl:** Solo trabaja con archivos `.xlsx` locales, no sincroniza en tiempo real en la nube. |
| **google-auth** | Librería | `2.35.0` | Autentica el script en Google Cloud mediante una Cuenta de Servicio usando credenciales en `GitHub Secrets`. | **OAuth interactivo:** Requiere abrir un navegador y dar clic manual, lo cual rompe la automatización. |
| **fpdf2** | Librería | `2.8.1` | Genera el documento PDF de la lista de compras y del reporte semanal de merma. | **ReportLab:** Sintaxis mucho más extensa y compleja para tablas simples. |
| **smtplib (Python stdlib)** | Librería | Integrada en Python `3.12.4` | Envía por correo electrónico (Gmail SMTP) las alertas de compra y el reporte semanal en PDF al encargado. | **SendGrid:** Requiere registro adicional y validación de dominio externo. |

---

## 3. Decisiones de Diseño

| Decisión | Opciones evaluadas | Elegimos | Consecuencia |
| :--- | :--- | :--- | :--- |
| **1. Almacenamiento persistente de inventario y recetas** | Archivo CSV en el repo, Base de datos SQLite, Google Sheets | **Google Sheets** | El encargado y el docente pueden capturar ventas o modificar recetas desde cualquier navegador sin saber programar; depende de tener conexión a internet y cuota de API de Google. |
| **2. Estrategia de conversión de unidades (Restricción)** | Guardar todo en gramos en inventario vs. Convertir dinámicamente en Python (`g -> kg`, `ml -> L`) | **Conversión dinámica en Python** | Respeta la regla del negocio (inventario en `kg`/`L` y recetas en porciones `g`/`ml`) sin alterar cómo trabaja el almacén ni la cocina; requiere validar que las unidades estén bien escritas. |
| **3. Mecanismo de disparo del flujo en la nube** | Solo temporizador `cron` vs. Combinación de `cron` + `workflow_dispatch` | **Combinación `cron` + `workflow_dispatch`** | El flujo corre solo todas las noches automáticamente, pero permite dispararlo al instante con un clic durante las revisiones y la demo en vivo sin esperar a medianoche. |
