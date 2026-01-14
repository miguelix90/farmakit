# 💊 FARMAKIT - Sistema de Gestión Farmacéutica

Sistema integral de gestión de inventario farmacéutico diseñado para hospitales y centros de investigación clínica.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![PySide6](https://img.shields.io/badge/PySide6-6.6+-green.svg)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## 📋 Índice

- [Características](#características)
- [Requisitos del Sistema](#requisitos-del-sistema)
- [Instalación](#instalación)
  - [Windows](#windows)
  - [Linux/Mac](#linuxmac)
- [Configuración Inicial](#configuración-inicial)
- [Uso](#uso)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Desarrollo](#desarrollo)
- [Soporte](#soporte)

---

## ✨ Características

### **Gestión Completa**
- ✅ **Productos Farmacéuticos**: Registro con códigos EAN13, CNacional, ATC
- ✅ **Lotes**: Control de caducidades, ubicaciones y stock
- ✅ **Ubicaciones**: Gestión jerárquica (Habitaciones → Repisas → Baldas)
- ✅ **Movimientos**: Trazabilidad completa de entradas/salidas
- ✅ **Usuarios**: Sistema de roles (Admin, Farmacéutico, Investigador, Auditor)

### **Alertas Automáticas**
- 🔴 Productos próximos a caducar (30 días)
- 🟠 Productos próximos a vencer (90 días)
- 🔵 Stock bajo mínimo

### **Sistema de Escaneo (FASE 4)**
- 📷 Escaneo por webcam (EAN13, QR, DataMatrix)
- ⌨️ Entrada manual de códigos
- 🔍 Búsqueda instantánea por EAN
- ➕ Creación rápida de productos/lotes

### **Dashboard Estadístico**
- 📊 Visualización en tiempo real
- 📈 Gráficos de alertas y movimientos
- 🎯 Indicadores clave (KPIs)

---

## 💻 Requisitos del Sistema

### **Mínimos**
- **Sistema Operativo**: Windows 10/11, Linux (Ubuntu 20.04+), macOS 10.15+
- **Python**: 3.10 o superior
- **RAM**: 4 GB
- **Disco**: 500 MB libres
- **Resolución**: 1280x720 o superior

### **Recomendados**
- **Python**: 3.11+
- **RAM**: 8 GB
- **Disco**: 1 GB libres
- **Webcam**: Para función de escaneo (opcional)

---

## 🚀 Instalación

### **Windows**

#### **Opción A: Script Automático (Recomendado)**

1. **Clonar el repositorio:**
```bash
git clone https://github.com/TU_USUARIO/Farmakit.git
cd Farmakit
```

2. **Ejecutar instalador:**
```bash
install.bat
```

3. **Ejecutar aplicación:**
```bash
venv\Scripts\activate
python main.py
```

#### **Opción B: Instalación Manual**

1. **Clonar el repositorio:**
```bash
git clone https://github.com/TU_USUARIO/Farmakit.git
cd Farmakit
```

2. **Crear entorno virtual:**
```bash
python -m venv venv
```

3. **Activar entorno virtual:**
```bash
venv\Scripts\activate
```

4. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

5. **Ejecutar aplicación:**
```bash
python main.py
```

---

### **Linux/Mac**

#### **Opción A: Script Automático (Recomendado)**

1. **Clonar el repositorio:**
```bash
git clone https://github.com/TU_USUARIO/Farmakit.git
cd Farmakit
```

2. **Dar permisos y ejecutar instalador:**
```bash
chmod +x install.sh
./install.sh
```

3. **Ejecutar aplicación:**
```bash
source venv/bin/activate
python main.py
```

#### **Opción B: Instalación Manual**

1. **Clonar el repositorio:**
```bash
git clone https://github.com/TU_USUARIO/Farmakit.git
cd Farmakit
```

2. **Crear entorno virtual:**
```bash
python3 -m venv venv
```

3. **Activar entorno virtual:**
```bash
source venv/bin/activate
```

4. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

5. **Ejecutar aplicación:**
```bash
python main.py
```

---

## ⚙️ Configuración Inicial

### **Primera Ejecución**

Al ejecutar `python main.py` por primera vez:

1. ✅ Se creará automáticamente la base de datos en `data/farmakit.db`
2. ✅ Se generarán datos de prueba (opcional)
3. ✅ Se creará el usuario administrador por defecto

### **Credenciales por Defecto**

```
Usuario: admin
Contraseña: admin123
```

⚠️ **IMPORTANTE**: Cambiar la contraseña después del primer login.

---

## 📖 Uso

### **Login**
```
1. Ejecutar: python main.py
2. Introducir credenciales
3. Acceder al dashboard
```

### **Gestión de Productos**
```
1. Click en "📦 Productos"
2. Botón "➕ Nuevo Producto"
3. Rellenar formulario (Código Nacional y Nombre obligatorios)
4. Guardar
```

### **Escaneo de Códigos**
```
1. Click en "📷 Escanear"
2. Opción A: Click "▶️ Iniciar Escaneo" (webcam)
   Opción B: Click "⌨️ Entrada Manual" (teclado)
3. Si existe: Ver info + añadir lote
4. Si NO existe: Crear producto con EAN pre-rellenado
```

### **Gestión de Lotes**
```
1. Click en "🏷️ Lotes"
2. Botón "➕ Nuevo Lote"
3. Seleccionar producto y ubicación
4. Establecer cantidad y fecha de caducidad
5. Guardar
```

---

## 📁 Estructura del Proyecto

```
Farmakit/
├── src/
│   ├── controllers/        # Lógica de negocio
│   ├── database/           # Configuración BD
│   ├── models/             # Modelos SQLAlchemy
│   ├── services/           # Servicios (escaneo, etc.)
│   ├── utils/              # Utilidades y constantes
│   └── views/              # Interfaces PySide6
├── data/                   # Base de datos (creada automáticamente)
├── tests/                  # Tests unitarios
├── docs/                   # Documentación adicional
├── resources/              # Recursos (iconos, etc.)
├── main.py                 # Punto de entrada
├── requirements.txt        # Dependencias Python
├── install.bat             # Instalador Windows
├── install.sh              # Instalador Linux/Mac
└── README.md               # Este archivo
```

---

## 🛠️ Desarrollo

### **Ejecutar Tests**

```bash
# Activar entorno virtual primero
pytest
```

### **Linting**

```bash
# Instalar herramientas de desarrollo
pip install flake8 black

# Ejecutar
flake8 src/
black src/
```

### **Contribuir**

1. Fork el proyecto
2. Crear rama: `git checkout -b feature/nueva-funcionalidad`
3. Commit cambios: `git commit -m 'Añadir nueva funcionalidad'`
4. Push: `git push origin feature/nueva-funcionalidad`
5. Crear Pull Request

---

## 🐛 Solución de Problemas

### **Error: ModuleNotFoundError**
```bash
# Asegúrate de tener el entorno virtual activado
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Reinstalar dependencias
pip install -r requirements.txt
```

### **Error: No se detecta la cámara**
```
1. Verificar que la cámara está conectada
2. Windows: Configuración → Privacidad → Cámara
3. Cerrar otras apps que usen la cámara (Zoom, Teams)
4. Usar "Entrada Manual" como alternativa
```

### **Error: Base de datos bloqueada**
```bash
# Cerrar todas las instancias de Farmakit
# Eliminar archivo de bloqueo
rm data/farmakit.db-journal
```

---

## 📞 Soporte

- **Issues**: [GitHub Issues](https://github.com/TU_USUARIO/Farmakit/issues)
- **Email**: tu.email@ejemplo.com
- **Documentación**: [Wiki del proyecto](https://github.com/TU_USUARIO/Farmakit/wiki)

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo [LICENSE](LICENSE) para más detalles.

---

## 👥 Autores

- **Miguel Ángel** - *Desarrollo Principal* - [Tu GitHub](https://github.com/TU_USUARIO)

---

## 🙏 Agradecimientos

- Comunidad Python
- PySide6 Team
- SQLAlchemy Contributors
- Hospital Ramón y Cajal (piloto)

---

## 📊 Estado del Proyecto

### **Fases Completadas**
- ✅ **Fase 1**: Autenticación y Usuarios
- ✅ **Fase 2**: Gestión de Productos
- ✅ **Fase 3**: Lotes, Ubicaciones y Movimientos
- ✅ **Fase 4**: Sistema de Escaneo

### **Próximas Fases**
- 🔄 **Fase 5**: Reportes y Exportaciones
- 📅 **Fase 6**: Integración OpenEMR (opcional)

---

## 📸 Screenshots

*(Añadir capturas de pantalla aquí)*

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Gestión de Productos
![Productos](docs/screenshots/productos.png)

### Sistema de Escaneo
![Escaneo](docs/screenshots/escaneo.png)

---

**Versión**: 1.0.0-beta | **Fecha**: Enero 2026 | **FASE 4: Escaneo Completada**
