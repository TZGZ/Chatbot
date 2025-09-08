@echo off
title Debug ChatBot IA
echo ========================================
echo   Debug de ChatBot IA
echo ========================================
echo.

:: Verificar version de Python
python --version
IF ERRORLEVEL 1 (
    echo [ERROR] No se encontro Python en tu sistema.
    echo Descargalo desde https://www.python.org/downloads/windows/
    pause
    exit /b
)

:: Crear entorno virtual si no existe
if not exist venv (
    echo Creando entorno virtual...
    python -m venv venv
)

:: Activar entorno virtual
call venv\Scripts\activate

:: Instalar dependencias necesarias
echo Instalando dependencias...
pip install --upgrade pip
pip install customtkinter pillow

:: Ejecutar el chatbot
echo.
echo Iniciando ChatBot IA...
echo ========================
python chatbot_ui_typo_tolerant.py

:: Mantener la ventana abierta para ver errores
echo.
echo Si ves un error arriba, copialo para revisarlo.
pause
