# Plan de Desarrollo Farmakit - Sistema de Gestión de Almacén Farmacéutico

## 📋 Resumen Ejecutivo

**Proyecto**: Farmakit - Sistema de gestión de almacén de fármacos y kits de investigación clínica  
**Cliente**: Hospital Ramon y Cajal  
**Fecha inicio**: Enero 2025  
**Versión**: 1.0.0-beta  

---

## 🎯 Decisiones Técnicas Clave

### 1. Arquitectura de la aplicación

**DECISIÓN FINAL**: Aplicación de escritorio en Python

**Razones**:
- ❌ **OpenEMR descartado**: Por motivos económicos, se prescinde del sistema OpenEMR
- ✅ **Desarrollo propio en Python**: Mayor control, sin costes de licencias
- ✅ **Aplicación local**: No requiere servidor externo, todo funciona en local
- ✅ **Usuario único**: No se requiere acceso simultáneo multiusuario

### 2. Stack tecnológico seleccionado

| Componente | Tecnología | Justificación |
|------------|------------|---------------|
| **Lenguaje** | Python 3.12.3 | Versión instalada en el sistema |
| **Framework GUI** | PySide6 | Licencia LGPL (libre comercialmente), oficial de Qt, moderno |
| **Base de datos** | SQLite | Sin instalación adicional, local, suficiente para un usuario |
| **ORM** | SQLAlchemy | Abstracción de BD, migraciones con Alembic |
| **Escaneo códigos** | OpenCV + pyzbar | Soporte EAN, QR, GS1 DataMatrix desde cámara PC |
| **Reportes** | ReportLab + openpyxl | PDF y Excel para auditorías |
| **Seguridad** | bcrypt + cryptography | Hash de contraseñas seguro |

### 3. Alternativas descartadas

- ❌ **PyQt5**: Licencia GPL/Comercial más restrictiva → **Seleccionado PySide6**
- ❌ **Flask/FastAPI (web)**: Requiere servidor → **Aplicación de escritorio**
- ❌ **PostgreSQL**: Requiere instalación/configuración → **SQLite**
- ❌ **Tkinter**: Menos profesional → **PySide6**
- ❌ **App móvil nativa**: Mayor complejidad → **Cámara PC desde escritorio**

---

## 🗂️ Estructura del Proyecto

```
Farmakit/
├── src/                          # Código fuente
│   ├── models/                   # Modelos SQLAlchemy (BD)
│   │   ├── __init__.py
│   │   ├── user.py              # Modelo Usuario
│   │   ├── producto.py          # Modelo Producto/Medicamento
│   │   ├── lote.py              # Modelo Lote
│   │   ├── ubicacion.py         # Modelo Ubicación (habitación/repisa/balda)
│   │   ├── movimiento.py        # Modelo Movimiento (trazabilidad)
│   │   └── alerta.py            # Modelo Alertas de caducidad
│   │
│   ├── views/                    # Interfaces PySide6
│   │   ├── __init__.py
│   │   ├── main_window.py       # Ventana principal
│   │   ├── login_window.py      # Ventana de login
│   │   ├── user_management.py   # Gestión de usuarios
│   │   ├── warehouse_config.py  # Configuración de almacén
│   │   ├── product_management.py # Gestión de productos
│   │   ├── scanner_window.py    # Ventana de escaneo
│   │   ├── alerts_window.py     # Ventana de alertas
│   │   └── reports_window.py    # Ventana de reportes
│   │
│   ├── controllers/              # Lógica de negocio
│   │   ├── __init__.py
│   │   ├── auth_controller.py   # Autenticación y autorización
│   │   ├── user_controller.py   # Lógica de usuarios
│   │   ├── product_controller.py # Lógica de productos
│   │   ├── warehouse_controller.py # Lógica de almacén
│   │   └── report_controller.py  # Lógica de reportes
│   │
│   ├── services/                 # Servicios especializados
│   │   ├── __init__.py
│   │   ├── scanner_service.py   # Servicio de escaneo (OpenCV + pyzbar)
│   │   ├── cima_service.py      # Integración con base CIMA (AEMPS)
│   │   ├── alert_service.py     # Servicio de alertas de caducidad
│   │   └── pdf_service.py       # Generación de PDFs
│   │
│   ├── database/                 # Configuración de BD
│   │   ├── __init__.py
│   │   ├── connection.py        # Conexión SQLite
│   │   ├── init_db.py          # Inicialización de BD
│   │   └── migrations/          # Migraciones Alembic
│   │
│   └── utils/                    # Utilidades
│       ├── __init__.py
│       ├── validators.py        # Validadores (códigos, fechas)
│       ├── constants.py         # Constantes del sistema
│       └── helpers.py           # Funciones auxiliares
│
├── resources/                    # Recursos estáticos
│   ├── icons/                   # Iconos de la aplicación
│   │   ├── app_icon.ico
│   │   ├── scan.png
│   │   ├── user.png
│   │   └── alert.png
│   └── styles/                  # Estilos QSS (Qt StyleSheets)
│       └── main.qss
│
├── data/                         # Datos y BD
│   ├── farmakit.db              # Base de datos SQLite (generada)
│   └── cima/                    # Datos CIMA (AEMPS)
│       └── medicamentos.json    # Base de datos de medicamentos
│
├── docs/                         # Documentación
│   └── manual_usuario.md
│
├── tests/                        # Tests unitarios
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_controllers.py
│   └── test_services.py
│
├── Documentos/                   # Documentación del proyecto
│   ├── OpenEMR_Farmakit_Tutorial_Ramon_y_Cajal.pdf
│   └── PLAN_DESARROLLO.md       # Este documento
│
├── requirements.txt              # Dependencias Python
├── .gitignore                   # Archivos ignorados por Git
├── README.md                    # Documentación principal
└── main.py                      # Punto de entrada de la aplicación
```

