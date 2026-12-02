import os
from datetime import datetime
import pandas as pd
from app.ai_engine import analizar_ticket_ia

OUTPUT_DIR = "output_rpa"
REPORT_PATH = os.path.join(OUTPUT_DIR, "reporte_tickets_procesados.xlsx")
ALERTS_LOG_PATH = os.path.join(OUTPUT_DIR, "alertas_criticas_rpa.log")

def ejecutar_bot_rpa(tickets: list[dict], api_key: str | None = None) -> pd.DataFrame:
    """
    Bot RPA que:
    1. Lee una cola de tickets entrantes.
    2. Invoca al motor de IA Generativa para clasificar y redactar respuesta.
    3. Genera/actualiza automáticamente un reporte Excel estructurado.
    4. Dispara alertas inmediatas en log para tickets de urgencia Alta.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    resultados = []
    alertas_generadas = []

    for item in tickets:
        ticket_id = item.get("id", "TCK-000")
        cliente = item.get("cliente", "Cliente Anónimo")
        canal = item.get("canal", "Web")
        mensaje = item.get("mensaje", "")

        analisis = analizar_ticket_ia(mensaje, api_key=api_key)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        fila = {
            "ID_Ticket": ticket_id,
            "Fecha_Proceso": timestamp,
            "Cliente": cliente,
            "Canal": canal,
            "Mensaje_Original": mensaje,
            "Categoria_IA": analisis["categoria"],
            "Urgencia_IA": analisis["urgencia"],
            "Sentimiento": analisis["sentimiento"],
            "Resumen_IA": analisis["resumen"],
            "Respuesta_Generada_IA": analisis["respuesta_sugerida"],
            "Accion_RPA": analisis["accion_rpa"],
            "Motor_Utilizado": analisis["motor"],
            "Estado_RPA": "Procesado Automáticamente"
        }
        resultados.append(fila)

        if analisis["urgencia"] == "Alta":
            alerta = (
                f"[{timestamp}] ALERTA CRÍTICA RPA | {ticket_id} | Cliente: {cliente} | "
                f"Cat: {analisis['categoria']} | Acción: {analisis['accion_rpa']}"
            )
            alertas_generadas.append(alerta)

    df_nuevo = pd.DataFrame(resultados)

    if os.path.exists(REPORT_PATH):
        try:
            df_anterior = pd.read_excel(REPORT_PATH)
            df_total = pd.concat([df_anterior, df_nuevo], ignore_index=True)
        except Exception:
            df_total = df_nuevo
    else:
        df_total = df_nuevo

    df_total.to_excel(REPORT_PATH, index=False)

    if alertas_generadas:
        with open(ALERTS_LOG_PATH, "a", encoding="utf-8") as f:
            for a in alertas_generadas:
                f.write(a + "\n")

    return df_nuevo
