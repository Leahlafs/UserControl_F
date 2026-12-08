@echo off
REM ==========================================================================
REM  UserControl v2.0 - Script de ejecucion para Windows
REM  UFHEC - Practica final de Metodo Evolutivo de Ingenieria de Software
REM
REM  Uso:
REM    iniciar.bat           Instala dependencias e inicia la aplicacion
REM    iniciar.bat pruebas   Ejecuta las pruebas automatizadas (pytest)
REM    iniciar.bat demo      Carga usuarios ficticios de ejemplo y luego inicia
REM ==========================================================================
setlocal
chcp 65001 >nul
cd /d "%~dp0"

echo.
echo  ===============================================
echo    UserControl v2.0  -  UFHEC
echo  ===============================================
echo.

REM --- 1. Verificar Python -----------------------------------------------
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
    where python >nul 2>nul && set "PY=python"
)
if not defined PY (
    echo [ERROR] No se encontro Python. Instale Python 3.10 o superior desde
    echo         https://www.python.org/downloads/ y marque "Add python.exe to PATH".
    pause
    exit /b 1
)

REM --- 2. Crear entorno virtual si no existe ------------------------------
if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creando entorno virtual .venv ...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] No se pudo crear el entorno virtual.
        pause
        exit /b 1
    )
) else (
    echo [1/3] Entorno virtual encontrado.
)

set "VPY=.venv\Scripts\python.exe"

REM --- 3. Instalar dependencias -------------------------------------------
echo [2/3] Instalando dependencias ...
"%VPY%" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 (
    echo [ERROR] No se pudieron instalar las dependencias. Verifique su conexion a Internet.
    pause
    exit /b 1
)

REM --- 4. Modo pruebas ----------------------------------------------------
if /i "%~1"=="pruebas" goto :pruebas

REM --- 5. Datos de demostracion (opcional) --------------------------------
if /i "%~1"=="demo" (
    echo       Cargando usuarios ficticios de ejemplo ...
    "%VPY%" database.py --demo
)

echo       Primer uso: si no existe un administrador, la aplicacion
echo       mostrara la pantalla para crearlo.

REM --- 6. Iniciar la aplicacion -------------------------------------------
echo [3/3] Iniciando UserControl en http://127.0.0.1:5000
echo       Presione CTRL+C para detener el servidor.
echo.
start "" "http://127.0.0.1:5000"
"%VPY%" app.py
endlocal
exit /b 0

:pruebas
echo [3/3] Ejecutando pruebas automatizadas ...
echo.
"%VPY%" -m pytest -v
set "RESULTADO=%errorlevel%"
echo.
if "%RESULTADO%"=="0" (echo  Todas las pruebas finalizaron correctamente.) else (echo  Hay pruebas con fallos. Revise el detalle anterior.)
pause
endlocal & exit /b %RESULTADO%