---

## 📊 Modelo de Datos (Base de Datos)

### Tablas principales

#### 1. **users** (Usuarios)
```
- id (PK)
- username (UNIQUE)
- password_hash
- full_name
- role (Farmacia, Investigador, Auditor)
- email
- is_active
- created_at
- updated_at
```

#### 2. **productos** (Medicamentos)
```
- id (PK)
- codigo_nacional
- ean (EAN13/GTIN)
- nombre
- laboratorio
- forma_farmaceutica
- codigo_atc
- dosis
- unidades_envase
- requiere_refrigeracion
- created_at
- updated_at
```

#### 3. **lotes**
```
- id (PK)
- producto_id (FK → productos)
- numero_lote
- fecha_caducidad
- cantidad_actual
- cantidad_inicial
- ubicacion_id (FK → ubicaciones)
- estado (Disponible, Bloqueado, Caducado)
- created_at
```

#### 4. **ubicaciones** (Estructura de almacén)
```
- id (PK)
- tipo (Habitacion, Repisa, Balda)
- codigo (ej: H1-R2-B3)
- nombre
- parent_id (FK → ubicaciones, para jerarquía)
- capacidad_max
- created_at
```

#### 5. **movimientos** (Auditoría)
```
- id (PK)
- lote_id (FK → lotes)
- user_id (FK → users)
- tipo_movimiento (Entrada, Salida, Ajuste, Transferencia)
- cantidad
- ubicacion_origen_id (FK → ubicaciones)
- ubicacion_destino_id (FK → ubicaciones)
- motivo
- observaciones
- timestamp
```

#### 6. **alertas**
```
- id (PK)
- lote_id (FK → lotes)
- tipo_alerta (Caducidad_90, Caducidad_30, Stock_Bajo)
- estado (Pendiente, Vista, Resuelta)
- fecha_generacion
- fecha_resolucion
```

---

## 🚀 Plan de Desarrollo (Fases)

### **FASE 0: Configuración inicial** ✅ (COMPLETADA)
- [x] Estructura de carpetas
- [x] requirements.txt
- [x] README.md
- [x] .gitignore
- [x] Documentación del plan

### **FASE 1: Base de datos y modelos** 🔄 (SIGUIENTE)
**Estimación**: 2-3 días

#### Tareas:
1. Crear modelos SQLAlchemy:
   - `models/user.py` → Usuario con roles
   - `models/producto.py` → Medicamentos
   - `models/lote.py` → Lotes con caducidad
   - `models/ubicacion.py` → Habitaciones/repisas/baldas
   - `models/movimiento.py` → Trazabilidad
   - `models/alerta.py` → Sistema de alertas

2. Configurar conexión a BD:
   - `database/connection.py` → Session SQLAlchemy
   - `database/init_db.py` → Crear tablas e insertar datos iniciales

