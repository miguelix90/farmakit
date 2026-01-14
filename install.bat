@echo off
REM Script de instalación automática de Farmakit para Windows
REM Ejecuta este archivo para configurar todo automáticamente

echo ================================================================
echo FARMAKIT - Instalacion Automatica
echo ================================================================
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no esta instalado
    echo Por favor, instala Python 3.10 o superior desde python.org
    pause
    exit /b 1
)

echo [1/5] Python detectado correctamente
echo.

REM Crear entorno virtual
echo [2/5] Creando entorno virtual...
python -m venv venv
if errorlevel 1 (
    echo ERROR: No se pudo crear el entorno virtual
    pause
    exit /b 1
)
echo Entorno virtual creado correctamente
echo.

REM Activar entorno virtual
echo [3/5] Activando entorno virtual...
call venv\Scripts\activate.bat

REM Instalar dependencias
echo [4/5] Instalando dependencias...
pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: No se pudieron instalar las dependencias
    pause
    exit /b 1
)
echo Dependencias instaladas correctamente
echo.

REM Inicializar base de datos
echo [5/5] ¿Desea inicializar la base de datos ahora? (S/N)
set /p INIT_DB="Respuesta: "
if /i "%INIT_DB%"=="S" (
    echo Inicializando base de datos...
    python main.py <<EOF
1
s
6
EOF
    echo.
    echo Base de datos inicializada
    echo.
    
    echo ¿Desea cargar datos de prueba? (S/N)
    set /p LOAD_DATA="Respuesta: "
    if /i "%LOAD_DATA%"=="S" (
        echo Cargando datos de prueba...
        python main.py <<EOF
4
6
EOF
        echo Datos de prueba cargados
    )
)

echo.
echo ================================================================
echo INSTALACION COMPLETADA CON EXITO
echo ================================================================
echo.
echo Para ejecutar Farmakit:
echo   1. Activa el entorno virtual: venv\Scripts\activate
echo   2. Ejecuta: python main.py
echo   3. Selecciona opcion 2
echo.
echo Credenciales por defecto:
echo   Usuario: admin
echo   Contraseña: admin123
echo.
echo ================================================================
pause
