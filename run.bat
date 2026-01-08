@echo off
REM Script para ejecutar Tomonorte BI Dashboard
REM Windows Batch Script

echo ========================================
echo Tomonorte BI Dashboard
echo ========================================
echo.

REM Verificar entorno virtual
if not exist venv (
    echo ERROR: Entorno virtual no encontrado
    echo Por favor ejecuta install.bat primero
    pause
    exit /b 1
)

REM Activar entorno virtual
echo Activando entorno virtual...
call venv\Scripts\activate.bat

REM Verificar .env
if not exist .env (
    echo ADVERTENCIA: Archivo .env no encontrado
    echo Usando .env.example...
    copy .env.example .env
)

REM Ejecutar aplicación
echo.
echo Iniciando Tomonorte BI Dashboard...
echo La aplicacion se abrira en tu navegador en http://localhost:8501
echo.
echo Presiona Ctrl+C para detener la aplicacion
echo.
streamlit run app.py

pause