3. Script de inicialización:
   - Crear usuario admin por defecto
   - Crear estructura de almacén inicial (2 habitaciones, 4 repisas, 5 baldas)

**Entregables**:
- Base de datos SQLite funcional
- Modelos completamente definidos
- Script de inicialización

---

### **FASE 2: Sistema de autenticación y usuarios** 🔜
**Estimación**: 2-3 días

#### Tareas:
1. Ventana de login (`views/login_window.py`)
2. Controlador de autenticación (`controllers/auth_controller.py`)
3. Hash de contraseñas con bcrypt
4. Sistema de sesión de usuario
5. Control de permisos por rol

**Entregables**:
- Login funcional
- Gestión de sesión
- Control de acceso basado en roles

---

### **FASE 3: Interfaz principal y navegación** 🔜
**Estimación**: 3-4 días

#### Tareas:
1. Ventana principal (`views/main_window.py`)
   - Menú de navegación
   - Barra de herramientas
   - Panel de estado
   - Área de trabajo central

2. Dashboard inicial:
   - Resumen de stock
   - Alertas pendientes
   - Últimos movimientos

3. Gestión de usuarios (`views/user_management.py`)
   - CRUD de usuarios
   - Asignación de roles

**Entregables**:
- Interfaz principal navegable
- Dashboard con información clave
- Gestión de usuarios completa

---

### **FASE 4: Módulo de almacén** 🔜
**Estimación**: 4-5 días

#### Tareas:
1. Configuración de ubicaciones (`views/warehouse_config.py`)
   - Añadir/editar/eliminar habitaciones
   - Añadir/editar/eliminar repisas
   - Añadir/editar/eliminar baldas
   - Vista de árbol jerárquico

2. Gestión de productos (`views/product_management.py`)
   - Alta de medicamentos
   - Búsqueda y filtrado
   - Edición de fichas

3. Gestión de lotes:
   - Asociar lote a producto
   - Control de caducidad
   - Asignación a ubicación

**Entregables**:
- Almacén configurable
- Gestión completa de productos
- Sistema de lotes operativo

---

### **FASE 5: Sistema de escaneo** 🔜
**Estimación**: 3-4 días

#### Tareas:
1. Servicio de escaneo (`services/scanner_service.py`)
   - Inicialización de cámara (OpenCV)
   - Decodificación de códigos (pyzbar)
   - Soporte para:
     - EAN13/GTIN
     - Códigos QR
     - GS1 DataMatrix

2. Ventana de escaneo (`views/scanner_window.py`)
   - Preview de cámara en tiempo real
   - Detección automática
   - Introducción manual (fallback)
   - Entrada de lote y caducidad

3. Integración con productos:
   - Búsqueda automática por EAN
   - Matching con base CIMA

**Entregables**:
- Escaneo de códigos funcional
- Entrada/salida mediante escaneo
- Búsqueda automática de productos

---

### **FASE 6: Sistema de alertas** 🔜
**Estimación**: 2-3 días

#### Tareas:
1. Servicio de alertas (`services/alert_service.py`)
   - Cálculo automático de alertas
   - Generación de notificaciones
   - Alertas a 90 días de caducidad
   - Alertas a 30 días de caducidad
   - Bloqueo automático de stock caducado

2. Ventana de alertas (`views/alerts_window.py`)
   - Lista de alertas pendientes
   - Filtros por tipo y estado
   - Marcado de alertas como vistas/resueltas

**Entregables**:
- Sistema de alertas automático
- Notificaciones en tiempo real
- Bloqueo de stock caducado

---

### **FASE 7: Reportes y auditoría** 🔜
**Estimación**: 3-4 días

#### Tareas:
1. Servicio de reportes (`services/pdf_service.py`)
   - Generación de PDFs (ReportLab)
   - Exportación a Excel (openpyxl)

2. Tipos de reportes:
   - Inventario actual
   - Movimientos por periodo
   - Productos próximos a caducar
   - Historial de un lote específico
   - Auditoría completa (AEMPS/SERMAS)

3. Ventana de reportes (`views/reports_window.py`)
   - Selección de tipo de reporte
   - Filtros y parámetros
   - Vista previa
   - Exportación

**Entregables**:
- Sistema de reportes completo
- Compatibilidad con auditorías oficiales
- Exportación a PDF y Excel

