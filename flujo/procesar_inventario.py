import os
import json
import smtplib
from datetime import datetime
from email.message import EmailMessage
import gspread
from google.oauth2.service_account import Credentials
from fpdf import FPDF


def convertir_a_unidad_base(cantidad_porcion, unidad_porcion, unidad_inventario):
    u_rec = str(unidad_porcion).lower().strip()
    u_inv = str(unidad_inventario).lower().strip()

    if u_rec == 'g' and u_inv == 'kg':
        return float(cantidad_porcion) / 1000.0
    elif u_rec == 'ml' and u_inv == 'l':
        return float(cantidad_porcion) / 1000.0
    elif u_rec == u_inv:
        return float(cantidad_porcion)
    else:
        raise ValueError(f"Conversión incompatible: '{u_rec}' a '{u_inv}'")


def generar_pdf_reporte(titulo, subtitulo, encabezados, filas, nombre_archivo):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, titulo, new_x="LMARGIN", new_y="NEXT", align="C")

    pdf.set_font("Helvetica", "I", 10)
    pdf.cell(0, 8, subtitulo, new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(5)

    pdf.set_font("Helvetica", "B", 9)
    ancho_col = 190 / len(encabezados)
    for col in encabezados:
        pdf.cell(ancho_col, 8, str(col), border=1, align="C")
    pdf.ln()

    pdf.set_font("Helvetica", "", 9)
    for fila in filas:
        for dato in fila:
            pdf.cell(ancho_col, 8, str(dato), border=1, align="C")
        pdf.ln()

    pdf.output(nombre_archivo)
    return nombre_archivo


def enviar_correo(destinatario, asunto, cuerpo, adjuntos=None):
    usuario = os.environ.get("GMAIL_USER")
    clave = os.environ.get("GMAIL_APP_PASSWORD")
    if not usuario or not clave or not destinatario:
        print("Aviso: Credenciales de correo no configuradas; omitiendo envío SMTP.")
        return

    msg = EmailMessage()
    msg["Subject"] = asunto
    msg["From"] = usuario
    msg["To"] = destinatario
    msg.set_content(cuerpo)

    for ruta in (adjuntos or []):
        if ruta and os.path.exists(ruta):
            with open(ruta, "rb") as f:
                msg.add_attachment(
                    f.read(),
                    maintype="application",
                    subtype="pdf",
                    filename=os.path.basename(ruta)
                )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(usuario, clave)
        smtp.send_message(msg)
    print(f"Correo enviado exitosamente a {destinatario}.")


def ejecutar_flujo():
    creds_dict = json.loads(os.environ["GOOGLE_CREDENTIALS_JSON"])
    alcances = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = Credentials.from_service_account_info(creds_dict, scopes=alcances)
    cliente = gspread.authorize(creds)

    libro = cliente.open("Base_Datos_Restaurante_Caso15")
    hoja_inv = libro.worksheet("Inventario")
    hoja_rec = libro.worksheet("Recetas")
    hoja_ven = libro.worksheet("Ventas_Dia")
    hoja_com = libro.worksheet("Lista_Compras")
    hoja_err = libro.worksheet("Bitacora_Errores")

    inventario_raw = hoja_inv.get_all_records()
    recetas_raw = hoja_rec.get_all_records()
    ventas_raw = hoja_ven.get_all_records()

    # Mapear inventario por ID_Insumo
    inventario = {}
    for idx, item in enumerate(inventario_raw, start=2):
        inventario[str(item["ID_Insumo"]).strip()] = {
            "fila": idx,
            "data": item
        }

    # Agrupar recetas por Platillo
    recetas_por_platillo = {}
    for r in recetas_raw:
        platillo = str(r["Platillo"]).strip()
        recetas_por_platillo.setdefault(platillo, []).append(r)

    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    hoy = datetime.now().strftime("%Y-%m-%d")
    ventas_procesadas = 0

    # 1. Procesar únicamente ventas pendientes (evita doble descuento)
    for idx_venta, venta in enumerate(ventas_raw, start=2):
        estado = str(venta.get("Estado", "")).strip().upper()
        if estado in ("PROCESADO", "ERROR"):
            continue

        platillo = str(venta.get("Platillo", "")).strip()
        try:
            if not platillo:
                raise ValueError("Fila con nombre de platillo vacío.")

            cant_vendida = float(venta.get("Cantidad_Vendida", 0))
            merma_rep = float(venta.get("Merma_Reportada_Base", 0) or 0)

            if cant_vendida <= 0:
                raise ValueError(f"Cantidad vendida inválida ({cant_vendida}); debe ser mayor a 0.")
            if merma_rep < 0:
                raise ValueError(f"Merma reportada negativa ({merma_rep}).")

            if platillo not in recetas_por_platillo:
                raise KeyError(f"El platillo '{platillo}' no existe en el catálogo de recetas.")

            ingredientes = recetas_por_platillo[platillo]
            num_ing = len(ingredientes)

            for i, ing in enumerate(ingredientes):
                id_ins = str(ing["ID_Insumo"]).strip()
                if id_ins not in inventario:
                    raise KeyError(f"Insumo '{id_ins}' no encontrado en Inventario.")

                ins_info = inventario[id_ins]["data"]
                consumo_unitario = convertir_a_unidad_base(
                    ing["Cantidad_Porcion"],
                    ing["Unidad_Porcion"],
                    ins_info["Unidad_Inventario"]
                )

                # Asignar merma reportada al ingrediente principal (índice 0) para no multiplicarla
                merma_ing = merma_rep if i == 0 else 0.0
                consumo_total = (consumo_unitario * cant_vendida) + merma_ing

                ins_info["Stock_Actual"] = round(float(ins_info["Stock_Actual"]) - consumo_total, 4)
                ins_info["Merma_Acumulada"] = round(float(ins_info["Merma_Acumulada"]) + merma_ing, 4)

            hoja_ven.update_cell(idx_venta, 5, "PROCESADO")
            ventas_procesadas += 1

        except Exception as e:
            hoja_err.append_row([ahora, platillo or "SIN_NOMBRE", str(e)])
            hoja_ven.update_cell(idx_venta, 5, "ERROR")
            print(f"Error registrado en fila {idx_venta}: {e}")

    # 2. Actualizar Inventario en Google Sheets, detectar mínimos y preparar reporte de merma
    lista_compras_pdf = []
    reporte_merma_pdf = []
    costo_total_merma = 0.0

    for id_ins, info in inventario.items():
        fila_num = info["fila"]
        d = info["data"]
        stock_act = float(d["Stock_Actual"])
        stock_min = float(d["Stock_Minimo"])
        merma_acum = float(d["Merma_Acumulada"])
        costo_unit = float(d.get("Costo_Unitario", 0) or 0)

        hoja_inv.update_cell(fila_num, 4, stock_act)
        hoja_inv.update_cell(fila_num, 6, merma_acum)

        # Verificar stock mínimo (RF5)
        if stock_act <= stock_min:
            pedir = round((stock_min * 2) - stock_act, 2)
            hoja_com.append_row([
                hoy, id_ins, d["Nombre"], stock_act, stock_min, pedir, d["Unidad_Inventario"]
            ])
            lista_compras_pdf.append([
                id_ins, d["Nombre"], f"{stock_act} {d['Unidad_Inventario']}", f"{pedir} {d['Unidad_Inventario']}"
            ])

        # Acumular datos para reporte de merma (RF6)
        if merma_acum > 0:
            costo_merma = round(merma_acum * costo_unit, 2)
            costo_total_merma += costo_merma
            reporte_merma_pdf.append([
                id_ins,
                d["Nombre"],
                f"{merma_acum} {d['Unidad_Inventario']}",
                f"${costo_merma:.2f}"
            ])

    # 3. Generar PDFs y enviar notificaciones por correo
    adjuntos = []
    resumen_texto = [
        f"Corte automático ejecutado: {ahora}",
        f"Ventas procesadas en este lote: {ventas_procesadas}",
        ""
    ]

    if lista_compras_pdf:
        ruta_compras = generar_pdf_reporte(
            "Lista de Compras Sugerida (Stock Minimo)",
            f"Restaurante El Sazon del Altiplano - Fecha: {hoy}",
            ["ID", "Insumo", "Stock Actual", "A Pedir"],
            lista_compras_pdf,
            "lista_compras.pdf"
        )
        adjuntos.append(ruta_compras)
        resumen_texto.append(f"- ALERTA: {len(lista_compras_pdf)} insumo(s) alcanzaron el stock mínimo (ver PDF adjunto).")

    if reporte_merma_pdf:
        ruta_merma = generar_pdf_reporte(
            "Reporte Consolidado de Merma",
            f"Restaurante El Sazon del Altiplano - Costo Total Merma: ${costo_total_merma:.2f}",
            ["ID", "Insumo", "Merma Acum.", "Perdida ($ MXN)"],
            reporte_merma_pdf,
            "reporte_merma_semanal.pdf"
        )
        adjuntos.append(ruta_merma)
        resumen_texto.append(f"- MERMA: Perdida acumulada registrada por ${costo_total_merma:.2f} MXN (ver PDF adjunto).")

    if adjuntos:
        enviar_correo(
            os.environ.get("GMAIL_USER"),
            f"Reporte Inventario, Compras y Merma - Restaurante ({hoy})",
            "\n".join(resumen_texto),
            adjuntos
        )

    print(f"Flujo terminado. Ventas procesadas: {ventas_procesadas}.")


if __name__ == "__main__":
    ejecutar_flujo()
