"""
Servicio de integración con Google Gemini AI.
Proporciona funciones para análisis automático y respuesta a preguntas.
"""

import google.generativeai as genai
import os
from dotenv import load_dotenv
import pandas as pd

# Cargar variables de entorno (con override para detectar cambios en .env inmediatamente)
load_dotenv(override=True)

# Configurar Gemini
api_key = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=api_key)

# Log de seguridad (solo primeros caracteres)
if api_key:
    print(f"✅ Gemini API Key cargada (termina en ...{api_key[-4:]})")

# Modelo a usar
# Modelo a usar
# Usamos el modelo exacto solicitado por el usuario: Gemini 2.5 Flash
modelo_nombre = "gemini-2.5-flash" 
print(f"🔥 INICIANDO GEMINI SERVICE CON MODELO: {modelo_nombre}")

try:
    model = genai.GenerativeModel(modelo_nombre)
except Exception as e:
    print(f"Error al inicializar modelo {modelo_nombre}: {e}")
    model = genai.GenerativeModel("gemini-pro")


def analizar_con_ia(datos_df, kpi_nombre, filtros_aplicados="", contexto_adicional=""):
    """
    Genera análisis automático de los datos mostrados usando Google Gemini.
    
    Args:
        datos_df (pd.DataFrame): DataFrame con los datos a analizar
        kpi_nombre (str): Nombre del KPI (TCIS, TPER, NPS)
        filtros_aplicados (str): Descripción de los filtros aplicados
        contexto_adicional (str): Información extra pre-calculada (KPIs generales, etc.)
        
    Returns:
        str: Análisis generado por la IA
    """
    
    # Convertir DataFrame a string legible
    if isinstance(datos_df, pd.DataFrame):
        # Aumentamos el límite a 500 registros ya que Gemini tiene gran ventana de contexto
        if len(datos_df) > 500:
            datos_str = f"Resumen de {len(datos_df)} registros (mostrando primeros 500):\n"
            datos_str += f"Estadísticas:\n{datos_df.describe().to_string()}\n\n"
            datos_str += f"Datos:\n{datos_df.head(500).to_string()}"
        else:
            datos_str = datos_df.to_string()
    else:
        datos_str = str(datos_df)
    
    prompt = f"""
    Eres un analista experto en Business Intelligence del sector salud usando el modelo Gemini 2.5 Flash.
    
    **Empresa**: Tomonorte - Centro de Imágenes Médicas (Trujillo, Perú)
    **Servicios**: Ecografía, Mamografía, Rayos X, Resonancia Magnética, Tomografía
    **KPI**: {kpi_nombre}
    **Filtros activos**: {filtros_aplicados if filtros_aplicados else "Ninguno"}
    
    **RESUMEN DE MÉTRICAS CLAVE (Calculadas previamente)**:
    {contexto_adicional}
    
    **DATOS DETALLADOS (Contexto completo)**:
    {datos_str}
    
    Proporciona un análisis ejecutivo breve y estructurado:
    
    📊 **Estado actual**: (1-2 oraciones sobre el rendimiento actual en este contexto filtrado)
    
    📈 **Tendencia**: (¿Está mejorando o empeorando? Menciona números específicos)
    
    ⚠️ **Alertas**: (Problemas críticos que requieren atención inmediata)
    
    💡 **Recomendación**: (Una acción concreta y específica a tomar)
    
    Responde en español, sé directo y específico con los números. Usa formato markdown.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"❌ Error al generar análisis: {str(e)}"


def responder_pregunta(pregunta, datos_df, kpi_nombre, contexto_adicional=""):
    """
    Responde preguntas del usuario sobre los datos usando Google Gemini.
    
    Args:
        pregunta (str): Pregunta del usuario
        datos_df (pd.DataFrame): DataFrame con los datos actuales
        kpi_nombre (str): Nombre del KPI
        contexto_adicional (str): Información extra pre-calculada
        
    Returns:
        str: Respuesta generada por la IA
    """
    
    # Convertir DataFrame a string
    if isinstance(datos_df, pd.DataFrame):
        if len(datos_df) > 500:
            datos_str = f"Resumen de {len(datos_df)} registros (mostrando primeros 500):\n"
            datos_str += f"Estadísticas:\n{datos_df.describe().to_string()}\n\n"
            datos_str += f"Datos:\n{datos_df.head(500).to_string()}"
        else:
            datos_str = datos_df.to_string()
    else:
        datos_str = str(datos_df)
    
    prompt = f"""
    Eres un asistente de BI experto en análisis de datos de salud usando el modelo Gemini 2.5 Flash.
    
    **Contexto**: Centro de Imágenes Médicas Tomonorte (Trujillo, Perú)
    **Servicios**: Ecografía, Mamografía, Rayos X, Resonancia Magnética, Tomografía
    **KPI actual**: {kpi_nombre}
    
    **MÉTRICAS RESUMEN (Contexto Importante)**:
    {contexto_adicional}
    
    **DATOS DETALLADOS (Filas de la tabla)**:
    {datos_str}
    
    **Pregunta del usuario**: {pregunta}
    
    Instrucciones:
    - Responde de forma clara, concisa y en español
    - Basa tu respuesta en los datos proporcionados (Resumen y Detalle)
    - Si la pregunta es sobre "totales" o "promedios", prioriza las MÉTRICAS RESUMEN
    - Si te preguntan por un año específico (ej. 2022) y lo ves en la columna 'Anio', responde con esos datos
    - Usa números específicos
    - Usa formato markdown
    
    Respuesta:
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"❌ Error al procesar pregunta: {str(e)}"


def generar_resumen_ejecutivo(kpis_data):
    """
    Genera un resumen ejecutivo general basado en múltiples KPIs.
    
    Args:
        kpis_data (dict): Diccionario con datos de los KPIs
                         Ejemplo: {"TCIS": 2.66, "TPER": 71.5, "NPS": 45.2}
        
    Returns:
        str: Resumen ejecutivo generado
    """
    
    datos_str = "\n".join([f"- {kpi}: {valor}" for kpi, valor in kpis_data.items()])
    
    prompt = f"""
    Eres un analista ejecutivo de Business Intelligence en el sector salud usando el modelo Gemini 2.5 Flash.
    
    **Empresa**: Tomonorte - Centro de Imágenes Médicas (Trujillo, Perú)
    
    **KPIs actuales**:
    {datos_str}
    
    **Contexto de umbrales**:
    - TCIS (Crecimiento Ingresos): >1.5% Bueno, 0-1.5% Regular, <0% Malo
    - TPER (Tiempo Entrega): ≤6h Bueno, 6-10h Regular, >10h Malo
    - NPS (Satisfacción): ≥60 Bueno, 30-60 Regular, <30 Malo
    
    Genera un resumen ejecutivo de máximo 5 líneas que incluya:
    1. Estado general de la organización
    2. Principal fortaleza
    3. Principal área de mejora
    4. Recomendación prioritaria
    
    Responde en español, de forma directa y ejecutiva. Usa formato markdown.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"❌ Error al generar resumen: {str(e)}"
