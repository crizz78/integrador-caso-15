import os
import json
import math
import smtplib
from datetime import datetime, timezone, timedelta
from email.message import EmailMessage
import gspread
from google.oauth2.service_account import Credentials
from fpdf import FPDF

# Zona horaria Centro de México (UTC-6)
TZ_MX = timezone(timedelta(hours=-6))


def convertir_a_unidad_base(cantidad, unidad_receta, unidad_inventario):
    u_rec = str(unidad_receta).strip().lower()
    u_inv = str(unidad_inventario).strip().lower()

    if u_rec == u_inv:
        return float(cantidad)
    if u_rec == "g" and u_inv == "kg":
        return float(cantidad) / 1000.0
    if u_rec == "ml" and u_inv == "l":
        return float(cantidad) / 1000.0

    raise ValueError(f"Conversión incompatible: '{unidad_receta}' a '{unidad_inventario}'")


def es_numero_valido(valor):
    try:
        num = float(valor)
        return math.isfinite(num) and num >= 0
    except (ValueError, TypeError):
        return False


def obtener_semana_iso(fecha_dt):
    iso = fecha_dt.isocalendar()
    return f"{iso.year}-W{iso.week:02d}"


def generar_pdf_compras(items_compras, ruta_salida):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Orden de Compra Sugerida - El Sazon del Altiplano", ln=True, align="C")
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, f"Fecha de emision: {datetime.now(TZ_MX).strftime('%Y-%m-%d %H:%M')}", ln=True)
    pdf.ln(4)

    pdf.set_font("Arial", "B", 10)
    pdf.cell(25, 8, "ID", 1)
    pdf.cell(65, 8, "Insumo", 1)
    pdf.cell(35, 8, "Stock Actual", 1)
    pdf.cell(35, 8, "Stock Minimo", 1)
    pdf.cell(30, 8, "A Pedir", 1, ln=True)

    pdf.set_font("Arial", "", 10)
    for item in items_compras:
        pdf.cell(25, 8, str(item["id"]), 1)
        pdf.cell(65, 8, str(item["nombre"]), 1)
        pdf.cell(35, 8, f"{item['actual']:.2f} {item['unidad']}", 1)
        pdf.cell(35, 8, f"{item['minimo']:.2f} {item['unidad']}", 1)
        pdf.cell(30, 8, f"{item['pedir']:.2f} {item['unidad']}", 1, ln=True)

    pdf.output(ruta_salida)


def generar_pdf_merma_semanal(semana_iso, resumen_semanal, ruta_salida):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, f"Reporte Semanal de Merma ({semana_iso})", ln=True, align="C")
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, f"Generado el: {datetime.now(TZ_MX).strftime('%Y-%m-%d %H:%M')} (Corte Dominical)", ln=True)
    pdf.ln(4)

    pdf.set_font("Arial", "B", 9)
    pdf.cell(22, 8, "ID", 1)
    pdf.cell(48, 8, "Insumo", 1)
    pdf.cell(30, 8, "Consumo Sem.", 1)
    pdf.cell(30, 8, "Merma Sem.", 1)
    pdf.cell(28, 8, "% Merma", 1)
    pdf.cell(32, 8, "Perdida ($)", 1, ln=True)

    pdf.set_font("Arial", "", 9)
    costo_total = 0.0
    for ins_id, datos in resumen_semanal.items():
        consumo = datos["consumo"]
        merma = datos["merma"]
        pct = (merma / consumo * 100.0) if consumo > 0 else (100.0 if merma > 0 else 0.0)
        perdida = merma * datos["costo"]
        costo_total += perdida

        pdf.cell(22, 8, str(ins_id), 1)
        pdf.cell(48, 8, str(datos["nombre"]), 1)
        pdf.cell(30, 8, f"{consumo:.2f} {datos['unidad']}", 1)
        pdf.cell(30, 8, f"{merma:.2f} {datos['unidad']}", 1)
        pdf.cell(28, 8, f"{pct:.2f}%", 1)
        pdf.cell(32, 8, f"${perdida:,.2f}", 1, ln=True)

    pdf.ln(4)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 10, f"Perdida Economica Total de la Semana: ${costo_total:,.2f} MXN", ln=True)
    pdf.output(ruta_salida)
    return costo_total


