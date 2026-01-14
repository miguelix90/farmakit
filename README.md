# 🏥 Farmakit - Sistema de Gestión Farmacéutica

Sistema completo de gestión de almacén farmacéutico para hospitales, desarrollado para el Hospital Ramón y Cajal.

## 📋 Descripción

Farmakit es un sistema integral que permite:
- ✅ Gestión de usuarios con roles (Admin, Farmacia, Investigador, Auditor)
- ✅ Gestión de productos farmacéuticos
- ✅ Control de ubicaciones jerárquicas (Habitaciones → Repisas → Baldas)
- ✅ Gestión de lotes con control de caducidades
- ✅ Registro completo de movimientos (trazabilidad)
- ✅ Sistema de alertas automáticas configurables
- ✅ Dashboard con estadísticas

## 🚀 Instalación Rápida

### Requisitos previos
- **Python 3.10 o superior**
- Windows, macOS o Linux

### Paso 1: Descomprimir el proyecto
```bash
# Extraer el archivo ZIP en una carpeta
cd Farmakit
```

### Paso 2: Crear entorno virtual (recomendado)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Paso 3: Instalar dependencias
```bash
pip install -r requirements.txt
```

### Paso 4: Inicializar la base de datos
```bash
python main.py
# Selecciona opción 1: Inicializar base de datos
```

### Paso 5 (Opcional): Cargar datos de prueba
```bash
# En el mismo menú
# Selecciona opción 4: Crear datos de prueba completos
```

### Paso 6: Ejecutar la aplicación
```bash
# Selecciona opción 2: Ejecutar aplicación
```

## 🔐 Credenciales por defecto

**Usuario administrador:**
- Usuario: `admin`
- Contraseña: `admin123`

**Usuarios de prueba** (si cargaste datos de prueba):
- `farmacia1` / `farm123`
- `investigador1` / `inv123`
- `auditor1` / `aud123`

⚠️ **IMPORTANTE:** Cambiar las contraseñas en el primer login.

## 📁 Estructura del Proyecto

```
Farmakit/
│
├── main.py                    # Punto de entrada principal
├── requirements.txt           # Dependencias Python
├── README.md                  # Este archivo
│
├── src/                       # Código fuente
│   ├── controllers/           # Lógica de negocio
│   ├── models/                # Modelos de base de datos
│   ├── views/                 # Interfaz gráfica (PySide6)
│   ├── database/              # Gestión de base de datos
│   └── utils/                 # Utilidades y constantes
│
└── data/                      # Base de datos SQLite (se crea automáticamente)
```

## 🧪 Datos de Prueba

Al ejecutar la opción 4 del menú, se crean:

- **8 productos** farmacéuticos realistas
- **18 lotes** con diferentes estados de caducidad:
  - 🔴 Lotes caducados (para alertas críticas)
  - 🟠 Lotes próximos a caducar (≤30 días)
  - 🟡 Lotes con caducidad media (31-90 días)
  - ✅ Lotes normales (>90 días)
  - 📉 Productos con stock bajo
- **4 movimientos** de ejemplo
- **5 usuarios** de prueba (todos los roles)

## ⚙️ Características Principales

### 1. Sistema de Alertas Automáticas
- Calcula alertas en tiempo real
- Configurable por el usuario (umbrales personalizados)
- Tres niveles de prioridad:
  - 🔴 **Alta**: Lotes que caducan en ≤30 días
  - 🟠 **Media**: Lotes que caducan en 31-90 días
  - 🟡 **Baja**: Productos con stock bajo

### 2. Control de Permisos
- **Admin**: Acceso completo
- **Farmacia**: Gestión de productos, lotes y movimientos
- **Investigador**: Consulta y reservas
- **Auditor**: Solo lectura y reportes

### 3. Trazabilidad Completa
Todos los movimientos quedan registrados:
- 📥 Entradas
- 📤 Salidas
- 🔄 Transferencias
- ⚙️ Ajustes de inventario

## 🛠️ Tecnologías Utilizadas

- **Python 3.10+**
- **PySide6** (Qt for Python) - Interfaz gráfica
- **SQLAlchemy** - ORM para base de datos
- **SQLite** - Base de datos
- **bcrypt** - Encriptación de contraseñas

## 📞 Soporte

Para preguntas o problemas:
- Revisar el menú de opciones en `python main.py`
- Opción 5: Verificar estado del sistema

## 📝 Notas Importantes

1. **Base de datos**: Se crea automáticamente en la carpeta `data/`
2. **Primer uso**: Siempre ejecutar opción 1 para inicializar
3. **Datos de prueba**: Útiles para explorar todas las funcionalidades
4. **Entorno virtual**: Recomendado para evitar conflictos de dependencias

## 🔄 Reiniciar el Sistema

Si necesitas empezar de cero:
```bash
python main.py
# Opción 1: Inicializar base de datos
# Confirmar: s (Se eliminarán todos los datos)
```

## 📊 Capturas de Funcionalidades

- Dashboard con estadísticas en tiempo real
- Gestión de productos con búsqueda y filtros
- Control de lotes con alertas visuales por color
- Sistema de movimientos con trazabilidad completa
- Alertas automáticas configurables

---

**Desarrollado por:** Ángel del Rey y Miguel A. Huete  
**Cliente:** Hospital Ramón y Cajal  
**Fecha:** Enero 2025  
**Versión:** 1.0.0
