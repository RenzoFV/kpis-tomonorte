"""
Servicio para cálculo de KPIs.
Contiene las queries y lógica de negocio para cada KPI.
"""

from database.connection import execute_query
import pandas as pd


def get_tcis_data(años, servicio="Todos", meses=None):
    """
    Obtiene datos del KPI TCIS (Tasa de Crecimiento de Ingresos por Servicios).
    
    Args:
        años (list): Lista de años a consultar
        servicio (str): Nombre del servicio o "Todos"
        meses (list, optional): Lista de meses a filtrar
        
    Returns:
        pd.DataFrame: DataFrame con los datos del TCIS
    """
    
    años_str = ','.join(map(str, años))
    
    query = f"""
    SELECT 
        t.anual AS Anio,
        t.mes AS Mes,
        s.NombreServicio AS Servicio,
        ROUND(SUM(h.MontoIngreso), 2) AS MontoIngreso,
        ROUND(SUM(h.MontoIngresoMesAnterior), 2) AS MontoAnterior,
        ROUND((SUM(h.MontoIngreso) - SUM(h.MontoIngresoMesAnterior)) / 
              NULLIF(SUM(h.MontoIngresoMesAnterior), 0) * 100, 2) AS TCIS,
        CASE 
            WHEN (SUM(h.MontoIngreso) - SUM(h.MontoIngresoMesAnterior)) / 
                 NULLIF(SUM(h.MontoIngresoMesAnterior), 0) * 100 > 1.5 THEN 'Bueno'
            WHEN (SUM(h.MontoIngreso) - SUM(h.MontoIngresoMesAnterior)) / 
                 NULLIF(SUM(h.MontoIngresoMesAnterior), 0) * 100 >= 0 THEN 'Regular'
            ELSE 'Malo'
        END AS Estado
    FROM databricks_tomonorte.mart.HechoCrecimiento h
    JOIN databricks_tomonorte.mart.DimTiempo t ON h.keyTiempo = t.keyTiempo
    JOIN databricks_tomonorte.mart.DimServicio s ON h.keyServicio = s.keyServicio
    WHERE t.anual IN ({años_str}) AND t.anual != 1900
    """
    
    # Filtro de meses si se proporciona
    if meses and len(meses) > 0:
        meses_str = "','".join(meses)
        query += f" AND t.mes IN ('{meses_str}')"
    
    if servicio != "Todos":
        query += f" AND s.NombreServicio = '{servicio}'"
    
    query += " GROUP BY t.anual, t.mes, s.NombreServicio ORDER BY t.anual, t.mes"
    
    return execute_query(query)


def get_tper_data(años, servicio="Todos", meses=None):
    """
    Obtiene datos del KPI TPER (Tiempo Promedio de Entrega de Reportes).
    
    Args:
        años (list): Lista de años a consultar
        servicio (str): Nombre del servicio o "Todos"
        meses (list, optional): Lista de meses a filtrar
        
    Returns:
        pd.DataFrame: DataFrame con los datos del TPER
    """
    
    años_str = ','.join(map(str, años))
    
    query = f"""
    SELECT 
        t.anual AS Anio,
        t.mes AS Mes,
        s.NombreServicio AS Servicio,
        ROUND(SUM(h.HorasFinEntrega), 2) AS TotalHoras,
        SUM(h.CantidadEstudios) AS TotalEstudios,
        ROUND(SUM(h.HorasFinEntrega) / NULLIF(SUM(h.CantidadEstudios), 0), 2) AS TPER,
        CASE 
            WHEN SUM(h.HorasFinEntrega) / NULLIF(SUM(h.CantidadEstudios), 0) <= 6 THEN 'Bueno'
            WHEN SUM(h.HorasFinEntrega) / NULLIF(SUM(h.CantidadEstudios), 0) <= 10 THEN 'Regular'
            ELSE 'Malo'
        END AS Estado
    FROM databricks_tomonorte.mart.HechoReportes h
    JOIN databricks_tomonorte.mart.DimTiempo t ON h.keyTiempo = t.keyTiempo
    JOIN databricks_tomonorte.mart.DimServicio s ON h.keyServicio = s.keyServicio
    WHERE t.anual IN ({años_str}) AND t.anual != 1900
    """
    
    if servicio != "Todos":
        query += f" AND s.NombreServicio = '{servicio}'"
        
    if meses:
        meses_str = "'" + "','".join(meses) + "'"
        query += f" AND t.mes IN ({meses_str})"
    
    query += " GROUP BY t.anual, t.mes, s.NombreServicio ORDER BY t.anual"
    
    return execute_query(query)


