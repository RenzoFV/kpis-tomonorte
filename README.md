# 🏥 Tomonorte BI Dashboard

Sistema de Business Intelligence para el Centro de Imágenes Médicas Tomonorte, desarrollado con **Streamlit**, **Azure Databricks** y **Google Gemini AI**.

## 📋 Descripción

Aplicación web interactiva que permite visualizar y analizar KPIs clave del negocio:

- **TCIS**: Tasa de Crecimiento de Ingresos por Servicios
- **TPER**: Tiempo Promedio de Entrega de Reportes
- **NPS**: Net Promoter Score (Satisfacción del Paciente)

### ✨ Características Principales

- 📊 **Dashboards Interactivos**: Visualizaciones dinámicas con múltiples tipos de gráficos
- 🤖 **IA Integrada**: Google Gemini AI en cada vista para análisis automático
- 💬 **Chat Inteligente**: Haz preguntas sobre los datos en tiempo real
- 🎯 **Filtros Dinámicos**: Filtra por año y servicio
- 📈 **Gráficos Cambiables**: El usuario puede elegir el tipo de visualización
- 🔄 **Conexión en Tiempo Real**: Datos actualizados desde Azure Databricks

## 🏗️ Arquitectura

```
SQL Server (Local) → Azure Databricks (ETL/PySpark) → Delta Lake → Streamlit App + Gemini AI
```

## 📦 Requisitos

- Python 3.8 o superior
- Cuenta de Azure Databricks
- API Key de Google Gemini
- Acceso a las tablas en `databricks_tomonorte.mart`

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone <tu-repositorio>
cd tomonorte-bi-app
```

### 2. Crear entorno virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Crea un archivo `.env` en la raíz del proyecto (puedes copiar `.env.example`):

```env
# Azure Databricks
DATABRICKS_HOST=adb-7405610017978032.12.azuredatabricks.net
DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/b0655996b281a984
DATABRICKS_TOKEN=tu_token_aqui

# Google Gemini AI
GOOGLE_API_KEY=tu_api_key_aqui

# Configuración
APP_TITLE=Tomonorte BI Dashboard
DEBUG_MODE=False
```

**⚠️ IMPORTANTE**: Nunca subas el archivo `.env` a Git. Ya está incluido en `.gitignore`.

### 5. Ejecutar la aplicación

```bash
streamlit run app.py
```

La aplicación se abrirá en `http://localhost:8501`

## 📁 Estructura del Proyecto

```
tomonorte-bi-app/
│
├── .env                          # Variables de entorno (NO subir a Git)
├── .env.example                  # Ejemplo de variables de entorno
├── .gitignore                    # Archivos a ignorar en Git
├── requirements.txt              # Dependencias de Python
├── README.md                     # Este archivo
│
├── app.py                        # Aplicación principal de Streamlit
│
├── database/
│   ├── __init__.py
│   └── connection.py             # Conexión a Azure Databricks
│
├── services/
│   ├── __init__.py
│   ├── kpi_service.py            # Lógica de negocio y queries de KPIs
│   └── gemini_service.py         # Integración con Google Gemini AI
│
├── components/
│   ├── __init__.py
│   ├── charts.py                 # Componentes de gráficos dinámicos
│   └── ai_chat.py                # Componente de chat con IA
│
└── assets/
    └── logo.png                  # Logo de Tomonorte (opcional)
```

## 🎯 Uso de la Aplicación

### Filtros

En la barra lateral puedes:
- **Seleccionar años**: Filtra los datos por uno o varios años
- **Seleccionar servicio**: Filtra por servicio específico o ver todos

### Dashboards

#### 📊 Resumen Ejecutivo
- Vista general de los 3 KPIs principales
- Métricas comparativas
- Análisis ejecutivo con IA

#### 📈 TCIS - Crecimiento de Ingresos
- Visualización del crecimiento de ingresos
- Comparación con períodos anteriores
- Análisis por servicio
- **Tipos de gráfico**: Barras, Líneas, Área, Pastel, Dona

#### ⏱️ TPER - Tiempo de Entrega
- Análisis del tiempo de entrega de reportes
- Comparación por servicio
- Identificación de cuellos de botella
- **Tipos de gráfico**: Barras, Líneas, Mapa de Calor, Gauge