---

### **FASE 8: Integración CIMA (AEMPS)** 🔜
**Estimación**: 2-3 días

#### Tareas:
1. Descarga de base de datos CIMA
2. Parser de datos (`services/cima_service.py`)
3. Importación periódica
4. Matching automático al escanear
5. Actualización de fichas

**Entregables**:
- Base de datos CIMA integrada
- Matching automático funcional
- Actualización periódica

---

### **FASE 9: Testing y optimización** 🔜
**Estimación**: 3-4 días

#### Tareas:
1. Tests unitarios (pytest)
2. Tests de integración
3. Pruebas de rendimiento
4. Corrección de bugs
5. Optimización de consultas

**Entregables**:
- Suite de tests completa
- Aplicación optimizada
- Documentación de bugs corregidos

---

### **FASE 10: Documentación y despliegue** 🔜
**Estimación**: 2-3 días

#### Tareas:
1. Manual de usuario completo
2. Guía de instalación
3. Documentación técnica
4. Video tutoriales (opcional)
5. Empaquetado de la aplicación (PyInstaller)
6. Instalador Windows

**Entregables**:
- Manual de usuario
- Documentación técnica
- Ejecutable instalable

---

## 📅 Cronograma estimado

| Fase | Duración | Acumulado |
|------|----------|-----------|
| Fase 0: Configuración | 1 día | 1 día |
| Fase 1: Base de datos | 3 días | 4 días |
| Fase 2: Autenticación | 3 días | 7 días |
| Fase 3: Interfaz principal | 4 días | 11 días |
| Fase 4: Módulo almacén | 5 días | 16 días |
| Fase 5: Escaneo | 4 días | 20 días |
| Fase 6: Alertas | 3 días | 23 días |
| Fase 7: Reportes | 4 días | 27 días |
| Fase 8: CIMA | 3 días | 30 días |
| Fase 9: Testing | 4 días | 34 días |
| Fase 10: Documentación | 3 días | 37 días |

**Total estimado**: ~37 días laborables (~7-8 semanas)

---

## 🎨 Diseño de interfaz (Wireframes conceptuales)

### Ventana de Login
```
┌─────────────────────────────────┐
│         FARMAKIT 🏥             │
│   Sistema de Gestión Farmacéutica│
├─────────────────────────────────┤
│                                 │
│   Usuario:  [____________]      │
│                                 │
│   Contraseña: [____________]    │
│                                 │
│       [  Iniciar Sesión  ]      │
│                                 │
└─────────────────────────────────┘
```

### Ventana Principal
```
┌──────────────────────────────────────────────────────┐
│ Farmakit | Usuario: Admin | Rol: Farmacia      [X]   │
├─────────┬────────────────────────────────────────────┤
│ MENÚ    │                                            │
│         │         DASHBOARD                          │
│ 📦 Stock│  ┌──────────────┬──────────────┐          │
│ 👥 Users│  │ Stock Total: │ Alertas:     │          │
│ 📍 Ubic.│  │   1,250 uds  │    12 ⚠️     │          │
│ 📊 Alert│  └──────────────┴──────────────┘          │
│ 📑 Report│                                           │
│ 🔍 Scan │  Últimos movimientos:                     │
│ ⚙️ Config│  - Entrada Paracetamol 1g ...            │
│         │  - Salida Ibuprofeno 600mg...             │
└─────────┴────────────────────────────────────────────┘
```

---

## 🔐 Roles y permisos

### 1. **Administrador**
- Gestión completa de usuarios
- Configuración del sistema
- Acceso a todos los módulos
- Generación de reportes de auditoría

### 2. **Farmacia**
- Gestión de productos y lotes
- Entrada/salida de stock
- Escaneo de códigos
- Consulta de alertas
- Generación de reportes operativos

### 3. **Investigador**
- Consulta de stock
- Reserva de medicamentos
- Escaneo para verificación
- Solo lectura en la mayoría de módulos

### 4. **Auditor**
- Solo lectura en todos los módulos
- Acceso completo a reportes
- Consulta de trazabilidad
- Exportación de datos

---

## 📝 Requisitos funcionales detallados

### RF-01: Gestión de usuarios
- Alta, baja, modificación de usuarios
- Asignación de roles
- Activación/desactivación de cuentas
- Cambio de contraseña obligatorio en primer acceso