def get_nps_data(años, servicio="Todos", meses=None):
    """
    Obtiene datos del KPI NPS (Net Promoter Score - Satisfacción).
    
    Args:
        años (list): Lista de años a consultar
        servicio (str): Nombre del servicio o "Todos"
        meses (list, optional): Lista de meses a filtrar
        
    Returns:
        pd.DataFrame: DataFrame con los datos del NPS
    """
    
    años_str = ','.join(map(str, años))
    
    query = f"""
    SELECT 
        t.anual AS Anio,
        t.mes AS Mes,
        s.NombreServicio AS Servicio,
        SUM(h.NumPromotores) AS Promotores,
        SUM(h.NumDetractores) AS Detractores,
        SUM(h.NumEncuestas) AS Encuestas,
        ROUND((SUM(h.NumPromotores) * 100.0 / NULLIF(SUM(h.NumEncuestas), 0)) - 
              (SUM(h.NumDetractores) * 100.0 / NULLIF(SUM(h.NumEncuestas), 0)), 2) AS NPS,
        CASE 
            WHEN (SUM(h.NumPromotores) * 100.0 / NULLIF(SUM(h.NumEncuestas), 0)) - 
                 (SUM(h.NumDetractores) * 100.0 / NULLIF(SUM(h.NumEncuestas), 0)) >= 60 THEN 'Bueno'
            WHEN (SUM(h.NumPromotores) * 100.0 / NULLIF(SUM(h.NumEncuestas), 0)) - 
                 (SUM(h.NumDetractores) * 100.0 / NULLIF(SUM(h.NumEncuestas), 0)) >= 30 THEN 'Regular'
            ELSE 'Malo'
        END AS Estado
    FROM databricks_tomonorte.mart.HechoSatisfaccion h
    JOIN databricks_tomonorte.mart.DimTiempo t ON h.keyTiempo = t.keyTiempo
    JOIN databricks_tomonorte.mart.DimServicio s ON h.keyServicio = s.keyServicio
    WHERE t.anual IN ({años_str}) AND t.anual != 1900
    """
    
    if servicio != "Todos":
        query += f" AND s.NombreServicio = '{servicio}'"

    if meses:
        meses_str = "'" + "','".join(meses) + "'"
        query += f" AND t.mes IN ({meses_str})"
    
    query += " GROUP BY t.anual, t.mes, s.NombreServicio ORDER BY t.anual"
    
    return execute_query(query)


def get_resumen_kpis(años, servicio="Todos"):
    """
    Obtiene un resumen de todos los KPIs para la vista ejecutiva.
    
    Args:
        años (list): Lista de años a consultar
        servicio (str): Nombre del servicio o "Todos"
        
    Returns:
        dict: Diccionario con valores promedio de cada KPI
    """
    
    try:
        # Obtener datos de cada KPI
        df_tcis = get_tcis_data(años, servicio)
        df_tper = get_tper_data(años, servicio)
        df_nps = get_nps_data(años, servicio)
        
        # Calcular KPIs agregados (Weighted Averages)
        
        # TCIS = (Total Ingreso - Total Anterior) / Total Anterior
        if not df_tcis.empty:
            total_ingreso = df_tcis['MontoIngreso'].sum()
            total_anterior = df_tcis['MontoAnterior'].sum()
            tcis_promedio = ((total_ingreso - total_anterior) / total_anterior * 100) if total_anterior != 0 else 0
        else:
            tcis_promedio = 0
            
        # TPER = Total Horas / Total Estudios
        if not df_tper.empty:
            total_horas = df_tper['TotalHoras'].sum()
            total_estudios = df_tper['TotalEstudios'].sum()
            tper_promedio = (total_horas / total_estudios) if total_estudios != 0 else 0
        else:
            tper_promedio = 0
            
        # NPS = (Total Promotores - Total Detractores) / Total Encuestas * 100
        # O también: %Promotores_Global - %Detractores_Global
        if not df_nps.empty:
            total_encuestas = df_nps['Encuestas'].sum()
            total_promotores = df_nps['Promotores'].sum()
            total_detractores = df_nps['Detractores'].sum()
            
            if total_encuestas != 0:
                pct_promotores = (total_promotores / total_encuestas) * 100
                pct_detractores = (total_detractores / total_encuestas) * 100
                nps_promedio = pct_promotores - pct_detractores
            else:
                nps_promedio = 0
        else:
            nps_promedio = 0
        
        # Determinar estados
        def get_estado_tcis(valor):
            if valor > 1.5:
                return "Bueno ✅"
            elif valor >= 0:
                return "Regular ⚠️"
            else:
                return "Malo ❌"
        
        def get_estado_tper(valor):
            if valor <= 6:
                return "Bueno ✅"
            elif valor <= 10:
                return "Regular ⚠️"
            else:
                return "Malo ❌"
        
        def get_estado_nps(valor):
            if valor >= 60:
                return "Bueno ✅"
            elif valor >= 30:
                return "Regular ⚠️"
            else:
                return "Malo ❌"
        
        return {
            "TCIS": {
                "valor": round(tcis_promedio, 2),
                "estado": get_estado_tcis(tcis_promedio),
                "unidad": "%"
            },
            "TPER": {
                "valor": round(tper_promedio, 2),
                "estado": get_estado_tper(tper_promedio),
                "unidad": "hrs"
            },
            "NPS": {
                "valor": round(nps_promedio, 2),
                "estado": get_estado_nps(nps_promedio),
                "unidad": ""
            }
        }
    
    except Exception as e:
        print(f"Error al obtener resumen de KPIs: {str(e)}")
        return {
            "TCIS": {"valor": 0, "estado": "Error ❌", "unidad": "%"},
            "TPER": {"valor": 0, "estado": "Error ❌", "unidad": "hrs"},
            "NPS": {"valor": 0, "estado": "Error ❌", "unidad": ""}
        }