def enviar_correo(destinatario, asunto, cuerpo, adjuntos):
    remitente = os.environ["GMAIL_USER"]
    password = os.environ["GMAIL_APP_PASSWORD"]

    msg = EmailMessage()
    msg["Subject"] = asunto
    msg["From"] = remitente
    msg["To"] = destinatario
    msg.set_content(cuerpo)

    for ruta in adjuntos:
        if os.path.exists(ruta):
            with open(ruta, "rb") as f:
                msg.add_attachment(
                    f.read(),
                    maintype="application",
                    subtype="pdf",
                    filename=os.path.basename(ruta),
                )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(remitente, password)
        smtp.send_message(msg)


def main():
    ahora_mx = datetime.now(TZ_MX)
    fecha_hoy = ahora_mx.strftime("%Y-%m-%d")
    semana_actual = obtener_semana_iso(ahora_mx)
    forzar_semanal = os.environ.get("FORZAR_REPORTE_SEMANAL", "false").lower() == "true"

    creds_dict = json.loads(os.environ["GOOGLE_CREDENTIALS_JSON"])
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
    gc = gspread.authorize(creds)

    sh = gc.open("Base_Datos_Restaurante_Caso15")
    ws_inv = sh.worksheet("Inventario")
    ws_rec = sh.worksheet("Recetas")
    ws_vta = sh.worksheet("Ventas_Dia")
    ws_com = sh.worksheet("Lista_Compras")
    ws_err = sh.worksheet("Bitacora_Errores")
    ws_mov = sh.worksheet("Movimientos_Merma")
    ws_rep = sh.worksheet("Control_Reportes")

    # 1. Cargar Inventario
    inv_rows = ws_inv.get_all_records()
    inventario = {}
    for idx, row in enumerate(inv_rows, start=2):
        inv_id = str(row["ID_Insumo"]).strip()
        inventario[inv_id] = {
            "fila": idx,
            "nombre": str(row["Nombre"]).strip(),
            "unidad": str(row["Unidad_Inventario"]).strip(),
            "stock": float(row["Stock_Actual"]),
            "minimo": float(row["Stock_Minimo"]),
            "merma": float(row["Merma_Acumulada"]),
            "costo": float(row["Costo_Unitario"]),
        }

    # 2. Cargar Recetas
    rec_rows = ws_rec.get_all_records()
    recetas = {}
    for row in rec_rows:
        platillo = str(row["Platillo"]).strip()
        recetas.setdefault(platillo, []).append({
            "id_insumo": str(row["ID_Insumo"]).strip(),
            "cantidad": row["Cantidad_Porcion"],
            "unidad": str(row["Unidad_Porcion"]).strip(),
        })

    # 3. Procesamiento Atómico e Idempotente de Ventas
    vta_rows = ws_vta.get_all_records()
    ids_procesados_historicos = {
        str(r.get("ID_Venta", "")).strip()
        for r in vta_rows
        if str(r.get("Estado", "")).strip().upper() == "PROCESADO"
    }

    ventas_procesadas = 0
    filas_estado_actualizadas = []
    nuevos_movimientos = []

    for idx, row in enumerate(vta_rows, start=2):
        estado = str(row.get("Estado", "")).strip().upper()
        if estado in ("PROCESADO", "ERROR"):
            continue

        id_venta = str(row.get("ID_Venta", f"ROW-{idx}")).strip()
        fecha_vta = str(row.get("Fecha", fecha_hoy)).strip() or fecha_hoy
        platillo = str(row.get("Platillo", "")).strip()
        cant_raw = row.get("Cantidad_Vendida")
        merma_raw = row.get("Merma_Reportada_Base", 0)

        try:
            # Validar duplicado por ID_Venta
            if id_venta in ids_procesados_historicos:
                raise ValueError(f"Venta duplicada detectada: '{id_venta}' ya fue procesada.")

            if platillo not in recetas:
                raise ValueError(f"El platillo '{platillo}' no existe en el catálogo de recetas.")

            if not es_numero_valido(cant_raw) or float(cant_raw) <= 0:
                raise ValueError(f"Cantidad vendida inválida: '{cant_raw}'.")

            if not es_numero_valido(merma_raw):
                raise ValueError(f"Merma reportada inválida: '{merma_raw}'.")

            cant_vendida = float(cant_raw)
            merma_total_vta = float(merma_raw)
            ingredientes = recetas[platillo]

            # FASE DE VALIDACIÓN COMPLETA (Atómica: nada se modifica aún)
            descuentos_planeados = []
            num_ing = len(ingredientes)
            merma_por_ing = merma_total_vta / num_ing if num_ing > 0 else 0.0

            for ing in ingredientes:
                ins_id = ing["id_insumo"]
                if ins_id not in inventario:
                    raise ValueError(f"Insumo '{ins_id}' de la receta no existe en Inventario.")
                if not es_numero_valido(ing["cantidad"]) or float(ing["cantidad"]) <= 0:
                    raise ValueError(f"Porción inválida en receta para '{ins_id}'.")

                consumo_base = convertir_a_unidad_base(
                    float(ing["cantidad"]) * cant_vendida,
                    ing["unidad"],
                    inventario[ins_id]["unidad"],
                )
                requerido_total = consumo_base + merma_por_ing

                if inventario[ins_id]["stock"] < requerido_total:
                    raise ValueError(
                        f"Stock insuficiente de '{inventario[ins_id]['nombre']}': "
                        f"requiere {requerido_total:.2f}, disponible {inventario[ins_id]['stock']:.2f}."
                    )

                descuentos_planeados.append((ins_id, consumo_base, merma_por_ing))

            # FASE DE APLICACIÓN EN MEMORIA (Solo si toda la receta pasó)
            dt_vta = datetime.strptime(fecha_vta[:10], "%Y-%m-%d")
            sem_vta = obtener_semana_iso(dt_vta)

            for ins_id, consumo_base, merma_ing in descuentos_planeados:
                inventario[ins_id]["stock"] = round(inventario[ins_id]["stock"] - (consumo_base + merma_ing), 4)
                inventario[ins_id]["merma"] = round(inventario[ins_id]["merma"] + merma_ing, 4)

                nuevos_movimientos.append([
                    fecha_vta[:10],
                    sem_vta,
                    ins_id,
                    inventario[ins_id]["nombre"],
                    round(consumo_base, 4),
                    round(merma_ing, 4),
                    inventario[ins_id]["costo"],
                ])

            ids_procesados_historicos.add(id_venta)
            filas_estado_actualizadas.append((idx, "PROCESADO"))
            ventas_procesadas += 1

        except Exception as e:
            ws_err.append_row([ahora_mx.strftime("%Y-%m-%d %H:%M"), platillo, str(e)])
            filas_estado_actualizadas.append((idx, "ERROR"))

    # 4. Persistencia Segura: PRIMERO Inventario y Movimientos, LUEGO Estado en Ventas_Dia
    if ventas_procesadas > 0:
        for ins_id, datos in inventario.items():
            ws_inv.update(f"D{datos['fila']}:F{datos['fila']}", [[datos["stock"], datos["minimo"], datos["merma"]]])
        if nuevos_movimientos:
            ws_mov.append_rows(nuevos_movimientos)

    for fila_idx, nuevo_estado in filas_estado_actualizadas:
        ws_vta.update_cell(fila_idx, 6, nuevo_estado)  # Columna F = Estado (con ID_Venta en Col A)

    # 5. Reposición sin Duplicados en Lista_Compras
    compras_rows = ws_com.get_all_records()
    insumos_con_orden_pendiente = {
        str(r.get("ID_Insumo", "")).strip()
        for r in compras_rows
        if str(r.get("Estado", "PENDIENTE")).strip().upper() == "PENDIENTE"
    }

    nuevas_compras_pdf = []
    for ins_id, datos in inventario.items():
        if datos["stock"] <= datos["minimo"] and ins_id not in insumos_con_orden_pendiente:
            sugerido = round((datos["minimo"] * 2) - datos["stock"], 2)
            ws_com.append_row([
                fecha_hoy,
                ins_id,
                datos["nombre"],
                datos["stock"],
                datos["minimo"],
                sugerido,
                datos["unidad"],
                "PENDIENTE",
            ])
            nuevas_compras_pdf.append({
                "id": ins_id,
                "nombre": datos["nombre"],
                "actual": datos["stock"],
                "minimo": datos["minimo"],
                "pedir": sugerido,
                "unidad": datos["unidad"],
            })

    adjuntos = []
    cuerpo_lineas = [
        f"Corte ejecutado: {ahora_mx.strftime('%Y-%m-%d %H:%M:%S')} (Hora Centro MX)",
        f"Ventas procesadas en este lote: {ventas_procesadas}",
    ]

    if nuevas_compras_pdf:
        ruta_compras = "lista_compras.pdf"
        generar_pdf_compras(nuevas_compras_pdf, ruta_compras)
        adjuntos.append(ruta_compras)
        cuerpo_lineas.append(f"- COMPRAS: Se generaron {len(nuevas_compras_pdf)} nuevas ordenes de reposicion (ver PDF).")

    # 6. Corte Semanal Real (Domingo == 6 o ejecución forzada para prueba)
    es_domingo = ahora_mx.weekday() == 6
    reportes_rows = ws_rep.get_all_records()
    semanas_ya_emitidas = {
        str(r.get("Semana_ISO", "")).strip()
        for r in reportes_rows
        if str(r.get("Estado", "")).strip().upper() == "EMITIDO"
    }

    if (es_domingo or forzar_semanal) and semana_actual not in semanas_ya_emitidas:
        mov_rows = ws_mov.get_all_records()
        resumen_sem = {}
        for m in mov_rows:
            if str(m.get("Semana_ISO", "")).strip() == semana_actual:
                i_id = str(m["ID_Insumo"]).strip()
                resumen_sem.setdefault(i_id, {
                    "nombre": m["Nombre"],
                    "unidad": inventario.get(i_id, {}).get("unidad", "u"),
                    "consumo": 0.0,
                    "merma": 0.0,
                    "costo": float(m["Costo_Unitario"]),
                })
                resumen_sem[i_id]["consumo"] += float(m["Consumo_Base"])
                resumen_sem[i_id]["merma"] += float(m["Merma_Base"])

        if resumen_sem:
            ruta_merma = f"reporte_merma_{semana_actual}.pdf"
            perdida_mxn = generar_pdf_merma_semanal(semana_actual, resumen_sem, ruta_merma)
            adjuntos.append(ruta_merma)
            ws_rep.append_row([semana_actual, fecha_hoy, round(perdida_mxn, 2), "EMITIDO"])
            cuerpo_lineas.append(f"- MERMA SEMANAL ({semana_actual}): Perdida total de ${perdida_mxn:,.2f} MXN (ver PDF).")

            # Reinicio controlado de Merma_Acumulada tras el corte semanal
            for ins_id, datos in inventario.items():
                ws_inv.update_cell(datos["fila"], 6, 0.0)

    # 7. Enviar correo SOLO si hay reportes nuevos generados
    if adjuntos:
        enviar_correo(
            os.environ["GMAIL_USER"],
            f"Reporte Inventario y Compras ({fecha_hoy})",
            "\n".join(cuerpo_lineas),
            adjuntos,
        )


if __name__ == "__main__":
    main()
