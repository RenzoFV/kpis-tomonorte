"""
Componente de gráficos dinámicos.
Crea diferentes tipos de visualizaciones usando Plotly.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


# Colores corporativos según estado
COLORES_ESTADO = {
    "Bueno": "#2ecc71",    # Verde
    "Regular": "#f39c12",  # Amarillo/Naranja
    "Malo": "#e74c3c"      # Rojo
}


def crear_grafico(df, tipo, x_col, y_col, color_col=None, titulo=""):
    """
    Crea un gráfico dinámico según el tipo seleccionado.
    
    Args:
        df (pd.DataFrame): DataFrame con los datos
        tipo (str): Tipo de gráfico (Barras, Líneas, Pastel, etc.)
        x_col (str): Nombre de la columna para el eje X
        y_col (str): Nombre de la columna para el eje Y
        color_col (str, optional): Nombre de la columna para colorear
        titulo (str): Título del gráfico
        
    Returns:
        plotly.graph_objects.Figure: Figura de Plotly
    """
    
    if df.empty:
        # Retornar gráfico vacío si no hay datos
        fig = go.Figure()
        fig.add_annotation(
            text="No hay datos disponibles",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=20, color="gray")
        )
        return fig
    
    # Crear gráfico según el tipo
    if tipo == "Barras":
        fig = px.bar(
            df, x=x_col, y=y_col, color=color_col, 
            title=titulo,
            color_discrete_map=COLORES_ESTADO if color_col else None
        )
    
    elif tipo == "Barras Horizontales":
        fig = px.bar(
            df, x=y_col, y=x_col, color=color_col, 
            title=titulo, orientation='h',
            color_discrete_map=COLORES_ESTADO if color_col else None
        )
    
    elif tipo == "Líneas":
        fig = px.line(
            df, x=x_col, y=y_col, color=color_col, 
            title=titulo, markers=True
        )
    
    elif tipo == "Área":
        fig = px.area(
            df, x=x_col, y=y_col, color=color_col, 
            title=titulo
        )
    
    elif tipo == "Pastel":
        fig = px.pie(
            df, names=x_col, values=y_col, 
            title=titulo,
            color=color_col, 
            color_discrete_map=COLORES_ESTADO if color_col else None
        )
    
    elif tipo == "Dona":
        fig = px.pie(
            df, names=x_col, values=y_col, 
            title=titulo, hole=0.4,
            color=color_col, 
            color_discrete_map=COLORES_ESTADO if color_col else None
        )
    
    elif tipo == "Gauge":
        # Para gauge, usar el promedio del valor Y
        valor = df[y_col].mean() if isinstance(df[y_col].iloc[0], (int, float)) else 0
        
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=valor,
            title={'text': f"<b>{titulo}</b>" if titulo else "NPS Global", 'font': {'size': 20}, 'align': 'center'},
            gauge={
                'axis': {'range': [-100, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [-100, 0], 'color': COLORES_ESTADO["Malo"]},   # Zona Negativa
                    {'range': [0, 50], 'color': COLORES_ESTADO["Regular"]},  # Zona Neutral
                    {'range': [50, 100], 'color': COLORES_ESTADO["Bueno"]}   # Zona Positiva
                ],
                'threshold': {
                    'line': {'color': "black", 'width': 4},
                    'thickness': 0.75,
                    'value': valor
                }
            },
            number={'font': {'size': 40}, 'suffix': " NPS"}
        ))
    
    elif tipo == "Mapa de Calor":
        if color_col and color_col in df.columns:
            # Crear pivot table para el mapa de calor
            pivot = df.pivot_table(
                index=x_col, 
                columns=color_col, 
                values=y_col, 
                aggfunc='mean'
            )
            fig = px.imshow(
                pivot, 
                title=titulo, 
                color_continuous_scale="RdYlGn"
            )
        else:
            # Si no hay columna de color, crear gráfico de barras
            fig = px.bar(df, x=x_col, y=y_col, title=titulo)
    
    elif tipo == "Treemap":
        fig = px.treemap(
            df, path=[x_col], values=y_col, 
            title=titulo,
            color=y_col, 
            color_continuous_scale="RdYlGn"
        )
    
    elif tipo == "Burbujas":
        fig = px.scatter(
            df, x=x_col, y=y_col, size=y_col, color=color_col,
            title=titulo, 
            color_discrete_map=COLORES_ESTADO if color_col else None
        )
    
    else:
        # Por defecto, gráfico de barras
        fig = px.bar(df, x=x_col, y=y_col, title=titulo)
    
    # Aplicar tema
    fig.update_layout(
        template="plotly_white",
        font=dict(family="Arial, sans-serif", size=12),
        title_font_size=16,
        hovermode='x unified'
    )
    
    return fig


def crear_kpi_card(titulo, valor, estado, delta=None):
    """
    Crea una tarjeta visual para mostrar un KPI.
    
    Args:
        titulo (str): Título del KPI
        valor (float): Valor del KPI
        estado (str): Estado (Bueno, Regular, Malo)
        delta (float, optional): Cambio respecto al período anterior
        
    Returns:
        str: HTML de la tarjeta
    """
    
    # Determinar color según estado
    if "Bueno" in estado or "✅" in estado:
        color = COLORES_ESTADO["Bueno"]
    elif "Regular" in estado or "⚠️" in estado:
        color = COLORES_ESTADO["Regular"]
    else:
        color = COLORES_ESTADO["Malo"]
    
    delta_html = ""
    if delta is not None:
        delta_color = "green" if delta > 0 else "red"
        delta_icon = "▲" if delta > 0 else "▼"
        delta_html = f'<p style="color: {delta_color}; margin: 0;">{delta_icon} {abs(delta):.2f}%</p>'
    
    html = f"""
    <div style="
        background-color: {color}20;
        border-left: 5px solid {color};
        padding: 20px;
        border-radius: 8px;
        margin: 10px 0;
    ">
        <h3 style="margin: 0; color: #333;">{titulo}</h3>
        <h1 style="margin: 10px 0; color: {color};">{valor}</h1>
        <p style="margin: 0; color: #666;">{estado}</p>
        {delta_html}
    </div>
    """
    
    return html