### RF-02: Autenticación
- Login con usuario y contraseña
- Hash seguro de contraseñas (bcrypt)
- Sesión con timeout automático
- Cierre de sesión manual

### RF-03: Gestión de almacén
- Configuración jerárquica: Habitación → Repisa → Balda
- Añadir/editar/eliminar ubicaciones
- Asignación de capacidad máxima
- Visualización de árbol de ubicaciones

### RF-04: Gestión de productos
- Alta de medicamentos
- Campos obligatorios: Nombre, Laboratorio, EAN
- Campos opcionales: ATC, Forma farmacéutica, Refrigeración
- Búsqueda y filtrado
- Edición de fichas

### RF-05: Gestión de lotes
- Asociación lote-producto
- Campos: Número de lote, Caducidad, Cantidad, Ubicación
- Estados: Disponible, Bloqueado, Caducado
- Trazabilidad completa

### RF-06: Escaneo de códigos
- Soporte EAN13, QR, GS1 DataMatrix
- Activación de cámara desde aplicación
- Preview en tiempo real
- Decodificación automática
- Fallback a entrada manual

### RF-07: Sistema de alertas
- Generación automática al acercarse caducidad
- Alerta 90 días: Notificación
- Alerta 30 días: Advertencia
- Alerta caducado: Bloqueo automático
- Notificaciones en pantalla

### RF-08: Reportes
- Inventario actual
- Movimientos por fecha
- Productos próximos a caducar
- Trazabilidad de lote
- Auditoría completa
- Exportación PDF y Excel

### RF-09: Integración CIMA
- Importación base de datos AEMPS
- Matching automático por EAN
- Actualización periódica
- Validación de datos

### RF-10: Auditoría
- Registro de todos los movimientos
- Timestamp automático
- Usuario responsable
- Motivo y observaciones
- Inmutabilidad de registros

---

## 🛡️ Requisitos no funcionales

### RNF-01: Seguridad
- Encriptación de contraseñas
- Control de acceso por roles
- Auditoría completa de acciones
- Sesión con timeout

### RNF-02: Rendimiento
- Tiempo de respuesta < 1 segundo
- Escaneo en tiempo real
- Base de datos optimizada

### RNF-03: Usabilidad
- Interfaz intuitiva
- Navegación clara
- Mensajes de error descriptivos
- Confirmación de acciones críticas

### RNF-04: Mantenibilidad
- Código modular
- Separación de responsabilidades
- Documentación completa
- Tests unitarios

### RNF-05: Portabilidad
- Funcional en Windows 10/11
- Sin dependencias de servidor
- Base de datos portátil

---

## 🧪 Plan de pruebas

### Pruebas unitarias
- Modelos de datos
- Controladores
- Servicios
- Validadores

### Pruebas de integración
- Flujo completo entrada/salida
- Generación de reportes
- Sistema de alertas

### Pruebas de usuario
- Navegación por interfaz
- Escaneo de códigos reales
- Generación de reportes
- Gestión de usuarios

---

## 📚 Recursos y referencias

### Documentación oficial
- [PySide6 Documentation](https://doc.qt.io/qtforpython/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [OpenCV Documentation](https://docs.opencv.org/)
- [pyzbar Documentation](https://pypi.org/project/pyzbar/)

### Base de datos CIMA
- [CIMA AEMPS](https://cima.aemps.es/)
- Descarga de base de datos de medicamentos

### Normativa
- Guía de Buenas Prácticas de Distribución (GDP)
- Normativa AEMPS para almacenamiento
- Requisitos SERMAS

---

## 🎯 Criterios de éxito

1. ✅ Aplicación funcional sin errores críticos
2. ✅ Todos los módulos implementados
3. ✅ Sistema de escaneo operativo
4. ✅ Alertas automáticas funcionando
5. ✅ Reportes compatibles con auditoría
6. ✅ Documentación completa
7. ✅ Manual de usuario finalizado
8. ✅ Tests pasando al 100%

---

## 📞 Contacto y soporte

**Desarrollador**: Ángel  
**Cliente**: Hospital Ramon y Cajal - Servicio de Farmacia  
**Fecha última actualización**: Enero 2025  

---

**Estado actual**: ✅ Fase 0 completada - Configuración inicial  
**Siguiente paso**: 🔄 Fase 1 - Desarrollo de base de datos y modelos
