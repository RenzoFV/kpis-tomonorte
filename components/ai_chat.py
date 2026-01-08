"""
Componente de chat con IA integrado.
Componente reutilizable para mostrar en cada dashboard.
"""

import streamlit as st
from services.gemini_service import analizar_con_ia, responder_pregunta


def mostrar_chat_ia(datos_df, kpi_nombre, key_prefix, filtros_aplicados="", contexto_adicional=""):
    """
    Muestra el componente de chat IA integrado en cada vista.
    
    Args:
        datos_df (pd.DataFrame): DataFrame con los datos actuales
        kpi_nombre (str): Nombre del KPI
        key_prefix (str): Prefijo único para las keys de streamlit
        filtros_aplicados (str): Descripción de los filtros aplicados
        contexto_adicional (str): Información extra pre-calculada
    """
    
    st.divider()
    st.subheader("🤖 Asistente IA - Análisis Inteligente")
    
    # Dos columnas: análisis automático y chat
    col_analisis, col_chat = st.columns([1, 1])
    
    # Columna 1: Análisis automático
    with col_analisis:
        st.markdown("**📊 Análisis Automático**")
        st.caption("Genera un análisis ejecutivo de los datos mostrados")
        
        if st.button(f"🔄 Generar Análisis", key=f"{key_prefix}_analizar", use_container_width=True):
            with st.spinner("Analizando datos con Gemini AI..."):
                try:
                    analisis = analizar_con_ia(datos_df, kpi_nombre, filtros_aplicados, contexto_adicional)
                    st.markdown(analisis)
                except Exception as e:
                    st.error(f"❌ Error al analizar: {str(e)}")
                    st.info("💡 Verifica que la API key de Google Gemini esté configurada correctamente.")
    
    # Columna 2: Chat interactivo
    with col_chat:
        st.markdown("**💬 Pregunta sobre los datos**")
        st.caption("Haz preguntas específicas sobre lo que estás viendo")
        
        pregunta = st.text_input(
            "Escribe tu pregunta:",
            placeholder="Ej: ¿Cuál es el servicio con mejor rendimiento?",
            key=f"{key_prefix}_pregunta"
        )
        
        if st.button("Enviar", key=f"{key_prefix}_enviar", use_container_width=True):
            if pregunta:
                with st.spinner("Procesando pregunta..."):
                    try:
                        respuesta = responder_pregunta(pregunta, datos_df, kpi_nombre, contexto_adicional)
                        st.markdown(f"**Respuesta:**\n\n{respuesta}")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
                        st.info("💡 Verifica que la API key de Google Gemini esté configurada correctamente.")
            else:
                st.warning("⚠️ Por favor escribe una pregunta")


def mostrar_historial_chat(key_prefix):
    """
    Muestra un historial de conversación con la IA (opcional).
    
    Args:
        key_prefix (str): Prefijo único para las keys de streamlit
    """
    
    # Inicializar historial en session_state si no existe
    historial_key = f"{key_prefix}_historial"
    if historial_key not in st.session_state:
        st.session_state[historial_key] = []
    
    # Mostrar historial
    if st.session_state[historial_key]:
        st.markdown("**📝 Historial de conversación**")
        for i, mensaje in enumerate(st.session_state[historial_key]):
            with st.expander(f"Pregunta {i+1}: {mensaje['pregunta'][:50]}..."):
                st.markdown(f"**P:** {mensaje['pregunta']}")
                st.markdown(f"**R:** {mensaje['respuesta']}")
        
        if st.button("🗑️ Limpiar historial", key=f"{key_prefix}_limpiar"):
            st.session_state[historial_key] = []
            st.rerun()
