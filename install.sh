#!/bin/bash
# Script de instalación automática de Farmakit para Linux/macOS
# Ejecuta: chmod +x install.sh && ./install.sh

echo "================================================================"
echo "FARMAKIT - Instalación Automática"
echo "================================================================"
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ ERROR: Python3 no está instalado"
    echo "Por favor, instala Python 3.10 o superior"
    exit 1
fi

echo "✅ [1/5] Python detectado correctamente"
echo ""

# Crear entorno virtual
echo "🔄 [2/5] Creando entorno virtual..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "❌ ERROR: No se pudo crear el entorno virtual"
    exit 1
fi
echo "✅ Entorno virtual creado correctamente"
echo ""

# Activar entorno virtual
echo "🔄 [3/5] Activando entorno virtual..."
source venv/bin/activate

# Instalar dependencias
echo "🔄 [4/5] Instalando dependencias..."
pip install --upgrade pip
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ ERROR: No se pudieron instalar las dependencias"
    exit 1
fi
echo "✅ Dependencias instaladas correctamente"
echo ""

# Inicializar base de datos
echo "🔄 [5/5] ¿Desea inicializar la base de datos ahora? (s/N)"
read -p "Respuesta: " INIT_DB
if [ "$INIT_DB" = "s" ] || [ "$INIT_DB" = "S" ]; then
    echo "Inicializando base de datos..."
    python3 main.py << EOF
1
s
6
EOF
    echo ""
    echo "✅ Base de datos inicializada"
    echo ""
    
    echo "¿Desea cargar datos de prueba? (s/N)"
    read -p "Respuesta: " LOAD_DATA
    if [ "$LOAD_DATA" = "s" ] || [ "$LOAD_DATA" = "S" ]; then
        echo "Cargando datos de prueba..."
        python3 main.py << EOF
4
6
EOF
        echo "✅ Datos de prueba cargados"
    fi
fi

echo ""
echo "================================================================"
echo "✅ INSTALACIÓN COMPLETADA CON ÉXITO"
echo "================================================================"
echo ""
echo "Para ejecutar Farmakit:"
echo "  1. Activa el entorno virtual: source venv/bin/activate"
echo "  2. Ejecuta: python3 main.py"
echo "  3. Selecciona opción 2"
echo ""
echo "Credenciales por defecto:"
echo "  Usuario: admin"
echo "  Contraseña: admin123"
echo ""
echo "================================================================"
