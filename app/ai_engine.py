import os
import json
from openai import OpenAI

SYSTEM_PROMPT = """Eres un analista senior de soporte y atención al cliente.
Analiza el ticket o reclamo recibido y responde ÚNICAMENTE con un objeto JSON válido con las siguientes claves exactas:
- "categoria": string ("Facturación", "Soporte Técnico", "Logística y Entregas", "Reclamo Comercial" o "Consulta General")
- "urgencia": string ("Alta", "Media" o "Baja")
- "sentimiento": string ("Negativo", "Neutral" o "Positivo")
- "resumen": string (máximo 15 palabras resumiendo el problema)
- "respuesta_sugerida": string (respuesta cordial, empática y profesional lista para enviar al cliente)
- "accion_rpa": string (acción automática recomendada: "Escalar a Supervisor + Alerta Inmediata", "Crear Orden de Revisión" o "Auto-responder y Cerrar")
"""

def analizar_ticket_ia(texto_ticket: str, api_key: str | None = None) -> dict:
    key = api_key or os.getenv("OPENAI_API_KEY", "").strip()
    if not key or key.startswith("coloca_aqui"):
        return _analisis_fallback(texto_ticket)

    try:
        client = OpenAI(api_key=key)
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        response = client.chat.completions.create(
            model=model,
            temperature=0.2,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Ticket del cliente:\n{texto_ticket}"}
            ],
            timeout=20
        )
        contenido = response.choices[0].message.content
        resultado = json.loads(contenido)
        return {
            "categoria": resultado.get("categoria", "Consulta General"),
            "urgencia": resultado.get("urgencia", "Media"),
            "sentimiento": resultado.get("sentimiento", "Neutral"),
            "resumen": resultado.get("resumen", texto_ticket[:60]),
            "respuesta_sugerida": resultado.get("respuesta_sugerida", "Gracias por contactarnos. Estamos revisando su caso."),
            "accion_rpa": resultado.get("accion_rpa", "Crear Orden de Revisión"),
            "motor": f"OpenAI ({model})"
        }
    except Exception as e:
        fallback = _analisis_fallback(texto_ticket)
        fallback["motor"] = f"Fallback Local (Error API: {str(e)[:45]})"
        return fallback

def _analisis_fallback(texto: str) -> dict:
    t = texto.lower()
    if any(w in t for w in ["urgente", "cobro doble", "estafa", "caído", "no funciona", "reclamo", "demora"]):
        urgencia = "Alta"
        sentimiento = "Negativo"
        accion = "Escalar a Supervisor + Alerta Inmediata"
    elif any(w in t for w in ["error", "factura", "cambio", "devolución", "garantía"]):
        urgencia = "Media"
        sentimiento = "Neutral"
        accion = "Crear Orden de Revisión"
    else:
        urgencia = "Baja"
        sentimiento = "Positivo"
        accion = "Auto-responder y Cerrar"

    if any(w in t for w in ["cobro", "factura", "pago", "reembolso"]):
        cat = "Facturación"
    elif any(w in t for w in ["envío", "entrega", "pedido", "paquete", "almacén"]):
        cat = "Logística y Entregas"
    elif any(w in t for w in ["sistema", "error", "app", "caído", "acceso"]):
        cat = "Soporte Técnico"
    else:
        cat = "Consulta General"

    return {
        "categoria": cat,
        "urgencia": urgencia,
        "sentimiento": sentimiento,
        "resumen": texto[:65] + ("..." if len(texto) > 65 else ""),
        "respuesta_sugerida": (
            f"Estimado(a) cliente, lamentamos los inconvenientes respecto a su solicitud de {cat.lower()}. "
            "Hemos registrado su caso con prioridad y nuestro equipo le brindará solución a la brevedad."
        ),
        "accion_rpa": accion,
        "motor": "Motor Reglas/Fallback"
    }
