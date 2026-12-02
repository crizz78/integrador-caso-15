# Misión 6: Flujo Completo y Automatización en la Nube

## 1. Diagrama del Flujo Automatizado

```mermaid
flowchart TD
    Inicio(["🕒 Disparador: Cron diario (23:00 CST) o Manual (workflow_dispatch)"]) --> Env["🔐 Inyectar credenciales desde GitHub Secrets"]
    Env --> Auth["☁️ Autenticar con Google Sheets API y Drive API"]
    Auth --> Leer["📥 Leer pestañas: Inventario, Recetas y Ventas_Dia"]
    Leer --> Loop{"¿Hay filas con Estado != PROCESADO / ERROR?"}
    
    Loop -- No --> Fin(["✅ Fin de ejecución"])
    Loop -- Sí --> Validar{"¿Platillo existe en Recetas y cantidades > 0?"}
    
    Validar -- No --> ErrorLog["⚠️ Registrar falla en Bitacora_Errores y marcar fila ERROR"]
    ErrorLog --> Loop
    
    Validar -- Sí --> Convertir["⚖️ Convertir porciones (g -> kg, ml -> L) y sumar merma"]
    Convertir --> Descontar["📉 Restar consumo en memoria y marcar fila PROCESADO"]
    Descontar --> Loop
    
    Loop -- Lote terminado --> SyncInv["💾 Actualizar Stock_Actual y Merma_Acumulada en Sheets"]
    SyncInv --> CheckMin{"¿Algún insumo tiene Stock_Actual <= Stock_Minimo?"}
    
    CheckMin -- Sí --> GenCompras["🛒 Agregar a Lista_Compras y generar lista_compras.pdf"]
    CheckMin -- No --> CheckMerma{"¿Existe merma acumulada > 0?"}
    GenCompras --> CheckMerma
    
    CheckMerma -- Sí --> GenMerma["📊 Generar reporte_merma_semanal.pdf con costo ($ MXN)"]
    CheckMerma -- No --> CheckMail{"¿Se generó algún PDF?"}
    GenMerma --> CheckMail
    
    CheckMail -- Sí --> EnviarMail["📧 Enviar correo vía Gmail SMTP con PDFs adjuntos"]
    CheckMail -- No --> Fin
    EnviarMail --> Fin
