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
        raise ValueError(f"Conversión incompatible: {u_rec} a {u_inv}")


def generar_pdf_reporte(titulo, encabezados, filas, nombre_archivo):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, titulo, new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(5)

    pdf.set_font("Helvetica", "B", 10)
    ancho_col = 190 / len(encabezados)
    for col in encabezados:
        pdf.cell(ancho_col, 8, str(col), border=1, align="C")
    pdf.ln()

    pdf.set_font("Helvetica", "", 10)
    for fila in filas:
        for dato in fila:
            pdf.cell(ancho_col, 8, str(dato), border=1, align="C")
        pdf.ln()

    pdf.output(nombre_archivo)
    return nombre_archivo


def enviar_correo(destinatario, asunto, cuerpo, adjunto=None):
    usuario = os.environ.get("GMAIL_USER")
    clave = os.environ.get("GMAIL_APP_PASSWORD")
    if not usuario or not clave:
        print("Aviso: Credenciales de correo no configuradas; omitiendo envío SMTP.")
        return

    msg = EmailMessage()
    msg["Subject"] = asunto
    msg["From"] = usuario
    msg["To"] = destinatario
    msg.set_content(cuerpo)

    if adjunto and os.path.exists(adjunto):
        with open(adjunto, "rb") as f:
            msg.add_attachment(
                f.read(),
                maintype="application",
                subtype="pdf",
                filename=os.path.basename(adjunto)
            )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(usuario, clave)
        smtp.send_message(msg)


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
        inventario[item["ID_Insumo"]] = {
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

    # Procesar ventas del día
    for venta in ventas_raw:
        platillo = str(venta.get("Platillo", "")).strip()
        try:
            cant_vendida = float(venta.get("Cantidad_Vendida", 0))
            merma_rep = float(venta.get("Merma_Reportada_Base", 0) or 0)

            if cant_vendida < 0 or merma_rep < 0:
                raise ValueError("Cantidad vendida o merma negativa.")

            if platillo not in recetas_por_platillo:
                raise KeyError(f"El platillo '{platillo}' no existe en el catálogo de recetas.")

            ingredientes = recetas_por_platillo[platillo]
            for ing in ingredientes:
                id_ins = ing["ID_Insumo"]
                if id_ins not in inventario:
                    raise KeyError(f"Insumo '{id_ins}' no encontrado en Inventario.")

                ins_info = inventario[id_ins]["data"]
                consumo_unitario = convertir_a_unidad_base(
                    ing["Cantidad_Porcion"],
                    ing["Unidad_Porcion"],
                    ins_info["Unidad_Inventario"]
                )
                consumo_total = (consumo_unitario * cant_vendida) + merma_rep

                ins_info["Stock_Actual"] = round(float(ins_info["Stock_Actual"]) - consumo_total, 4)
                ins_info["Merma_Acumulada"] = round(float(ins_info["Merma_Acumulada"]) + merma_rep, 4)

        except Exception as e:
            hoja_err.append_row([ahora, platillo, str(e)])

    # Actualizar Inventario en Google Sheets y detectar bajos de stock
    lista_compras_pdf = []
    for id_ins, info in inventario.items():
        fila_num = info["fila"]
        d = info["data"]
        stock_act = float(d["Stock_Actual"])
        stock_min = float(d["Stock_Minimo"])
        merma_acum = float(d["Merma_Acumulada"])

        hoja_inv.update_cell(fila_num, 4, stock_act)
        hoja_inv.update_cell(fila_num, 6, merma_acum)

        if stock_act <= stock_min:
            pedir = round((stock_min * 2) - stock_act, 2)
            hoja_com.append_row([
                hoy, id_ins, d["Nombre"], stock_act, stock_min, pedir, d["Unidad_Inventario"]
            ])
            lista_compras_pdf.append([
                id_ins, d["Nombre"], f"{stock_act} {d['Unidad_Inventario']}", f"{pedir} {d['Unidad_Inventario']}"
            ])

    # Generar PDF y notificar si hay insumos bajo mínimo
    if lista_compras_pdf:
        ruta_pdf = generar_pdf_reporte(
            f"Lista de Compras Sugerida - {hoy}",
            ["ID", "Insumo", "Stock Actual", "Cantidad a Pedir"],
            lista_compras_pdf,
            "lista_compras.pdf"
        )
        enviar_correo(
            os.environ.get("GMAIL_USER"),
            f"Alerta de Inventario Bajo - Restaurante ({hoy})",
            "Se adjunta la lista de compras generada automáticamente tras el corte diario.",
            ruta_pdf
        )

    print("Ejecución finalizada correctamente.")


if __name__ == "__main__":
    ejecutar_flujo()
