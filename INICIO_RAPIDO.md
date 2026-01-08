# 🚀 Guía de Inicio Rápido - Tomonorte BI Dashboard

## ⚡ Instalación Rápida (Windows)

### Opción 1: Usando el script automático

1. **Doble click en** `install.bat`
2. **Edita** `.env` y configura tu `DATABRICKS_TOKEN`
3. **Doble click en** `run.bat`
4. **Abre** tu navegador en `http://localhost:8501`

### Opción 2: Manual

```bash
# 1. Crear entorno virtual
python -m venv venv

# 2. Activar entorno virtual
venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar .env
# Edita el archivo .env y agrega tu DATABRICKS_TOKEN

# 5. Ejecutar aplicación
streamlit run app.py
```

## 🐧 Instalación Rápida (Linux/Mac)

### Opción 1: Usando el script automático

```bash
# 1. Dar permisos de ejecución
chmod +x install.sh run.sh

# 2. Ejecutar instalación
./install.sh

# 3. Editar .env y configurar DATABRICKS_TOKEN
nano .env

# 4. Ejecutar aplicación
./run.sh
```

### Opción 2: Manual

```bash
# 1. Crear entorno virtual
python3 -m venv venv

# 2. Activar entorno virtual
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar .env
nano .env  # o usa tu editor favorito

# 5. Ejecutar aplicación
streamlit run app.py
```

## 🔑 Configuración del Token de Databricks

### Obtener el token:

1. Ve a tu workspace de Azure Databricks
2. Click en tu perfil (esquina superior derecha)
3. Selecciona **"User Settings"**
4. Ve a **"Access Tokens"**
5. Click en **"Generate New Token"**
6. Copia el token generado

### Configurar en .env:

Abre el archivo `.env` y reemplaza:

```env
DATABRICKS_TOKEN=tu_token_de_databricks_aqui
```

Por:

```env
DATABRICKS_TOKEN=dapi1234567890abcdef...  # Tu token real
```

## 📊 Uso de la Aplicación

### Navegación

La aplicación tiene 4 pestañas principales:

1. **📊 Resumen Ejecutivo**: Vista general de todos los KPIs
2. **📈 TCIS**: Crecimiento de Ingresos por Servicios
3. **⏱️ TPER**: Tiempo Promedio de Entrega de Reportes
4. **😊 NPS**: Net Promoter Score (Satisfacción)

### Filtros

En la barra lateral puedes:
- **Seleccionar años**: Filtra por uno o varios años
- **Seleccionar servicio**: Filtra por servicio específico

### Gráficos Dinámicos

En cada dashboard puedes cambiar el tipo de gráfico:
- Barras
- Líneas
- Área
- Pastel
- Dona
- Gauge
- Mapa de Calor
- Treemap
- Burbujas

### 🤖 Asistente IA

En cada dashboard encontrarás dos funciones de IA:

#### 1. Análisis Automático
- Click en **"🔄 Generar Análisis"**
- La IA analizará los datos mostrados
- Recibirás insights ejecutivos automáticos

#### 2. Chat Interactivo
- Escribe tu pregunta en el campo de texto
- Click en **"Enviar"**
- La IA responderá basándose en los datos visibles

**Ejemplos de preguntas:**
- "¿Cuál es el servicio con mejor rendimiento?"
- "¿Por qué el TPER está tan alto?"
- "¿Qué recomendaciones tienes para mejorar el NPS?"
- "¿Cuál es la tendencia de ingresos en 2024?"

## 🔧 Solución de Problemas

### Error: "ModuleNotFoundError"
```bash
# Asegúrate de activar el entorno virtual
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Reinstala las dependencias
pip install -r requirements.txt
```

### Error: "Connection to Databricks failed"
- Verifica que el `DATABRICKS_TOKEN` sea válido
- Confirma que el warehouse esté activo en Databricks
- Revisa que `DATABRICKS_HOST` y `DATABRICKS_HTTP_PATH` sean correctos

### Error: "Google Gemini API error"
- Verifica que `GOOGLE_API_KEY` sea válida
- Confirma que tengas cuota disponible en Google AI
- La API key ya está configurada en el `.env`

### La aplicación no muestra datos
- Verifica la conexión a Databricks
- Confirma que las tablas existan en `databricks_tomonorte.mart`
- Revisa los logs en la terminal para más detalles

## 📁 Estructura de Archivos

```
tomonorte-bi-app/
├── app.py                    # ⭐ Aplicación principal
├── requirements.txt          # Dependencias
├── .env                      # 🔑 Configuración (EDITAR AQUÍ)
├── .env.example             # Ejemplo de configuración
├── README.md                # Documentación completa
├── install.bat              # Script instalación Windows
├── run.bat                  # Script ejecución Windows
├── install.sh               # Script instalación Linux/Mac
├── run.sh                   # Script ejecución Linux/Mac
├── database/
│   └── connection.py        # Conexión a Databricks
├── services/
│   ├── kpi_service.py       # Lógica de KPIs
│   └── gemini_service.py    # Integración IA
└── components/
    ├── charts.py            # Gráficos dinámicos
    └── ai_chat.py           # Chat con IA
```

## 🎯 Checklist de Verificación

Antes de ejecutar, verifica que:

- [ ] Python 3.8+ está instalado
- [ ] Entorno virtual está creado
- [ ] Dependencias están instaladas
- [ ] Archivo `.env` existe
- [ ] `DATABRICKS_TOKEN` está configurado en `.env`
- [ ] `GOOGLE_API_KEY` está configurado (ya incluido)

## 🌐 Despliegue en Producción

Para desplegar en Streamlit Cloud:

1. Sube el proyecto a GitHub
2. Ve a [share.streamlit.io](https://share.streamlit.io)
3. Conecta tu repositorio
4. Configura los secrets (variables de entorno)
5. Deploy

Ver [README.md](README.md) para instrucciones detalladas.

## 📞 Soporte

Si encuentras problemas:
1. Revisa los logs en la terminal
2. Consulta el [README.md](README.md) completo
3. Verifica la configuración en `.env`

---

**¡Listo para usar! 🎉**

Ejecuta `run.bat` (Windows) o `./run.sh` (Linux/Mac) para iniciar la aplicación.
