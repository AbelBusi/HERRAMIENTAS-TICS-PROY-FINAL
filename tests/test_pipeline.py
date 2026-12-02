import os
from app.ai_engine import analizar_ticket_ia
from app.rpa_bot import ejecutar_bot_rpa, REPORT_PATH

def test_clasificacion_urgencia_alta():
    res = analizar_ticket_ia("Urgente: me hicieron un cobro doble en mi tarjeta", api_key="")
    assert res["urgencia"] == "Alta"
    assert res["categoria"] == "Facturación"
    assert "Escalar" in res["accion_rpa"]

def test_clasificacion_consulta_baja():
    res = analizar_ticket_ia("Hola, muchas gracias por la buena atención recibida", api_key="")
    assert res["urgencia"] == "Baja"
    assert res["sentimiento"] == "Positivo"

def test_flujo_completo_rpa():
    tickets = [
        {"id": "TEST-01", "cliente": "Prueba UTP", "canal": "Web", "mensaje": "Error crítico en el sistema, está caído"}
    ]
    df = ejecutar_bot_rpa(tickets, api_key="")
    assert len(df) == 1
    assert os.path.exists(REPORT_PATH)
