#!/bin/bash
# Script para ejecutar Tomonorte BI Dashboard
# Linux/Mac Bash Script

echo "========================================"
echo "Tomonorte BI Dashboard"
echo "========================================"
echo ""

# Verificar entorno virtual
if [ ! -d "venv" ]; then
    echo "ERROR: Entorno virtual no encontrado"
    echo "Por favor ejecuta ./install.sh primero"
    exit 1
fi

# Activar entorno virtual
echo "Activando entorno virtual..."
source venv/bin/activate

# Verificar .env
if [ ! -f .env ]; then
    echo "ADVERTENCIA: Archivo .env no encontrado"
    echo "Usando .env.example..."
    cp .env.example .env
fi

# Ejecutar aplicación
echo ""
echo "Iniciando Tomonorte BI Dashboard..."
echo "La aplicación se abrirá en tu navegador en http://localhost:8501"
echo ""
echo "Presiona Ctrl+C para detener la aplicación"
echo ""
streamlit run app.py
