@echo off
REM Script de instalación para Tomonorte BI Dashboard
REM Windows Batch Script

echo ========================================
echo Tomonorte BI Dashboard - Instalacion
echo ========================================
echo.

REM Verificar Python
echo [1/4] Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no esta instalado o no esta en el PATH
    echo Por favor instala Python 3.8 o superior
    pause
    exit /b 1
)
python --version
echo.

REM Crear entorno virtual
echo [2/4] Creando entorno virtual...
if exist venv (
    echo Entorno virtual ya existe, saltando...
) else (
    python -m venv venv
    echo Entorno virtual creado exitosamente
)
echo.

REM Activar entorno virtual e instalar dependencias
echo [3/4] Instalando dependencias...
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt
echo.

REM Verificar archivo .env
echo [4/4] Verificando configuracion...
if not exist .env (
    echo ADVERTENCIA: Archivo .env no encontrado
    echo Copiando .env.example a .env...
    copy .env.example .env
    echo.
    echo IMPORTANTE: Edita el archivo .env y configura tu DATABRICKS_TOKEN
    echo.
)

echo ========================================
echo Instalacion completada exitosamente!
echo ========================================
echo.
echo Proximos pasos:
echo 1. Edita el archivo .env y configura tu DATABRICKS_TOKEN
echo 2. Ejecuta: run.bat
echo.
pause
