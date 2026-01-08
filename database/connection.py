"""
Módulo de conexión a Azure Databricks.
Gestiona la conexión y ejecución de queries en Databricks.
"""

from databricks import sql
import pandas as pd
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()


class DatabricksConnection:
    """Clase para gestionar la conexión a Azure Databricks."""
    
    def __init__(self):
        """Inicializa los parámetros de conexión desde variables de entorno."""
        self.host = os.getenv("DATABRICKS_HOST")
        self.http_path = os.getenv("DATABRICKS_HTTP_PATH")
        self.token = os.getenv("DATABRICKS_TOKEN")
        self.catalog = "databricks_tomonorte"
        self.schema = "mart"
        
        # Validar que las variables estén configuradas
        if not all([self.host, self.http_path, self.token]):
            raise ValueError(
                "Faltan variables de entorno. Asegúrate de configurar: "
                "DATABRICKS_HOST, DATABRICKS_HTTP_PATH, DATABRICKS_TOKEN"
            )
    
    def get_connection(self):
        """
        Crea y retorna una conexión a Databricks.
        
        Returns:
            Connection: Objeto de conexión a Databricks
        """
        try:
            return sql.connect(
                server_hostname=self.host,
                http_path=self.http_path,
                access_token=self.token
            )
        except Exception as e:
            raise ConnectionError(f"Error al conectar con Databricks: {str(e)}")
    
    def execute_query(self, query):
        """
        Ejecuta una query SQL en Databricks y retorna los resultados como DataFrame.
        
        Args:
            query (str): Query SQL a ejecutar
            
        Returns:
            pd.DataFrame: Resultados de la query
        """
        conn = None
        cursor = None
        
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query)
            
            # Obtener resultados
            result = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            
            # Convertir a DataFrame
            df = pd.DataFrame(result, columns=columns)
            
            return df
            
        except Exception as e:
            raise RuntimeError(f"Error al ejecutar query: {str(e)}")
            
        finally:
            # Cerrar cursor y conexión
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    
    def test_connection(self):
        """
        Prueba la conexión a Databricks.
        
        Returns:
            bool: True si la conexión es exitosa, False en caso contrario
        """
        try:
            query = f"SELECT 1 as test"
            result = self.execute_query(query)
            return len(result) > 0
        except Exception as e:
            print(f"Error en test de conexión: {str(e)}")
            return False


# Instancia global para reutilizar
db_connection = DatabricksConnection()


def get_databricks_connection():
    """
    Retorna la instancia global de conexión a Databricks.
    
    Returns:
        DatabricksConnection: Instancia de conexión
    """
    return db_connection


def execute_query(query):
    """
    Función helper para ejecutar queries directamente.
    
    Args:
        query (str): Query SQL a ejecutar
        
    Returns:
        pd.DataFrame: Resultados de la query
    """
    return db_connection.execute_query(query)