#### 😊 NPS - Satisfacción
- Net Promoter Score por servicio
- Análisis de promotores y detractores
- Tendencias de satisfacción
- **Tipos de gráfico**: Gauge, Barras, Burbujas, Treemap, Dona

### 🤖 Asistente IA

En cada dashboard encontrarás:

1. **Análisis Automático**: Click en "Generar Análisis" para obtener insights automáticos
2. **Chat Interactivo**: Escribe preguntas sobre los datos que estás viendo

Ejemplos de preguntas:
- "¿Cuál es el servicio con mejor rendimiento?"
- "¿Por qué el TPER está tan alto?"
- "¿Qué recomendaciones tienes para mejorar el NPS?"

## 🔧 Configuración de Databricks

### Obtener el Token de Acceso

1. Ingresa a tu workspace de Azure Databricks
2. Click en tu perfil (esquina superior derecha)
3. Selecciona "User Settings"
4. Ve a "Access Tokens"
5. Click en "Generate New Token"
6. Copia el token y guárdalo en `.env`

### Verificar las Tablas

Las siguientes tablas deben existir en `databricks_tomonorte.mart`:

- `DimTiempo`
- `DimSede`
- `DimServicio`
- `DimPaciente`
- `DimPersonal`
- `DimConvenio`
- `HechoReportes`
- `HechoSatisfaccion`
- `HechoCrecimiento`

## 🔐 Configuración de Google Gemini

1. Ve a [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Crea una API Key
3. Copia la key y guárdala en `.env` como `GOOGLE_API_KEY`

## 🌐 Despliegue en Streamlit Cloud

### 1. Subir a GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <tu-repositorio>
git push -u origin main
```

### 2. Configurar en Streamlit Cloud

1. Ve a [share.streamlit.io](https://share.streamlit.io)
2. Conecta tu repositorio de GitHub
3. Selecciona el archivo `app.py`
4. En "Advanced settings" → "Secrets", agrega:

```toml
DATABRICKS_HOST = "adb-7405610017978032.12.azuredatabricks.net"
DATABRICKS_HTTP_PATH = "/sql/1.0/warehouses/b0655996b281a984"
DATABRICKS_TOKEN = "tu_token_aqui"
GOOGLE_API_KEY = "tu_api_key_aqui"
```

5. Click en "Deploy"

## 📊 KPIs Explicados

### TCIS - Tasa de Crecimiento de Ingresos

**Fórmula**: `((Ingreso_actual - Ingreso_anterior) / Ingreso_anterior) × 100`

**Umbrales**:
- 🟢 Bueno: > 1.5%
- 🟡 Regular: 0% - 1.5%
- 🔴 Malo: < 0%

### TPER - Tiempo Promedio de Entrega de Reportes

**Fórmula**: `Σ(HorasFinEntrega) / Σ(CantidadEstudios)`

**Umbrales**:
- 🟢 Bueno: ≤ 6 horas
- 🟡 Regular: 6 - 10 horas
- 🔴 Malo: > 10 horas

### NPS - Net Promoter Score

**Fórmula**: `(%Promotores) - (%Detractores)`

**Umbrales**:
- 🟢 Bueno: ≥ 60
- 🟡 Regular: 30 - 60
- 🔴 Malo: < 30

## 🐛 Solución de Problemas

### Error de conexión a Databricks

- Verifica que el token sea válido
- Confirma que el `DATABRICKS_HOST` y `DATABRICKS_HTTP_PATH` sean correctos
- Asegúrate de que el warehouse esté activo

### Error con Google Gemini

- Verifica que la API Key sea válida
- Confirma que tengas cuota disponible en Google AI
- Revisa que la key tenga permisos para usar Gemini

### La aplicación no carga datos

- Verifica que las tablas existan en Databricks
- Confirma que los nombres de las tablas sean correctos
- Revisa los logs de Streamlit para más detalles

## 📝 Licencia

Este proyecto es propiedad de Tomonorte - Centro de Imágenes Médicas.

## 👥 Contacto

Para soporte o consultas, contacta al equipo de desarrollo.

---

**Desarrollado con ❤️ para Tomonorte**
