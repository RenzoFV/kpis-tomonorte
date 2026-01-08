"""
Aplicación principal de Tomonorte BI Dashboard.
Sistema de Business Intelligence con integración de Google Gemini AI.
"""

import streamlit as st
import pandas as pd
from dotenv import load_dotenv
import os
import plotly.express as px

# Importar módulos personalizados
from services.kpi_service import get_tcis_data, get_tper_data, get_nps_data, get_resumen_kpis
from services.gemini_service import generar_resumen_ejecutivo
from components.charts import crear_grafico, crear_kpi_card, COLORES_ESTADO
from components.ai_chat import mostrar_chat_ia

# Cargar variables de entorno
load_dotenv()

# ============================================
# CONFIGURACIÓN DE LA PÁGINA
# ============================================
st.set_page_config(
    page_title="Tomonorte BI Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# GESTIÓN DE AUTENTICACIÓN
# ============================================
if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False

def login():
    """Pantalla de login centrada y estilizada"""
    st.markdown("""
        <div style="text-align: center; padding: 2rem;">
            <h1 style="color: #2c3e50; font-size: 3rem;">🏥 Tomonorte BI</h1>
            <p style="color: #7f8c8d; font-size: 1.2rem;">Sistema de Business Intelligence | Dashboard Interactivo</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form("login_form"):
            st.markdown("### 🔒 Iniciar Sesión")
            username = st.text_input("Usuario")
            password = st.text_input("Contraseña", type="password")
            submit_button = st.form_submit_button("Entrar", use_container_width=True)
            
            if submit_button:
                if username == "admin" and password == "admin123":
                    st.session_state['authenticated'] = True
                    st.success("Correcto. Cargando dashboard...")
                    st.rerun()
                else:
                    st.error("Credenciales incorrectas")
    
    st.markdown("---")
    st.caption("<center>Credenciales de prueba: admin | admin123</center>", unsafe_allow_html=True)

# Si no está autenticado, mostrar login y detener ejecución
if not st.session_state['authenticated']:
    login()
    st.stop()

# ============================================
# ESTILOS CSS PERSONALIZADOS (Solo si está logueado)
# ============================================
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #7f8c8d;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #3498db;
        margin: 1rem 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding: 0 2rem;
        font-size: 1.1rem;
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# SIDEBAR - NAVEGACIÓN Y FILTROS
# ============================================
with st.sidebar:
    st.title("🧭 Navegación")
    
    # Botón de Logout
    if st.button("🚪 Cerrar Sesión", use_container_width=True):
        st.session_state['authenticated'] = False
        st.rerun()
    
    st.divider()
    
    # Logo
    st.image("https://via.placeholder.com/200x80/2c3e50/ffffff?text=TOMONORTE", width=200)
    
    st.header("🎛️ Filtros Globales")
    
    # Selector de años
    años_disponibles = [2022, 2023, 2024, 2025]
    años_seleccionados = st.multiselect(
        "📅 Seleccionar Año(s):",
        años_disponibles,
        default=[2024, 2025]
    )
    
    if not años_seleccionados:
        años_seleccionados = [2024]
        st.warning("⚠️ Selecciona al menos un año")
    
    # Selector de servicio
    servicios = ["Todos", "Ecografía", "Mamografía", "Rayos X", "Resonancia Magnética", "Tomografía"]
    servicio_seleccionado = st.selectbox(
        "🏥 Seleccionar Servicio:",
        servicios
    )
    
    st.divider()
    
    # Información de filtros aplicados
    st.markdown("**📋 Filtros Activos:**")
    st.info(f"**Años:** {', '.join(map(str, años_seleccionados))}\n\n**Servicio:** {servicio_seleccionado}")

# ============================================
# TÍTULO PRINCIPAL (Cuerpo de la página)
# ============================================
st.markdown('<h1 class="main-header">🏥 Tomonorte - Centro de Imágenes Médicas</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Sistema de Business Intelligence | Dashboard Interactivo con IA</p>', unsafe_allow_html=True)

# Preparar descripción de filtros para la IA
filtros_aplicados = f"Años: {', '.join(map(str, años_seleccionados))}, Servicio: {servicio_seleccionado}"

# Meses disponibles (Constante Global)
meses_disponibles = ["enero", "febrero", "marzo", "abril", "mayo", "junio", 
                    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

# ============================================
# TABS PRINCIPALES
# ============================================
tab1, tab2, tab3, tab4 = st.tabs(["📊 Resumen Ejecutivo", "📈 TCIS - Ingresos", "⏱️ TPER - Tiempo Entrega", "😊 NPS - Satisfacción"])

# ============================================
# TAB 1: RESUMEN EJECUTIVO
# ============================================
with tab1:
    st.header("📊 Resumen Ejecutivo")
    st.caption("Vista general del rendimiento de todos los KPIs")
    
    try:
        # Obtener resumen de KPIs
        resumen = get_resumen_kpis(años_seleccionados, servicio_seleccionado)
        
        # Mostrar métricas en columnas
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "📈 TCIS",
                f"{resumen['TCIS']['valor']}{resumen['TCIS']['unidad']}",
                resumen['TCIS']['estado']
            )
            st.caption("Crecimiento de Ingresos")
            st.markdown(f"**Estado:** {resumen['TCIS']['estado']}")
        
        with col2:
            st.metric(
                "⏱️ TPER",
                f"{resumen['TPER']['valor']} {resumen['TPER']['unidad']}",
                resumen['TPER']['estado']
            )
            st.caption("Tiempo Entrega Reportes")
            st.markdown(f"**Estado:** {resumen['TPER']['estado']}")
        
        with col3:
            st.metric(
                "😊 NPS",
                f"{resumen['NPS']['valor']}{resumen['NPS']['unidad']}",
                resumen['NPS']['estado']
            )
            st.caption("Satisfacción del Paciente")
            st.markdown(f"**Estado:** {resumen['NPS']['estado']}")
        
        st.divider()
        
        # Gráfico comparativo
        st.subheader("📊 Comparativa de KPIs")
        
        # Crear DataFrame para visualización
        df_comparativa = pd.DataFrame({
            'KPI': ['TCIS (%)', 'TPER (hrs)', 'NPS'],
            'Valor': [
                resumen['TCIS']['valor'],
                resumen['TPER']['valor'],
                resumen['NPS']['valor']
            ]
        })
        
        fig_comparativa = crear_grafico(
            df_comparativa, 
            "Barras", 
            'KPI', 
            'Valor', 
            titulo='Comparativa de KPIs'
        )
        st.plotly_chart(fig_comparativa, use_container_width=True)
        
        st.divider()
        st.subheader("📈 Tendencias Destacadas")
        
        # Gráficos de evolución para el resumen
        col_evol1, col_evol2 = st.columns(2)
        
        # 1. Evolución TCIS (Ingresos)
        with col_evol1:
            df_tcis_evol = get_tcis_data(años_seleccionados, "Todos")
            if not df_tcis_evol.empty:
                df_tcis_evol['MontoIngreso'] = pd.to_numeric(df_tcis_evol['MontoIngreso'], errors='coerce')
                # Agrupar por mes para tendencia general
                df_tcis_res = df_tcis_evol.groupby(['Anio', 'Mes']).agg({'MontoIngreso': 'sum'}).reset_index()
                # Ordenar meses
                meses_orden = {m: i for i, m in enumerate(meses_disponibles)}
                df_tcis_res['orden'] = df_tcis_res['Mes'].map(meses_orden)
                df_tcis_res = df_tcis_res.sort_values(['Anio', 'orden'])
                
                fig_tcis_sum = crear_grafico(df_tcis_res, "Líneas", "Mes", "MontoIngreso", color_col="Anio" if len(años_seleccionados) > 1 else None, titulo="Tendencia de Ingresos Total (TCIS)")
                st.plotly_chart(fig_tcis_sum, use_container_width=True)

        # 2. Evolución TPER (Eficiencia)
        with col_evol2:
            df_tper_evol = get_tper_data(años_seleccionados, "Todos")
            if not df_tper_evol.empty:
                df_tper_evol['TotalHoras'] = pd.to_numeric(df_tper_evol['TotalHoras'], errors='coerce')
                df_tper_evol['TotalEstudios'] = pd.to_numeric(df_tper_evol['TotalEstudios'], errors='coerce')
                df_tper_res = df_tper_evol.groupby(['Anio', 'Mes']).agg({'TotalHoras': 'sum', 'TotalEstudios': 'sum'}).reset_index()
                df_tper_res['TPER'] = df_tper_res['TotalHoras'] / df_tper_res['TotalEstudios']
                df_tper_res['orden'] = df_tper_res['Mes'].map(meses_orden)
                df_tper_res = df_tper_res.sort_values(['Anio', 'orden'])
                
                fig_tper_sum = crear_grafico(df_tper_res, "Líneas", "Mes", "TPER", color_col="Anio" if len(años_seleccionados) > 1 else None, titulo="Tendencia Eficiencia (TPER)")
                st.plotly_chart(fig_tper_sum, use_container_width=True)
        
        # 3. Evolución NPS (Satisfacción)
        df_nps_evol = get_nps_data(años_seleccionados, "Todos")
        if not df_nps_evol.empty:
            df_nps_res = df_nps_evol.groupby(['Anio', 'Mes']).agg({'Promotores': 'sum', 'Detractores': 'sum', 'Encuestas': 'sum'}).reset_index()
            df_nps_res['NPS'] = (df_nps_res['Promotores'] - df_nps_res['Detractores']) / df_nps_res['Encuestas'] * 100
            df_nps_res['orden'] = df_nps_res['Mes'].map(meses_orden)
            df_nps_res = df_nps_res.sort_values(['Anio', 'orden'])
            
            fig_nps_sum = crear_grafico(df_nps_res, "Líneas", "Mes", "NPS", color_col="Anio" if len(años_seleccionados) > 1 else None, titulo="Tendencia Satisfacción (NPS)")
            st.plotly_chart(fig_nps_sum, use_container_width=True)
        
        # ============================================
        # NUEVA SECCIÓN: TABLAS RESUMEN DE IMPORTANCIA
        # ============================================
        st.divider()
        st.subheader("📋 Consolidado de Rendimiento por Servicio")
        
        # Obtener dataframes para las tablas resumen
        df_serv_tcis = get_tcis_data(años_seleccionados, "Todos")
        df_serv_tper = get_tper_data(años_seleccionados, "Todos")
        df_serv_nps = get_nps_data(años_seleccionados, "Todos")
        
        col_res1, col_res2 = st.columns(2)
        
        with col_res1:
            st.markdown("##### 💰 Top Crecimiento e Ingresos (TCIS)")
            if not df_serv_tcis.empty:
                # Agrupar por Servicio para ver el consolidado
                resumen_tcis = df_serv_tcis.groupby('Servicio').agg({
                    'MontoIngreso': 'sum',
                    'MontoAnterior': 'sum'
                }).reset_index()
                resumen_tcis['TCIS_Global'] = ((resumen_tcis['MontoIngreso'] - resumen_tcis['MontoAnterior']) / resumen_tcis['MontoAnterior'] * 100).fillna(0)
                resumen_tcis = resumen_tcis.sort_values('MontoIngreso', ascending=False).head(5)
                
                # Formatear para visualización
                view_tcis = resumen_tcis[['Servicio', 'MontoIngreso', 'TCIS_Global']].copy()
                view_tcis.columns = ['Servicio', 'Monto (S/)', 'Crecimiento (%)']
                view_tcis['Monto (S/)'] = view_tcis['Monto (S/)'].apply(lambda x: f"S/ {x:,.0f}")
                view_tcis['Crecimiento (%)'] = view_tcis['Crecimiento (%)'].apply(lambda x: f"{x:.1f}%")
                st.dataframe(view_tcis, hide_index=True, use_container_width=True)
            else:
                st.info("No hay datos de ingresos")

        with col_res2:
            st.markdown("##### ⏱️ Eficiencia de Entrega (TPER)")
            if not df_serv_tper.empty:
                resumen_tper = df_serv_tper.groupby('Servicio').agg({'TPER': 'mean', 'TotalEstudios': 'sum'}).reset_index()
                resumen_tper = resumen_tper.sort_values('TPER', ascending=True).head(5)
                
                view_tper = resumen_tper[['Servicio', 'TPER', 'TotalEstudios']].copy()
                view_tper.columns = ['Servicio', 'Horas Prom.', 'Total Estudios']
                view_tper['Horas Prom.'] = view_tper['Horas Prom.'].apply(lambda x: f"{x:.2f}h")
                view_tper['Total Estudios'] = view_tper['Total Estudios'].apply(lambda x: f"{int(x):,}")
                st.dataframe(view_tper, hide_index=True, use_container_width=True)
            else:
                st.info("No hay datos de entrega")

        st.markdown("##### 😊 Satisfacción del Paciente (NPS)")
        if not df_serv_nps.empty:
            res_nps = df_serv_nps.groupby('Servicio').agg({
                'Promotores': 'sum', 'Detractores': 'sum', 'Encuestas': 'sum'
            }).reset_index()
            res_nps['NPS_Global'] = ((res_nps['Promotores'] - res_nps['Detractores']) / res_nps['Encuestas'] * 100).fillna(0)
            res_nps = res_nps.sort_values('NPS_Global', ascending=False)
            
            view_nps = res_nps[['Servicio', 'NPS_Global', 'Encuestas']].copy()
            view_nps.columns = ['Servicio', 'Score NPS', 'Votos Totales']
            view_nps['Score NPS'] = view_nps['Score NPS'].apply(lambda x: f"{x:.1f}")
            view_nps['Votos Totales'] = view_nps['Votos Totales'].apply(lambda x: f"{int(x):,}")
            st.dataframe(view_nps, hide_index=True, use_container_width=True)
        else:
            st.info("No hay datos de satisfacción")

        # IA INTEGRADA
        # ============================================
        contexto_ejecutivo = f"""
        RESUMEN EJECUTIVO CONSOLIDADO:
        - TCIS Global: {resumen['TCIS']['valor']}% (Estado: {resumen['TCIS']['estado']})
        - TPER Global: {resumen['TPER']['valor']} horas (Estado: {resumen['TPER']['estado']})
        - NPS Global: {resumen['NPS']['valor']} (Estado: {resumen['NPS']['estado']})
        - Mejor Servicio Ingresos: {df_serv_tcis.groupby('Servicio')['MontoIngreso'].sum().idxmax() if not df_serv_tcis.empty else "N/A"}
        - Servicio más eficiente: {df_serv_tper.groupby('Servicio')['TPER'].mean().idxmin() if not df_serv_tper.empty else "N/A"}
        - Servicio mejor valorado (NPS): {df_serv_nps.groupby('Servicio').apply(lambda x: (x['Promotores'].sum()-x['Detractores'].sum())/x['Encuestas'].sum()*100).idxmax() if not df_serv_nps.empty else "N/A"}
        """
        
        mostrar_chat_ia(pd.concat([df_serv_tcis, df_serv_tper, df_serv_nps], axis=1), "Resumen Ejecutivo de Negocio", "ejecutivo", filtros_aplicados, contexto_ejecutivo)
    
    except Exception as e:
        st.error(f"❌ Error al cargar datos: {str(e)}")
        st.info("💡 Verifica la conexión a Databricks y que las tablas existan.")

# ============================================
# TAB 2: TCIS - CRECIMIENTO DE INGRESOS
# ============================================
with tab2:
    st.header("📈 TCIS - Tasa de Crecimiento de Ingresos por Servicios")
    st.caption("Análisis del crecimiento de ingresos comparado con el período anterior")
    
    col_filtro_mes, col_espacio = st.columns([1, 3])
    with col_filtro_mes:
        meses_seleccionados = st.multiselect(
            "📅 Seleccionar Mes(es):",
            meses_disponibles,
            default=[],
            key="meses_tcis",
            help="Deja vacío para ver todos los meses"
        )
    
    try:
        # Obtener datos de TCIS con filtro de meses
        df_tcis = get_tcis_data(años_seleccionados, servicio_seleccionado, meses_seleccionados if meses_seleccionados else None)
        
        if not df_tcis.empty:
            # Asegurar que las columnas numéricas sean float (Databricks devuelve Decimal/Object)
            for col in ['MontoIngreso', 'MontoAnterior', 'TCIS']:
                if col in df_tcis.columns:
                    df_tcis[col] = pd.to_numeric(df_tcis[col], errors='coerce').fillna(0.0)

            # ============================================
            # KPI PRINCIPAL - TCIS TOTAL AGREGADO
            # ============================================
            # Cálculo correcto: (Sum(Ingresos) - Sum(Anterior)) / Sum(Anterior)
            total_ingreso = df_tcis['MontoIngreso'].sum()
            total_anterior = df_tcis['MontoAnterior'].sum()
            
            if total_anterior > 0:
                tcis_promedio = ((total_ingreso - total_anterior) / total_anterior) * 100
            else:
                tcis_promedio = 0.0
            
            # Determinar estado del KPI
            if tcis_promedio > 1.5:
                estado_kpi = "Bueno ✅"
                color_kpi = "#2ecc71"
            elif tcis_promedio >= 0:
                estado_kpi = "Regular ⚠️"
                color_kpi = "#f39c12"
            else:
                estado_kpi = "Malo ❌"
                color_kpi = "#e74c3c"
            
            # Mostrar KPI principal
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, {color_kpi}20 0%, {color_kpi}10 100%);
                border-left: 5px solid {color_kpi};
                padding: 20px;
                border-radius: 10px;
                margin: 20px 0;
            ">
                <h2 style="margin: 0; color: #2c3e50;">KPI TCIS: <span style="color: {color_kpi};">{tcis_promedio:.2f}%</span></h2>
                <p style="margin: 5px 0 0 0; color: #7f8c8d; font-size: 1.1rem;">{estado_kpi}</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.divider()
            
            # ============================================
            # GRÁFICO 1: TCIS POR MES
            # ============================================
            st.subheader("📊 TCIS por Mes")
            
            col_tipo1, col_grafico1 = st.columns([1, 4])
            
            with col_tipo1:
                tipo_grafico_mes = st.selectbox(
                    "Tipo de Gráfico:",
                    ["Líneas", "Barras", "Área", "Barras Horizontales"],
                    key="tipo_tcis_mes"
                )
            
            # Agregar datos por mes
            # Si hay más de un año seleccionado, agrupamos por Mes y Año para ver líneas separadas
            if len(años_seleccionados) > 1:
                df_tcis_mes = df_tcis.groupby(['Mes', 'Anio']).agg({
                    'MontoIngreso': 'sum',
                    'MontoAnterior': 'sum'
                }).reset_index()
                color_var = 'Anio'
            else:
                df_tcis_mes = df_tcis.groupby('Mes').agg({
                    'MontoIngreso': 'sum',
                    'MontoAnterior': 'sum'
                }).reset_index()
                color_var = None
            
            # Recalcular TCIS Agregado para el mes
            df_tcis_mes['TCIS'] = ((df_tcis_mes['MontoIngreso'] - df_tcis_mes['MontoAnterior']) / 
                                  df_tcis_mes['MontoAnterior']) * 100
            
            # Ordenar meses correctamente
            orden_meses = {mes: i for i, mes in enumerate(meses_disponibles)}
            df_tcis_mes['orden'] = df_tcis_mes['Mes'].map(orden_meses)
            df_tcis_mes = df_tcis_mes.sort_values(['orden', 'Anio'] if color_var else 'orden').drop('orden', axis=1)
            
            with col_grafico1:
                fig_mes = crear_grafico(
                    df_tcis_mes,
                    tipo_grafico_mes,
                    'Mes',
                    'TCIS',
                    color_col=color_var,
                    titulo='TCIS (%) por Mes'
                )
                st.plotly_chart(fig_mes, use_container_width=True)
            
            st.divider()
            
            # ============================================
            # GRÁFICO 2: TCIS POR AÑO
            # ============================================
            st.subheader("📊 TCIS por Año")
            
            col_tipo2, col_grafico2 = st.columns([1, 4])
            
            with col_tipo2:
                # Eliminamos Pastel y Dona porque TCIS puede ser negativo y no representa una parte de un todo
                tipo_grafico_anio = st.selectbox(
                    "Tipo de Gráfico:",
                    ["Barras", "Líneas", "Área"],
                    key="tipo_tcis_anio"
                )
            
            # Agregar datos por año
            df_tcis_anio = df_tcis.groupby('Anio').agg({
                'MontoIngreso': 'sum',
                'MontoAnterior': 'sum'
            }).reset_index()
            
            # Recalcular TCIS Agregado para el año
            df_tcis_anio['TCIS'] = ((df_tcis_anio['MontoIngreso'] - df_tcis_anio['MontoAnterior']) / 
                                   df_tcis_anio['MontoAnterior']) * 100
            
            # Recalcular Estado para cada año
            def get_estado(valor):
                if valor > 1.5: return 'Bueno'
                elif valor >= 0: return 'Regular'
                else: return 'Malo'
                
            df_tcis_anio['Estado'] = df_tcis_anio['TCIS'].apply(get_estado)
            
            with col_grafico2:
                fig_anio = crear_grafico(
                    df_tcis_anio,
                    tipo_grafico_anio,
                    'Anio',
                    'TCIS',
                    color_col='Estado',
                    titulo='TCIS (%) por Año'
                )
                st.plotly_chart(fig_anio, use_container_width=True)
            
            st.divider()
            
            # ============================================
            # GRÁFICO 3: TCIS POR SERVICIO
            # ============================================
            st.subheader("📊 TCIS por Servicio")
            
            col_tipo3, col_grafico3 = st.columns([1, 4])
            
            with col_tipo3:
                tipo_grafico_servicio = st.selectbox(
                    "Tipo de Gráfico:",
                    ["Barras Horizontales", "Barras", "Treemap", "Burbujas", "Dona"],
                    key="tipo_tcis_servicio"
                )
            
            # Agregar datos por servicio
            df_tcis_servicio = df_tcis.groupby('Servicio').agg({
                'MontoIngreso': 'sum',
                'MontoAnterior': 'sum'
            }).reset_index()
            
            # Recalcular TCIS Agregado por servicio
            df_tcis_servicio['TCIS'] = ((df_tcis_servicio['MontoIngreso'] - df_tcis_servicio['MontoAnterior']) / 
                                       df_tcis_servicio['MontoAnterior']) * 100
                                       
            df_tcis_servicio['Estado'] = df_tcis_servicio['TCIS'].apply(get_estado)
            
            with col_grafico3:
                # Lógica especial para gráficos que requieren valores positivos (Burbujas, Treemap, Dona)
                if tipo_grafico_servicio in ["Burbujas", "Treemap", "Dona", "Pastel"]:
                    # Usamos MontoIngreso para el tamaño/valor porque siempre es positivo
                    # y usamos TCIS para el color
                    fig_servicio = crear_grafico(
                        df_tcis_servicio,
                        tipo_grafico_servicio,
                        'Servicio',
                        'MontoIngreso', # Tamaño/Valor
                        color_col='TCIS', # Color por desempeño
                        titulo='Tamaño por Ingresos vs Color por TCIS'
                    )
                else:
                    # Para Barras y Líneas seguimos usando TCIS como eje Y
                    fig_servicio = crear_grafico(
                        df_tcis_servicio,
                        tipo_grafico_servicio,
                        'Servicio',
                        'TCIS',
                        color_col='Estado',
                        titulo='TCIS (%) por Servicio'
                    )
                st.plotly_chart(fig_servicio, use_container_width=True)
                
            # Gráficos adicionales si se selecciona un único mes
            if meses_seleccionados and len(meses_seleccionados) == 1:
                st.info(f"💡 Mostrando desglose de montos para el mes seleccionado: **{meses_seleccionados[0]}** (Promedio de años seleccionados)")
                
                # Calcular promedios por servicio para el mes seleccionado
                # Ya que df_tcis ya está filtrado por el mes, solo agrupamos
                df_servicio_detalle = df_tcis.groupby('Servicio').agg({
                    'MontoIngreso': 'mean',
                    'MontoAnterior': 'mean'
                }).reset_index()
                
                col_extra1, col_extra2 = st.columns(2)
                
                with col_extra1:
                    fig_ingreso = crear_grafico(
                        df_servicio_detalle, "Barras", 'Servicio', 'MontoIngreso', 
                        titulo=f"Monto Ingreso Promedio - {meses_seleccionados[0]}"
                    )
                    st.plotly_chart(fig_ingreso, use_container_width=True)
                    
                with col_extra2:
                    fig_anterior = crear_grafico(
                        df_servicio_detalle, "Barras", 'Servicio', 'MontoAnterior', 
                        titulo=f"Monto Anterior Promedio - {meses_seleccionados[0]}"
                    )
                    st.plotly_chart(fig_anterior, use_container_width=True)
            else:
                st.caption("ℹ️ Selecciona un único mes en el filtro para ver los gráficos detallados de montos por servicio.")
            
            st.divider()
            
            # ============================================
            # MÉTRICAS RESUMEN
            # ============================================
            st.subheader("📊 Resumen de Rendimiento General")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("TCIS Promedio", f"{tcis_promedio:.2f}%")
            with col2:
                st.metric("Ingreso Total", f"S/ {df_tcis['MontoIngreso'].sum():,.2f}")
            with col3:
                st.metric("Ingreso Anterior", f"S/ {df_tcis['MontoAnterior'].sum():,.2f}")
            with col4:
                # Servicio con mayor crecimiento (TCIS)
                mejor_servicio_tcis = df_tcis_servicio.loc[df_tcis_servicio['TCIS'].idxmax()]
                st.metric("Mayor Crecimiento", f"{mejor_servicio_tcis['Servicio']} ({mejor_servicio_tcis['TCIS']:.1f}%)")
            
            st.divider()
            
            # Métricas adicionales de Ingresos
            st.subheader("🏆 Logros por Servicio")
            col_a, col_b, col_c = st.columns(3)
            
            # Servicio con Mayor Ingreso Total
            mejor_servicio_ingreso = df_tcis_servicio.loc[df_tcis_servicio['MontoIngreso'].idxmax()]
            
            with col_a:
                st.metric(
                    "💰 Mayor Ingreso Generado", 
                    f"{mejor_servicio_ingreso['Servicio']}",
                    f"S/ {mejor_servicio_ingreso['MontoIngreso']:,.0f}"
                )
                
            # Servicio con Menor Ingreso (Oportunidad)
            peor_servicio_ingreso = df_tcis_servicio.loc[df_tcis_servicio['MontoIngreso'].idxmin()]
            
            with col_b:
                st.metric(
                    "📉 Menor Ingreso Generado", 
                    f"{peor_servicio_ingreso['Servicio']}",
                    f"S/ {peor_servicio_ingreso['MontoIngreso']:,.0f}"
                )
                
            # Promedio de ingreso por servicio
            promedio_ingreso_servicio = df_tcis_servicio['MontoIngreso'].mean()
            with col_c:
                 st.metric(
                    "📊 Ingreso Promedio x Servicio", 
                    f"S/ {promedio_ingreso_servicio:,.0f}"
                )
            
            st.divider()
            
            # ============================================
            # TABLA DETALLADA
            # ============================================
            st.subheader("📋 Tabla Detallada de Ingresos")
            
            # Preparar tabla con columnas ordenadas
            df_tabla = df_tcis[['Servicio', 'Mes', 'Anio', 'MontoIngreso', 'MontoAnterior', 'TCIS', 'Estado']].copy()
            df_tabla = df_tabla.rename(columns={
                'Anio': 'Año',
                'MontoIngreso': 'Ingreso Actual (S/)',
                'MontoAnterior': 'Ingreso Anterior (S/)',
                'TCIS': 'TCIS (%)'
            })
            
            # Formatear números de manera segura
            def format_currency(x):
                if pd.isna(x) or x is None:
                    return "S/ 0.00"
                return f"S/ {x:,.2f}"

            def format_percent(x):
                if pd.isna(x) or x is None:
                    return "0.00%"
                return f"{x:.2f}%"

            df_tabla['Ingreso Actual (S/)'] = df_tabla['Ingreso Actual (S/)'].apply(format_currency)
            df_tabla['Ingreso Anterior (S/)'] = df_tabla['Ingreso Anterior (S/)'].apply(format_currency)
            df_tabla['TCIS (%)'] = df_tabla['TCIS (%)'].apply(format_percent)
            
            st.dataframe(
                df_tabla,
                use_container_width=True,
                hide_index=True
            )
            
            # Opción de descarga
            csv = df_tcis.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Descargar datos como CSV",
                data=csv,
                file_name=f"tcis_data_{'-'.join(map(str, años_seleccionados))}.csv",
                mime="text/csv",
            )
            
            # ============================================
            # IA INTEGRADA
            # ============================================
            filtros_tcis = f"Años: {', '.join(map(str, años_seleccionados))}, Servicio: {servicio_seleccionado}"
            if meses_seleccionados:
                filtros_tcis += f", Meses: {', '.join(meses_seleccionados)}"
            
            # Crear contexto adicional con los KPIs calculados para que la IA los conozca
            contexto_kpis = f"""
            RESUMEN DE MÉTRICAS CALCULADAS (Lo que el usuario ve en pantalla):
            - KPI TCIS Global: {tcis_promedio:.2f}% ({estado_kpi})
            - Ingreso Total: S/ {df_tcis['MontoIngreso'].sum():,.2f}
            - Ingreso Anterior Total: S/ {df_tcis['MontoAnterior'].sum():,.2f}
            - Mejor Servicio (Crecimiento): {mejor_servicio_tcis['Servicio']} ({mejor_servicio_tcis['TCIS']:.1f}%)
            - Mayor Ingreso: {mejor_servicio_ingreso['Servicio']} (S/ {mejor_servicio_ingreso['MontoIngreso']:,.0f})
            - Menor Ingreso: {peor_servicio_ingreso['Servicio']} (S/ {peor_servicio_ingreso['MontoIngreso']:,.0f})
            """
            
            mostrar_chat_ia(df_tcis, "TCIS - Crecimiento de Ingresos", "tcis", filtros_tcis, contexto_kpis)
        
        else:
            st.warning("⚠️ No hay datos disponibles para los filtros seleccionados")
    
    except Exception as e:
        st.error(f"❌ Error al cargar datos: {str(e)}")
        st.info("💡 Verifica la conexión a Databricks.")


# ============================================
# TAB 3: TPER - TIEMPO DE ENTREGA
# ============================================
with tab3:
    st.header("⏱️ TPER - Tiempo Promedio de Entrega de Reportes")
    st.caption("Análisis del tiempo promedio de entrega de reportes médicos")
    
    # Filtro de meses específico para TPER
    col_filtro_tper1, col_filtro_tper2 = st.columns([3, 1])
    with col_filtro_tper1:
        meses_seleccionados_tper = st.multiselect(
            "📅 Seleccionar Mes(es) para TPER:",
            meses_disponibles,
            default=[],
            help="Deja vacío para ver todos los meses"
        )
    
    try:
        # Cargar datos TPER
        df_tper = get_tper_data(años_seleccionados, servicio_seleccionado, meses_seleccionados_tper if meses_seleccionados_tper else None)
        
        if not df_tper.empty:
            # Asegurar tipos de datos numéricos
            for col in ['TotalHoras', 'TotalEstudios', 'TPER']:
                if col in df_tper.columns:
                    df_tper[col] = pd.to_numeric(df_tper[col], errors='coerce').fillna(0.0)

            # ============================================
            # KPI PRINCIPAL AGREGADO
            # ============================================
            total_horas_global = df_tper['TotalHoras'].sum()
            total_estudios_global = df_tper['TotalEstudios'].sum()
            
            # KPI: SUM(Horas) / SUM(Estudios)
            tper_promedio = (total_horas_global / total_estudios_global) if total_estudios_global > 0 else 0
            
            # Determinar estado
            if tper_promedio <= 6:
                estado_kpi = "Bueno ✅"
            elif tper_promedio <= 10:
                estado_kpi = "Regular ⚠️"
            else:
                estado_kpi = "Malo ❌"
            
            st.markdown(crear_kpi_card("TPER Promedio Global", f"{tper_promedio:.2f} Horas", estado_kpi), unsafe_allow_html=True)
            
            # ============================================
            # MÉTRICAS RESUMEN
            # ============================================
            st.subheader("📊 Resumen de Eficiencia (Tiempos)")
            col1, col2, col3, col4 = st.columns(4)
            
            # Agrupar por Servicio para métricas
            df_tper_servicio = df_tper.groupby('Servicio').agg({
                'TotalHoras': 'sum',
                'TotalEstudios': 'sum'
            }).reset_index()
            # Recalcular TPER por servicio
            df_tper_servicio['TPER'] = df_tper_servicio['TotalHoras'] / df_tper_servicio['TotalEstudios']
            
            # KPI Nuevo: Promedio Estudios
            num_meses_data = df_tper['Mes'].nunique()
            prom_estudios = total_estudios_global / num_meses_data if num_meses_data > 0 else 0

            with col1:
                st.metric("TPER Promedio", f"{tper_promedio:.2f} h")
            with col2:
                st.metric("Total Estudios", f"{int(total_estudios_global):,}")
            with col3:
                st.metric("Promedio Estudios/Mes", f"{int(prom_estudios):,}")
            with col4:
                # Mejor servicio = Menor TPER
                mejor_servicio_tper = df_tper_servicio.loc[df_tper_servicio['TPER'].idxmin()]
                st.metric("Más Rápido", f"{mejor_servicio_tper['Servicio']} ({mejor_servicio_tper['TPER']:.2f} h)")

            st.divider()
            
            # ============================================
            # GRÁFICO 1: TPER POR MES
            # ============================================
            st.subheader("📊 TPER por Mes")
            
            col_tipo1, col_grafico1 = st.columns([1, 4])
            with col_tipo1:
                tipo_grafico_mes = st.selectbox("Tipo de Gráfico:", ["Líneas", "Barras", "Área"], key="tipo_tper_mes")
            
            if len(años_seleccionados) > 1:
                df_tper_mes = df_tper.groupby(['Mes', 'Anio']).agg({
                    'TotalHoras': 'sum', 
                    'TotalEstudios': 'sum'
                }).reset_index()
                color_var = 'Anio'
            else:
                df_tper_mes = df_tper.groupby('Mes').agg({
                    'TotalHoras': 'sum', 
                    'TotalEstudios': 'sum'
                }).reset_index()
                color_var = None
            
            df_tper_mes['TPER'] = df_tper_mes['TotalHoras'] / df_tper_mes['TotalEstudios']
            
            orden_meses = {mes: i for i, mes in enumerate(meses_disponibles)}
            df_tper_mes['orden'] = df_tper_mes['Mes'].map(orden_meses)
            df_tper_mes = df_tper_mes.sort_values(['orden', 'Anio'] if color_var else 'orden').drop('orden', axis=1)
            
            with col_grafico1:
                fig_mes = crear_grafico(df_tper_mes, tipo_grafico_mes, 'Mes', 'TPER', color_col=color_var, titulo='TPER (Horas) por Mes')
                st.plotly_chart(fig_mes, use_container_width=True)
            
            st.divider()

            # ============================================
            # GRÁFICO 2: TPER POR AÑO
            # ============================================
            st.subheader("📊 TPER por Año")
            col_tipo2, col_grafico2 = st.columns([1, 4])
            with col_tipo2:
                tipo_grafico_anio = st.selectbox("Tipo de Gráfico:", ["Barras", "Líneas", "Área"], key="tipo_tper_anio")
            
            df_tper_anio = df_tper.groupby('Anio').agg({'TotalHoras': 'sum', 'TotalEstudios': 'sum'}).reset_index()
            df_tper_anio['TPER'] = df_tper_anio['TotalHoras'] / df_tper_anio['TotalEstudios']
            
            def get_estado_tper(valor):
                if valor <= 6: return 'Bueno'
                elif valor <= 10: return 'Regular'
                else: return 'Malo'
            
            df_tper_anio['Estado'] = df_tper_anio['TPER'].apply(get_estado_tper)
            
            with col_grafico2:
                fig_anio = crear_grafico(df_tper_anio, tipo_grafico_anio, 'Anio', 'TPER', color_col='Estado', titulo='TPER Promedio por Año')
                st.plotly_chart(fig_anio, use_container_width=True)

            st.divider()

            # ============================================
            # GRÁFICO 3: TPER POR SERVICIO
            # ============================================
            st.subheader("📊 TPER por Servicio")
            col_tipo3, col_grafico3 = st.columns([1, 4])
            with col_tipo3:
                tipo_grafico_servicio = st.selectbox("Tipo de Gráfico:", ["Barras Horizontales", "Barras", "Treemap", "Burbujas"], key="tipo_tper_servicio")
            
            df_tper_servicio['Estado'] = df_tper_servicio['TPER'].apply(get_estado_tper)
            
            with col_grafico3:
                if tipo_grafico_servicio in ["Burbujas", "Treemap"]:
                    fig_servicio = crear_grafico(
                        df_tper_servicio, tipo_grafico_servicio, 'Servicio', 
                        'TotalEstudios', 
                        color_col='TPER', 
                        titulo='Tamaño por Volumen (Estudios) vs Color por TPER'
                    )
                else:
                    fig_servicio = crear_grafico(df_tper_servicio, tipo_grafico_servicio, 'Servicio', 'TPER', color_col='Estado', titulo='TPER Promedio por Servicio')
                st.plotly_chart(fig_servicio, use_container_width=True)

            # GRÁFICOS DETALLADOS CONDICIONALES
            if meses_seleccionados_tper and len(meses_seleccionados_tper) == 1:
                st.info(f"💡 Mostrando desglose de eficiencia para el mes seleccionado: **{meses_seleccionados_tper[0]}**")
                
                df_servicio_detalle = df_tper.groupby('Servicio').agg({
                    'TotalHoras': 'sum',
                    'TotalEstudios': 'sum'
                }).reset_index()
                df_servicio_detalle['TPER'] = df_servicio_detalle['TotalHoras'] / df_servicio_detalle['TotalEstudios']
                
                col_extra1, col_extra2 = st.columns(2)
                with col_extra1:
                    fig_estudios = crear_grafico(df_servicio_detalle, "Barras", 'Servicio', 'TotalEstudios', titulo=f"Volumen de Estudios - {meses_seleccionados_tper[0]}")
                    st.plotly_chart(fig_estudios, use_container_width=True)
                with col_extra2:
                    fig_tper_det = crear_grafico(df_servicio_detalle, "Barras", 'Servicio', 'TPER', titulo=f"Eficiencia (TPER) - {meses_seleccionados_tper[0]}")
                    st.plotly_chart(fig_tper_det, use_container_width=True)
            
            st.divider()

            # ============================================
            # LOGROS POR SERVICIO
            # ============================================
            st.subheader("🏆 Logros por Servicio (Eficiencia y Volumen)")
            col_La, col_Lb, col_Lc = st.columns(3)
            
            servicio_mas_rapido = df_tper_servicio.loc[df_tper_servicio['TPER'].idxmin()]
            servicio_mas_lento = df_tper_servicio.loc[df_tper_servicio['TPER'].idxmax()]
            servicio_mas_volumen = df_tper_servicio.loc[df_tper_servicio['TotalEstudios'].idxmax()]
            
            with col_La:
                st.metric("🚀 Más Rápido (TPER Bajo)", f"{servicio_mas_rapido['Servicio']}", f"{servicio_mas_rapido['TPER']:.2f} h")
            with col_Lb:
                st.metric("🐢 Más Lento (TPER Alto)", f"{servicio_mas_lento['Servicio']}", f"{servicio_mas_lento['TPER']:.2f} h")
            with col_Lc:
                st.metric("📦 Mayor Volumen Estudios", f"{servicio_mas_volumen['Servicio']}", f"{int(servicio_mas_volumen['TotalEstudios']):,}")

            st.divider()

            # ============================================
            # TABLA DETALLADA
            # ============================================
            st.subheader("📋 Tabla Detallada TPER")
            
            df_tabla_tper = df_tper[['Servicio', 'Mes', 'Anio', 'TotalEstudios', 'TPER', 'Estado']].copy()
            df_tabla_tper = df_tabla_tper.rename(columns={
                'Anio': 'Año',
                'TotalEstudios': 'Cantidad Estudios',
                'TPER': 'TPER (Horas)'
            })
            
            if not df_tabla_tper.empty:
                df_tabla_tper['Cantidad Estudios'] = df_tabla_tper['Cantidad Estudios'].apply(lambda x: f"{int(x):,}")
                df_tabla_tper['TPER (Horas)'] = df_tabla_tper['TPER (Horas)'].apply(lambda x: f"{x:.2f} h")
            
            st.dataframe(df_tabla_tper, use_container_width=True, hide_index=True)
            
            # ============================================
            # IA INTEGRADA
            # ============================================
            filtros_tper = f"Años: {', '.join(map(str, años_seleccionados))}, Servicio: {servicio_seleccionado}"
            if meses_seleccionados_tper:
                filtros_tper += f", Meses: {', '.join(meses_seleccionados_tper)}"
            
            contexto_kpis_tper = f"""
            RESUMEN DE MÉTRICAS CALCULADAS (Lo que el usuario ve en pantalla):
            - KPI TPER Global: {tper_promedio:.2f} Horas ({estado_kpi})
            - Total Estudios Realizados: {int(total_estudios_global):,}
            - Servicio Más Rápido: {servicio_mas_rapido['Servicio']} ({servicio_mas_rapido['TPER']:.2f} h)
            - Servicio Más Lento: {servicio_mas_lento['Servicio']} ({servicio_mas_lento['TPER']:.2f} h)
            - Servicio con Mayor Demanda: {servicio_mas_volumen['Servicio']} ({int(servicio_mas_volumen['TotalEstudios']):,} estudios)
            """
            
            mostrar_chat_ia(df_tper[['Anio', 'Mes', 'Servicio', 'TotalEstudios', 'TPER', 'Estado']], "TPER - Tiempo Promedio Entrega", "tper", filtros_tper, contexto_kpis_tper)
            
        else:
            st.warning("⚠️ No hay datos disponibles para los filtros seleccionados.")

    except Exception as e:
        st.error(f"❌ Error al cargar datos: {str(e)}")
        st.info("💡 Verifica la conexión a Databricks.")

# ============================================
# TAB 4: NPS - SATISFACCIÓN
# ============================================
with tab4:
    st.header("😊 NPS - Net Promoter Score (Satisfacción del Paciente)")
    st.caption("Análisis de satisfacción basado en encuestas a pacientes")
    
    # Filtro de meses para NPS
    col_filtro_nps1, col_filtro_nps2 = st.columns([3, 1])
    with col_filtro_nps1:
        meses_seleccionados_nps = st.multiselect(
            "📅 Seleccionar Mes(es) para NPS:",
            meses_disponibles,
            default=[],
            help="Deja vacío para ver todos los meses"
        )
    
    try:
        # Cargar datos NPS
        df_nps = get_nps_data(años_seleccionados, servicio_seleccionado, meses_seleccionados_nps if meses_seleccionados_nps else None)
        
        if not df_nps.empty:
            # Asegurar numéricos
            for col in ['Promotores', 'Detractores', 'Encuestas', 'NPS']:
                if col in df_nps.columns:
                    df_nps[col] = pd.to_numeric(df_nps[col], errors='coerce').fillna(0.0)

            # ============================================
            # KPI GLOBAL AGREGADO
            # ============================================
            total_promotores = df_nps['Promotores'].sum()
            total_detractores = df_nps['Detractores'].sum()
            total_encuestas = df_nps['Encuestas'].sum()
            
            # Fórmula NPS Global
            nps_global = ((total_promotores - total_detractores) / total_encuestas * 100) if total_encuestas > 0 else 0
            
            # Estado Global
            if nps_global >= 60:
                estado_nps_global = "Bueno ✅"
            elif nps_global >= 30:
                estado_nps_global = "Regular ⚠️"
            else:
                estado_nps_global = "Malo ❌"

            # ============================================
            # SECCIÓN SUPERIOR: GAUGE + METRICAS
            # ============================================
            col_gauge, col_metrics = st.columns([1, 1])
            
            with col_gauge:
                # Usamos un DF dummy de 1 fila para usar la funcion crear_grafico
                df_gauge = pd.DataFrame({'NPS': [nps_global]})
                fig_gauge = crear_grafico(df_gauge, "Gauge", None, 'NPS', None, f"Estado: {estado_nps_global}")
                st.plotly_chart(fig_gauge, use_container_width=True)
                
            with col_metrics:
                st.subheader("Disgregación de Votos")
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.metric("Total Encuestas", f"{int(total_encuestas):,}")
                with c2:
                    st.metric("Promotores (9-10)", f"{int(total_promotores):,}", f"{(total_promotores/total_encuestas*100):.1f}%" if total_encuestas > 0 else None)
                with c3:
                    st.metric("Detractores (0-6)", f"{int(total_detractores):,}", f"{(total_detractores/total_encuestas*100):.1f}%" if total_encuestas > 0 else None, delta_color="inverse")
                
                st.info(f"💡 El NPS se calcula restando el % de Detractores al % de Promotores. Rango: -100 a 100.")

            st.divider()
            
            # ============================================
            # EVOLUCIÓN MENSUAL
            # ============================================
            st.subheader("📈 Evolución del NPS y Participación")
            
            tab_evol_1, tab_evol_2 = st.tabs(["Tendencia NPS", "Participación Mensual"])
            
            # Agrupar por mes y año
            if len(años_seleccionados) > 1:
                df_nps_mes = df_nps.groupby(['Mes', 'Anio']).agg({
                    'Promotores': 'sum', 'Detractores': 'sum', 'Encuestas': 'sum'
                }).reset_index()
                color_var = 'Anio'
            else:
                df_nps_mes = df_nps.groupby('Mes').agg({
                    'Promotores': 'sum', 'Detractores': 'sum', 'Encuestas': 'sum'
                }).reset_index()
                color_var = None
                
            # Recalcular NPS mensual
            df_nps_mes['NPS'] = ((df_nps_mes['Promotores'] - df_nps_mes['Detractores']) / df_nps_mes['Encuestas'] * 100)
            
            # Ordenar meses
            orden_meses = {mes: i for i, mes in enumerate(meses_disponibles)}
            df_nps_mes['orden'] = df_nps_mes['Mes'].map(orden_meses)
            df_nps_mes = df_nps_mes.sort_values(['orden', 'Anio'] if color_var else 'orden').drop('orden', axis=1)

            with tab_evol_1:
                fig_evol_nps = crear_grafico(df_nps_mes, "Líneas", "Mes", "NPS", color_col=color_var, titulo="Evolución del NPS Mensual")
                st.plotly_chart(fig_evol_nps, use_container_width=True)
                
            with tab_evol_2:
                fig_evol_enc = crear_grafico(df_nps_mes, "Barras", "Mes", "Encuestas", color_col=color_var, titulo="Cantidad de Encuestas por Mes")
                st.plotly_chart(fig_evol_enc, use_container_width=True)

            st.divider()

            # ============================================
            # COMPARATIVA POR SERVICIO
            # ============================================
            st.subheader("📊 Comparativa por Servicio")
            
            col_chart_serv1, col_chart_serv2 = st.columns([1, 1])
            
            df_nps_servicio = df_nps.groupby('Servicio').agg({
                'Promotores': 'sum', 'Detractores': 'sum', 'Encuestas': 'sum'
            }).reset_index()
            df_nps_servicio['NPS'] = ((df_nps_servicio['Promotores'] - df_nps_servicio['Detractores']) / df_nps_servicio['Encuestas'] * 100)
            df_nps_servicio = df_nps_servicio.sort_values('NPS', ascending=True)

            with col_chart_serv1:
                fig_serv_nps = crear_grafico(df_nps_servicio, "Barras Horizontales", "Servicio", "NPS", titulo="Ranking NPS por Servicio")
                st.plotly_chart(fig_serv_nps, use_container_width=True)
                
            with col_chart_serv2:
                # Stacked bar para composición
                # Necesitamos melt para plotly express stacked
                df_melted_serv = df_nps_servicio.melt(id_vars=['Servicio'], value_vars=['Promotores', 'Detractores'], var_name='Tipo', value_name='Cantidad')
                fig_comp = px.bar(df_melted_serv, x="Cantidad", y="Servicio", color="Tipo", title="Composición Promotores vs Detractores", orientation='h', barmode='stack', color_discrete_map={'Promotores': COLORES_ESTADO['Bueno'], 'Detractores': COLORES_ESTADO['Malo']})
                fig_comp.update_layout(template="plotly_white")
                st.plotly_chart(fig_comp, use_container_width=True)

            st.divider()

            # ============================================
            # TABLA DETALLADA
            # ============================================
            st.subheader("📋 Tabla Detallada NPS")
            
            df_tabla_nps = df_nps[['Servicio', 'Mes', 'Anio', 'Encuestas', 'Promotores', 'Detractores', 'NPS', 'Estado']].copy()
            df_tabla_nps = df_tabla_nps.rename(columns={'Anio': 'Año', 'Encuestas': 'Total Encuestas'})
            
            # Formatos
            if not df_tabla_nps.empty:
                for c in ['Total Encuestas', 'Promotores', 'Detractores']:
                     df_tabla_nps[c] = df_tabla_nps[c].apply(lambda x: f"{int(x):,}")
                df_tabla_nps['NPS'] = df_tabla_nps['NPS'].apply(lambda x: f"{x:.2f}")
            
            st.dataframe(df_tabla_nps, use_container_width=True, hide_index=True)
            
            # ============================================
            # IA INTEGRADA
            # ============================================
            filtros_nps = f"Años: {', '.join(map(str, años_seleccionados))}, Servicio: {servicio_seleccionado}"
            if meses_seleccionados_nps:
                filtros_nps += f", Meses: {', '.join(meses_seleccionados_nps)}"
            
            contexto_kpis_nps = f"""
            RESUMEN DE MÉTRICAS NPS (Lo que el usuario ve en pantalla):
            - NPS Global: {nps_global:.2f} (Estado: {estado_nps_global})
            - Total Encuestas: {int(total_encuestas):,}
            - Tasa Promotores: {(total_promotores/total_encuestas*100):.1f}%
            - Tasa Detractores: {(total_detractores/total_encuestas*100):.1f}%
            - Servicio Mejor Valorado: {df_nps_servicio.iloc[-1]['Servicio']} (NPS: {df_nps_servicio.iloc[-1]['NPS']:.2f})
            - Servicio Peor Valorado: {df_nps_servicio.iloc[0]['Servicio']} (NPS: {df_nps_servicio.iloc[0]['NPS']:.2f})
            """
            
            # Enriquecer aún más el contexto con la tendencia mensual para que la IA "entienda" mejor la dinámica
            mes_mejor_nps = df_nps_mes.loc[df_nps_mes['NPS'].idxmax()] if not df_nps_mes.empty else None
            mes_peor_nps = df_nps_mes.loc[df_nps_mes['NPS'].idxmin()] if not df_nps_mes.empty else None
            
            contexto_kpis_nps += f"""
            DETALLES DINÁMICOS ADICIONALES:
            - Mes con mejor NPS: {mes_mejor_nps['Mes']} ({mes_mejor_nps['NPS']:.2f}) en {mes_mejor_nps['Anio'] if 'Anio' in mes_mejor_nps else ''}
            - Mes con peor NPS: {mes_peor_nps['Mes']} ({mes_peor_nps['NPS']:.2f}) en {mes_peor_nps['Anio'] if 'Anio' in mes_peor_nps else ''}
            - Total de periodos analizados: {len(df_nps_mes)} meses
            - Participación promedio por mes: {df_nps_mes['Encuestas'].mean():.1f} encuestas
            """
            
            mostrar_chat_ia(df_nps, "NPS - Satisfacción Paciente", "nps", filtros_nps, contexto_kpis_nps)
        
        else:
            st.warning("⚠️ No hay datos disponibles para los filtros seleccionados")
    
    except Exception as e:
        st.error(f"❌ Error al cargar datos: {str(e)}")
        st.info("💡 Verifica la conexión a Databricks.")

# ============================================
# FOOTER
# ============================================
st.divider()
st.caption("🏥 Tomonorte BI Dashboard | Desarrollado con Streamlit + Azure Databricks + Google Gemini 2.5 Flash")
st.caption("📍 Trujillo, La Libertad, Perú | © 2026")
