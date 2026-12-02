import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
from app.rpa_bot import ejecutar_bot_rpa, REPORT_PATH, ALERTS_LOG_PATH

st.set_page_config(
    page_title="Grupo 2 - IA + RPA Ticket Automation",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Sistema Automatizado de Gestión de Tickets con IA Generativa y RPA")
st.caption("UTP - Proyecto Final | Grupo 2: César Abel Bustamante Inoach & Moisés Ruiz Oblitas")

with st.sidebar:
    st.header("⚙️ Configuración del Sistema")
    api_key_input = st.text_input(
        "OpenAI API Key",
        value=os.getenv("OPENAI_API_KEY", ""),
        type="password",
        help="Ingresa tu clave sk-proj-... para usar GPT-4o-mini en tiempo real."
    )
    st.info(
        "**Ejes Tecnológicos Integrados:**\n"
        "1. IA Generativa & Prompt Engineering\n"
        "2. Automatización RPA (Bot + Excel + Alertas)\n"
        "3. Contenedores Docker & Pipeline CI/CD"
    )

tab1, tab2, tab3 = st.tabs(["📩 Ingreso Individual", "⚡ Ejecución Masiva RPA (Lote)", "📊 Reportes y Alertas RPA"])

with tab1:
    st.subheader("Procesar Ticket en Tiempo Real")
    col1, col2, col3 = st.columns(3)
    with col1:
        t_id = st.text_input("ID Ticket", value="TCK-101")
    with col2:
        cliente = st.text_input("Nombre del Cliente", value="Carlos Mendoza")
    with col3:
        canal = st.selectbox("Canal de Entrada", ["Correo Electrónico", "WhatsApp", "Portal Web", "App Móvil"])

    mensaje = st.text_area(
        "Mensaje o Reclamo del Cliente",
        value="¡Es urgente! Me hicieron un cobro doble en mi tarjeta por el pedido #4589 y nadie me da solución.",
        height=110
    )

    if st.button("🚀 Ejecutar Flujo IA + Bot RPA", type="primary"):
        with st.spinner("Analizando con Prompt Engineering y ejecutando acciones RPA..."):
            df_res = ejecutar_bot_rpa(
                [{"id": t_id, "cliente": cliente, "canal": canal, "mensaje": mensaje}],
                api_key=api_key_input
            )
            fila = df_res.iloc[0]
            st.success(f"Ticket {t_id} procesado con éxito ({fila['Motor_Utilizado']})")

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Categoría", fila["Categoria_IA"])
            m2.metric("Urgencia", fila["Urgencia_IA"])
            m3.metric("Sentimiento", fila["Sentimiento"])
            m4.metric("Acción RPA", fila["Accion_RPA"])

            st.markdown("**✍️ Respuesta Redactada Automáticamente por IA:**")
            st.info(fila["Respuesta_Generada_IA"])

with tab2:
    st.subheader("Automatización RPA por Lotes (Simulación de Bandeja Entrante)")
    st.write("El bot RPA lee múltiples tickets pendientes, los clasifica vía API de OpenAI, exporta el consolidado Excel y dispara alertas críticas.")

    lote_demo = [
        {"id": "TCK-201", "cliente": "Ana Torres", "canal": "WhatsApp", "mensaje": "Mi pedido llegó incompleto y necesito el producto hoy mismo para un evento, es urgente."},
        {"id": "TCK-202", "cliente": "Luis Paredes", "canal": "Correo", "mensaje": "Hola, quisiera saber cómo descargar mi boleta electrónica de la compra de ayer."},
        {"id": "TCK-203", "cliente": "María Gómez", "canal": "Portal Web", "mensaje": "La aplicación se cierra sola cada vez que intento pagar con Yape o tarjeta."},
        {"id": "TCK-204", "cliente": "Jorge Silva", "canal": "Correo", "mensaje": "Excelente atención en tienda Chiclayo, solo quería felicitar al equipo."}
    ]
    df_preview = pd.DataFrame(lote_demo)
    st.dataframe(df_preview, use_container_width=True)

    if st.button("🤖 Iniciar Bot RPA sobre Lote Completo", type="primary"):
        with st.spinner("Bot RPA procesando cola de tickets..."):
            df_lote = ejecutar_bot_rpa(lote_demo, api_key=api_key_input)
            st.success(f"¡Bot RPA finalizado! Se procesaron {len(df_lote)} tickets y se actualizó el reporte Excel.")
            st.dataframe(df_lote, use_container_width=True)

with tab3:
    st.subheader("Evidencia de Salidas Automatizadas por el Bot RPA")
    if os.path.exists(REPORT_PATH):
        df_rep = pd.read_excel(REPORT_PATH)
        st.dataframe(df_rep, use_container_width=True)
        with open(REPORT_PATH, "rb") as f:
            st.download_button(
                label="📥 Descargar Reporte Excel Generado por RPA (.xlsx)",
                data=f,
                file_name="reporte_tickets_procesados.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    else:
        st.warning("Aún no se han procesado tickets. Ejecuta un ticket o un lote en las pestañas anteriores.")

    st.markdown("### 🚨 Log de Alertas Críticas Escaladas Automáticamente")
    if os.path.exists(ALERTS_LOG_PATH):
        with open(ALERTS_LOG_PATH, "r", encoding="utf-8") as f:
            st.code(f.read(), language="text")
    else:
        st.caption("Sin alertas críticas registradas todavía.")
