#!/bin/bash
# Script de instalación para Tomonorte BI Dashboard
# Linux/Mac Bash Script

echo "========================================"
echo "Tomonorte BI Dashboard - Instalación"
echo "========================================"
echo ""

# Verificar Python
echo "[1/4] Verificando Python..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 no está instalado"
    echo "Por favor instala Python 3.8 o superior"
    exit 1
fi
python3 --version
echo ""

# Crear entorno virtual
echo "[2/4] Creando entorno virtual..."
if [ -d "venv" ]; then
    echo "Entorno virtual ya existe, saltando..."
else
    python3 -m venv venv
    echo "Entorno virtual creado exitosamente"
fi
echo ""

# Activar entorno virtual e instalar dependencias
echo "[3/4] Instalando dependencias..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo ""

# Verificar archivo .env
echo "[4/4] Verificando configuración..."
if [ ! -f .env ]; then
    echo "ADVERTENCIA: Archivo .env no encontrado"
    echo "Copiando .env.example a .env..."
    cp .env.example .env
    echo ""
    echo "IMPORTANTE: Edita el archivo .env y configura tu DATABRICKS_TOKEN"
    echo ""
fi

echo "========================================"
echo "Instalación completada exitosamente!"
echo "========================================"
echo ""
echo "Próximos pasos:"
echo "1. Edita el archivo .env y configura tu DATABRICKS_TOKEN"
echo "2. Ejecuta: ./run.sh"
echo ""
