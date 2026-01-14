## 📚 FARMAKIT - Documentación de Base de Datos (Fase 1)

**Sistema de Gestión de Almacén Farmacéutico**  
Hospital Ramon y Cajal  
Versión: 1.0.0-beta  
Fecha: Enero 2025

---

## 📋 Índice

1. [Introducción](#introducción)
2. [Estructura de la Base de Datos](#estructura-de-la-base-de-datos)
3. [Modelos y Tablas](#modelos-y-tablas)
4. [Códigos y Convenciones](#códigos-y-convenciones)
5. [Datos Iniciales](#datos-iniciales)
6. [Uso de la Base de Datos](#uso-de-la-base-de-datos)
7. [Ejemplos de Código](#ejemplos-de-código)
8. [Preguntas Frecuentes](#preguntas-frecuentes)

---

## 🎯 Introducción

### ¿Qué es la Fase 1?

La Fase 1 del proyecto Farmakit establece los **cimientos de datos** del sistema. En esta fase se ha desarrollado:

- ✅ **6 modelos de base de datos** con SQLAlchemy
- ✅ **Sistema de validación** de datos
- ✅ **Constantes y enumeraciones** del sistema
- ✅ **Script de inicialización** automática
- ✅ **Estructura del almacén** pre-configurada
- ✅ **Usuario administrador** por defecto

### Tecnologías utilizadas

| Tecnología | Versión | Uso |
|------------|---------|-----|
| **SQLite** | 3.x | Base de datos local |
| **SQLAlchemy** | 2.0+ | ORM (Mapeo objeto-relacional) |
| **bcrypt** | 4.1+ | Hash seguro de contraseñas |
| **Python** | 3.12.3 | Lenguaje de programación |

---

## 🗄️ Estructura de la Base de Datos

### Diagrama de Relaciones

```
┌─────────────┐
│   users     │──┐
│ (Usuarios)  │  │
└─────────────┘  │
                 │
                 │   ┌──────────────┐
                 └──▶│ movimientos  │
                     │ (Auditoría)  │
                 ┌──▶│              │
                 │   └──────────────┘
                 │          │
┌─────────────┐  │          │
│ ubicaciones │──┘          │
│ (Almacén)   │◀────────────┤
└─────────────┘             │
       │                    │
       │   ┌─────────────┐  │
       └──▶│   lotes     │──┘
           │             │
           └─────────────┘
                  │
                  │
           ┌──────┴──────┐
           │             │
    ┌──────▼──────┐  ┌──▼──────┐
    │  productos  │  │ alertas │
    │             │  │         │
    └─────────────┘  └─────────┘
```

### Archivos de la Fase 1

```
src/
├── utils/
│   ├── constants.py          # Enums y constantes del sistema
│   └── validators.py         # Validadores de datos
│
├── database/
│   ├── base.py              # Clase base SQLAlchemy
│   ├── connection.py        # Configuración de conexión
│   └── init_db.py           # Script de inicialización
│
└── models/
    ├── __init__.py          # Importa todos los modelos
    ├── user.py              # Modelo de usuarios
    ├── ubicacion.py         # Modelo de ubicaciones
    ├── producto.py          # Modelo de productos
    ├── lote.py              # Modelo de lotes
    ├── movimiento.py        # Modelo de movimientos
    └── alerta.py            # Modelo de alertas
```

---

## 📊 Modelos y Tablas

### 1. Tabla `users` (Usuarios del sistema)

**Descripción**: Almacena los usuarios que pueden acceder al sistema.

**Columnas**:

| Campo | Tipo | Obligatorio | Descripción |
|-------|------|-------------|-------------|
| `id` | Integer | ✅ | ID único (clave primaria) |
| `username` | String(50) | ✅ | Nombre de usuario (único) |
| `password_hash` | String(255) | ✅ | Contraseña hasheada (bcrypt) |
| `full_name` | String(100) | ✅ | Nombre completo |
| `role` | Enum | ✅ | Rol del usuario |
| `email` | String(100) | ❌ | Email (opcional) |
| `is_active` | Boolean | ✅ | Usuario activo (default: True) |
| `created_at` | DateTime | ✅ | Fecha de creación |
| `updated_at` | DateTime | ✅ | Última actualización |

**Roles disponibles**:
- `Admin`: Acceso completo al sistema
- `Farmacia`: Gestión de productos y movimientos
- `Investigador`: Consulta de stock y reservas
- `Auditor`: Solo lectura y reportes

**Métodos importantes**:
```python
user.set_password(password)        # Establece contraseña hasheada
user.check_password(password)      # Verifica contraseña
user.is_admin()                    # ¿Es administrador?
user.can_write()                   # ¿Puede escribir?
user.can_delete()                  # ¿Puede eliminar?
```

---

### 2. Tabla `ubicaciones` (Estructura del almacén)

**Descripción**: Define la jerarquía del almacén (Habitaciones → Repisas → Baldas).

**Columnas**:

| Campo | Tipo | Obligatorio | Descripción |
|-------|------|-------------|-------------|
| `id` | Integer | ✅ | ID único (clave primaria) |
| `tipo` | Enum | ✅ | Tipo de ubicación |
| `codigo` | String(50) | ✅ | Código único (ej: H1-R2-B3) |
| `nombre` | String(100) | ✅ | Nombre descriptivo |
| `parent_id` | Integer | ❌ | ID del padre (auto-referencial) |
| `capacidad_max` | Integer | ❌ | Capacidad máxima (baldas) |
| `created_at` | DateTime | ✅ | Fecha de creación |

**Tipos de ubicación**:
- `Habitacion`: Nivel superior (ej: H1, H2)
- `Repisa`: Nivel medio (ej: H1-R1, H1-R2)
- `Balda`: Nivel inferior (ej: H1-R1-B1)

**Jerarquía**:
```
Habitación 1 (H1)
├── Repisa 1 (H1-R1)
│   ├── Balda 1 (H1-R1-B1) [Cap: 100]
│   ├── Balda 2 (H1-R1-B2) [Cap: 100]
│   └── ...
├── Repisa 2 (H1-R2)
│   └── ...
└── ...
```

**Métodos importantes**:
```python
ubicacion.get_ruta_completa()          # Ruta completa jerárquica
ubicacion.calcular_stock_actual()      # Stock en esta ubicación
ubicacion.calcular_ocupacion_porcentaje()  # % de ocupación
ubicacion.tiene_espacio_disponible(cant)   # ¿Hay espacio?
```

---

### 3. Tabla `productos` (Medicamentos)

**Descripción**: Catálogo de productos/medicamentos del almacén.

**Columnas**:

| Campo | Tipo | Obligatorio | Descripción |
|-------|------|-------------|-------------|
| `id` | Integer | ✅ | ID único (clave primaria) |
| `codigo_nacional` | String(20) | ❌ | Código Nacional CIMA |
| `ean` | String(13) | ❌ | Código de barras EAN13 (único) |
| `nombre` | String(255) | ✅ | Nombre del medicamento |
| `laboratorio` | String(100) | ❌ | Laboratorio fabricante |
| `forma_farmaceutica` | String(100) | ❌ | Forma (comprimido, jarabe...) |
| `codigo_atc` | String(20) | ❌ | Código ATC |
| `dosis` | String(100) | ❌ | Dosis (ej: 500mg) |
| `unidades_envase` | Integer | ❌ | Unidades por envase |
| `requiere_refrigeracion` | Boolean | ✅ | ¿Requiere frío? (default: False) |
| `created_at` | DateTime | ✅ | Fecha de creación |
| `updated_at` | DateTime | ✅ | Última actualización |

**Métodos importantes**:
```python
producto.get_stock_total()                 # Stock total disponible
producto.get_num_lotes_activos()          # Número de lotes activos
producto.get_lote_mas_proximo_caducidad() # Lote que caduca antes
producto.tiene_stock_disponible(cant)      # ¿Hay stock?
```

---

### 4. Tabla `lotes` (Lotes de productos)

**Descripción**: Lotes individuales con número de lote y caducidad.

**Columnas**:

| Campo | Tipo | Obligatorio | Descripción |
|-------|------|-------------|-------------|
| `id` | Integer | ✅ | ID único (clave primaria) |
| `producto_id` | Integer | ✅ | FK → productos |
| `numero_lote` | String(50) | ✅ | Número de lote |
| `fecha_caducidad` | Date | ✅ | Fecha de caducidad |
| `cantidad_inicial` | Integer | ✅ | Cantidad inicial |
| `cantidad_actual` | Integer | ✅ | Cantidad actual |
| `ubicacion_id` | Integer | ❌ | FK → ubicaciones |
| `estado` | Enum | ✅ | Estado del lote |
| `created_at` | DateTime | ✅ | Fecha de creación |

**Estados de lote**:
- `Disponible`: Lote activo y disponible
- `Bloqueado`: Bloqueado manualmente
- `Caducado`: Caducado automáticamente

**Métodos importantes**:
```python
lote.dias_hasta_caducidad()        # Días hasta caducidad
lote.verificar_caducidad()         # Actualiza estado si caducó
lote.puede_retirar(cantidad)       # ¿Se puede retirar?
lote.retirar_cantidad(cantidad)    # Retira cantidad
lote.agregar_cantidad(cantidad)    # Agrega cantidad
lote.bloquear()                    # Bloquea el lote
lote.desbloquear()                 # Desbloquea el lote
```

---

### 5. Tabla `movimientos` (Auditoría de movimientos)

**Descripción**: Registro inmutable de todos los movimientos de stock.

**Columnas**:

| Campo | Tipo | Obligatorio | Descripción |
|-------|------|-------------|-------------|
| `id` | Integer | ✅ | ID único (clave primaria) |
| `lote_id` | Integer | ✅ | FK → lotes |
| `user_id` | Integer | ✅ | FK → users (quien hizo el mov.) |
| `tipo_movimiento` | Enum | ✅ | Tipo de movimiento |
| `cantidad` | Integer | ✅ | Cantidad movida |
| `ubicacion_origen_id` | Integer | ❌ | FK → ubicaciones (origen) |
| `ubicacion_destino_id` | Integer | ❌ | FK → ubicaciones (destino) |
| `motivo` | String(100) | ❌ | Motivo del movimiento |
| `observaciones` | Text | ❌ | Observaciones adicionales |
| `timestamp` | DateTime | ✅ | Fecha/hora del movimiento |

**Tipos de movimiento**:
- `Entrada`: Nueva mercancía al almacén
- `Salida`: Dispensación de medicamento
- `Ajuste`: Corrección de inventario
- `Transferencia`: Cambio de ubicación

**Métodos importantes**:
```python
movimiento.get_descripcion_completa()  # Descripción legible
movimiento.get_impacto_en_stock()     # Impacto (+/-) en stock
```

---

### 6. Tabla `alertas` (Sistema de alertas)

**Descripción**: Alertas automáticas de caducidad y stock.

**Columnas**:

| Campo | Tipo | Obligatorio | Descripción |
|-------|------|-------------|-------------|
| `id` | Integer | ✅ | ID único (clave primaria) |
| `lote_id` | Integer | ✅ | FK → lotes |
| `tipo_alerta` | Enum | ✅ | Tipo de alerta |
| `estado` | Enum | ✅ | Estado de la alerta |
| `fecha_generacion` | DateTime | ✅ | Cuándo se generó |
| `fecha_resolucion` | DateTime | ❌ | Cuándo se resolvió |

**Tipos de alerta**:
- `Caducidad_90`: Alerta 90 días antes
- `Caducidad_30`: Alerta 30 días antes (urgente)
- `Stock_Bajo`: Alerta de stock bajo

**Estados de alerta**:
- `Pendiente`: Alerta nueva, no vista
- `Vista`: Usuario ha visto la alerta
- `Resuelta`: Alerta resuelta

**Métodos importantes**:
```python
alerta.marcar_como_vista()         # Marca como vista
alerta.marcar_como_resuelta()      # Marca como resuelta
alerta.get_prioridad()             # Prioridad (1-3)
alerta.get_color_prioridad()       # Color para UI
alerta.get_descripcion_completa()  # Descripción legible
```

---

## 🔑 Códigos y Convenciones

### Códigos de Ubicación

El sistema usa un formato jerárquico para identificar ubicaciones:

**Formato**: `H{num}-R{num}-B{num}`

**Ejemplos**:
- `H1` = Habitación 1
- `H1-R2` = Habitación 1, Repisa 2
- `H1-R2-B3` = Habitación 1, Repisa 2, Balda 3

**Reglas**:
- Todos los códigos en MAYÚSCULAS
- Separador: guión (`-`)
- Prefijos fijos: H (Habitación), R (Repisa), B (Balda)

### Código de Barras EAN13

**Formato**: 13 dígitos numéricos

**Ejemplo**: `8470006469804`

**Validación**:
- Exactamente 13 dígitos
- Solo números (0-9)
- Dígito de control válido (algoritmo EAN13)

**Uso en código**:
```python
from src.utils.validators import validar_ean13

es_valido, mensaje = validar_ean13("8470006469804")
if es_valido:
    print("EAN válido")
else:
    print(f"Error: {mensaje}")
```

### Número de Lote

**Formato**: Alfanumérico, 3-50 caracteres

**Ejemplos válidos**:
- `ABC123`
- `2024-01-001`
- `LOTE-456-XYZ`

**Reglas**:
- Mínimo 3 caracteres
- Máximo 50 caracteres
- Permitido: letras, números, espacios, guiones

---

## 🎯 Datos Iniciales

### Usuario Administrador

Al inicializar la base de datos, se crea automáticamente:

```
Usuario: admin
Contraseña: admin123
Rol: Admin
Nombre: Administrador del Sistema
Email: admin@farmakit.local
Estado: Activo
```

⚠️ **IMPORTANTE**: Cambiar la contraseña en el primer login.

### Estructura del Almacén

Configuración inicial (desde `constants.py`):

```python
ALMACEN_CONFIG = {
    "num_habitaciones": 2,
    "repisas_por_habitacion": 4,
    "baldas_por_repisa": 5,
    "capacidad_default_balda": 100  # Unidades
}
```

**Total creado**:
- 2 Habitaciones (H1, H2)
- 8 Repisas (4 por habitación)
- 40 Baldas (5 por repisa)

**Capacidad total**: 4,000 unidades (40 baldas × 100)

**Ejemplo de estructura**:
```
H1 (Habitación 1)
├── H1-R1 (Repisa 1)
│   ├── H1-R1-B1 [Cap: 100]
│   ├── H1-R1-B2 [Cap: 100]
│   ├── H1-R1-B3 [Cap: 100]
│   ├── H1-R1-B4 [Cap: 100]
│   └── H1-R1-B5 [Cap: 100]
├── H1-R2 (Repisa 2)
│   └── ... (5 baldas)
├── H1-R3 (Repisa 3)
│   └── ... (5 baldas)
└── H1-R4 (Repisa 4)
    └── ... (5 baldas)

H2 (Habitación 2)
└── ... (igual que H1)
```

---

## 💻 Uso de la Base de Datos

### Inicializar la Base de Datos

**Método 1: Desde el menú principal**

```bash
python main.py
# Seleccionar opción 1: Inicializar base de datos
```

**Método 2: Script directo**

```bash
python src/database/init_db.py
```

**Qué hace**:
1. Crea el archivo `data/farmakit.db`
2. Crea todas las tablas
3. Inserta usuario admin
4. Crea estructura del almacén (2 hab, 8 rep, 40 baldas)

**Salida esperada**:
```
======================================================================
FARMAKIT - INICIALIZACIÓN DE BASE DE DATOS
======================================================================

📁 Creando nueva base de datos en: D:\...\data\farmakit.db

🗄️  Creando tablas...
✅ Tablas creadas correctamente

📝 Creando usuario administrador...
   ✅ Usuario administrador creado:
      - Username: admin
      - Password: admin123
      - Role: Admin

🏢 Creando estructura del almacén...
   ✅ Estructura del almacén creada:
      - Total ubicaciones creadas: 50
      - Habitaciones: 2
      - Repisas: 8
      - Baldas: 40

======================================================================
✅ INICIALIZACIÓN COMPLETADA CON ÉXITO
======================================================================
```

### Verificar el Sistema

```bash
python main.py
# Seleccionar opción 3: Verificar estado del sistema
```

**Muestra**:
- Estado de la base de datos
- Tamaño del archivo
- Número de registros en cada tabla
- Información del usuario admin
- Estado de las dependencias

---

## 📝 Ejemplos de Código

### Ejemplo 1: Crear un usuario

```python
from src.database.connection import DatabaseSession
from src.models import User
from src.utils.constants import UserRole

with DatabaseSession() as db:
    # Crear usuario
    nuevo_usuario = User(
        username="juan.perez",
        full_name="Juan Pérez García",
        role=UserRole.FARMACIA,
        email="juan.perez@hospital.es",
        is_active=True
    )
    nuevo_usuario.set_password("mipassword123")
    
    db.add(nuevo_usuario)
    db.commit()
    
    print(f"Usuario creado: {nuevo_usuario.username}")
```

### Ejemplo 2: Buscar ubicaciones disponibles

```python
from src.database.connection import DatabaseSession
from src.models import Ubicacion
from src.utils.constants import TipoUbicacion

with DatabaseSession() as db:
    # Buscar todas las baldas
    baldas = db.query(Ubicacion).filter(
        Ubicacion.tipo == TipoUbicacion.BALDA
    ).all()
    
    # Filtrar las que tienen espacio
    baldas_disponibles = [
        b for b in baldas 
        if b.tiene_espacio_disponible(50)
    ]
    
    print(f"Baldas con espacio para 50 unidades:")
    for balda in baldas_disponibles:
        ocupacion = balda.calcular_ocupacion_porcentaje()
        print(f"  {balda.codigo}: {ocupacion:.1f}% ocupado")
```

### Ejemplo 3: Registrar un producto

```python
from src.database.connection import DatabaseSession
from src.models import Producto

with DatabaseSession() as db:
    # Crear producto
    producto = Producto(
        codigo_nacional="CN123456",
        ean="8470006469804",
        nombre="Paracetamol",
        laboratorio="Laboratorios XYZ",
        forma_farmaceutica="Comprimido",
        dosis="500mg",
        unidades_envase=20,
        requiere_refrigeracion=False
    )
    
    db.add(producto)
    db.commit()
    
    print(f"Producto creado: {producto.nombre}")
```

### Ejemplo 4: Crear un lote

```python
from src.database.connection import DatabaseSession
from src.models import Lote, Producto, Ubicacion
from src.utils.constants import EstadoLote
from datetime import date, timedelta

with DatabaseSession() as db:
    # Buscar producto
    producto = db.query(Producto).filter(
        Producto.nombre == "Paracetamol"
    ).first()
    
    # Buscar ubicación
    ubicacion = db.query(Ubicacion).filter(
        Ubicacion.codigo == "H1-R1-B1"
    ).first()
    
    # Crear lote
    lote = Lote(
        producto_id=producto.id,
        numero_lote="LOTE-2025-001",
        fecha_caducidad=date.today() + timedelta(days=365),
        cantidad_inicial=100,
        cantidad_actual=100,
        ubicacion_id=ubicacion.id,
        estado=EstadoLote.DISPONIBLE
    )
    
    db.add(lote)
    db.commit()
    
    print(f"Lote creado: {lote.numero_lote}")
    print(f"Ubicación: {ubicacion.codigo}")
    print(f"Días hasta caducidad: {lote.dias_hasta_caducidad()}")
```

### Ejemplo 5: Registrar un movimiento

```python
from src.database.connection import DatabaseSession
from src.models import Movimiento, Lote, User, Ubicacion
from src.utils.constants import TipoMovimiento

with DatabaseSession() as db:
    # Buscar lote, usuario y ubicación
    lote = db.query(Lote).filter(
        Lote.numero_lote == "LOTE-2025-001"
    ).first()
    
    usuario = db.query(User).filter(
        User.username == "admin"
    ).first()
    
    ubicacion_destino = db.query(Ubicacion).filter(
        Ubicacion.codigo == "H1-R2-B1"
    ).first()
    
    # Registrar movimiento de transferencia
    movimiento = Movimiento(
        lote_id=lote.id,
        user_id=usuario.id,
        tipo_movimiento=TipoMovimiento.TRANSFERENCIA,
        cantidad=50,
        ubicacion_origen_id=lote.ubicacion_id,
        ubicacion_destino_id=ubicacion_destino.id,
        motivo="Reorganización del almacén",
        observaciones="Traslado rutinario"
    )
    
    # Actualizar lote
    lote.ubicacion_id = ubicacion_destino.id
    
    db.add(movimiento)
    db.commit()
    
    print(f"Movimiento registrado: {movimiento.get_descripcion_completa()}")
```

### Ejemplo 6: Verificar contraseña

```python
from src.database.connection import DatabaseSession
from src.models import User

with DatabaseSession() as db:
    # Buscar usuario
    usuario = db.query(User).filter(
        User.username == "admin"
    ).first()
    
    # Verificar contraseña
    password_correcta = "admin123"
    password_incorrecta = "wrongpassword"
    
    if usuario.check_password(password_correcta):
        print("✅ Contraseña correcta")
    
    if not usuario.check_password(password_incorrecta):
        print("❌ Contraseña incorrecta")
```

---

## ❓ Preguntas Frecuentes

### ¿Dónde se guarda la base de datos?

La base de datos SQLite se guarda en:
```
D:\DOCUMENTOS\EN_DESARROLLO\ANGEL\Farmakit\data\farmakit.db
```

Es un archivo único que contiene toda la información.

### ¿Cómo cambio la capacidad de las baldas?

Puedes modificarla en dos lugares:

**1. Para futuras baldas** (en `src/utils/constants.py`):
```python
ALMACEN_CONFIG = {
    "capacidad_default_balda": 150  # Cambiar de 100 a 150
}
```

**2. Para baldas existentes** (en código):
```python
from src.database.connection import DatabaseSession
from src.models import Ubicacion

with DatabaseSession() as db:
    balda = db.query(Ubicacion).filter(
        Ubicacion.codigo == "H1-R1-B1"
    ).first()
    
    balda.capacidad_max = 150
    db.commit()
```

### ¿Cómo agrego más habitaciones?

**Opción 1: Modificar configuración inicial**

Edita `src/utils/constants.py` ANTES de inicializar la BD:
```python
ALMACEN_CONFIG = {
    "num_habitaciones": 3,  # Cambiar de 2 a 3
    "repisas_por_habitacion": 4,
    "baldas_por_repisa": 5,
}
```

**Opción 2: Agregar manualmente después**

```python
from src.database.connection import DatabaseSession
from src.models import Ubicacion
from src.utils.constants import TipoUbicacion

with DatabaseSession() as db:
    # Crear nueva habitación
    nueva_hab = Ubicacion(
        tipo=TipoUbicacion.HABITACION,
        codigo="H3",
        nombre="Habitación 3",
        parent_id=None
    )
    db.add(nueva_hab)
    db.flush()  # Para obtener el ID
    
    # Crear repisas y baldas...
    # (similar al script init_db.py)
    
    db.commit()
```

### ¿Cómo reinicio la base de datos?

**Método 1: Desde main.py**
```bash
python main.py
# Opción 1: Inicializar base de datos
# Confirmar que sí cuando pregunte si reiniciar
```

**Método 2: Borrar y crear de nuevo**
```bash
# 1. Borrar archivo
del data\farmakit.db

# 2. Volver a inicializar
python src/database/init_db.py
```

⚠️ **ADVERTENCIA**: Se perderán todos los datos.

### ¿Cómo cambio la contraseña del admin?

```python
from src.database.connection import DatabaseSession
from src.models import User

with DatabaseSession() as db:
    admin = db.query(User).filter(
        User.username == "admin"
    ).first()
    
    admin.set_password("nueva_contraseña_segura")
    db.commit()
    
    print("Contraseña actualizada")
```

### ¿Puedo usar PostgreSQL en lugar de SQLite?

Sí, pero requiere modificar `src/database/connection.py`:

```python
# Cambiar esta línea:
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# Por:
DATABASE_URL = "postgresql://usuario:password@localhost/farmakit"

# Y también cambiar:
connect_args={"check_same_thread": False}  # Eliminar esta línea
```

### ¿Las contraseñas se guardan en texto plano?

**NO**. Las contraseñas se hashean con **bcrypt** antes de guardarse.

Ejemplo:
```
Contraseña original: "admin123"
Hash guardado: "$2b$12$KIXeH.z..."  (60 caracteres)
```

Es imposible recuperar la contraseña original desde el hash.

### ¿Cómo sé qué versión de la BD tengo?

Por ahora, la base de datos no tiene versionado automático. 

En futuras fases se implementará con **Alembic** (migraciones).

---

## 🎓 Conceptos Clave

### ORM (Object-Relational Mapping)

Permite trabajar con la base de datos usando objetos Python en lugar de SQL.

**Sin ORM (SQL directo)**:
```python
cursor.execute("SELECT * FROM users WHERE username = ?", ("admin",))
```

**Con ORM (SQLAlchemy)**:
```python
user = db.query(User).filter(User.username == "admin").first()
```

### Sesiones de Base de Datos

Una sesión es una "conversación" con la base de datos.

**Patrón recomendado**:
```python
with DatabaseSession() as db:
    # Trabajar con db
    # Automáticamente hace commit al salir
    # O rollback si hay error
```

### Relaciones entre tablas

- **One-to-Many** (Uno a muchos): Un producto tiene muchos lotes
- **Many-to-One** (Muchos a uno): Muchos lotes pertenecen a un producto
- **Self-referential** (Auto-referencial): Una ubicación puede tener ubicaciones hijas

### Enumeraciones (Enums)

Limitan los valores posibles de un campo.

**Ejemplo**:
```python
class UserRole(str, Enum):
    ADMIN = "Admin"
    FARMACIA = "Farmacia"
```

Solo se puede asignar uno de estos valores, no cualquier string.

---

## 📚 Referencias

### Archivos importantes

- `src/utils/constants.py`: Todas las constantes y enums
- `src/utils/validators.py`: Validadores de datos
- `src/database/connection.py`: Configuración de BD
- `src/database/init_db.py`: Script de inicialización
- `Documentos/PLAN_DESARROLLO.md`: Plan completo del proyecto

### Documentación oficial

- [SQLAlchemy 2.0](https://docs.sqlalchemy.org/en/20/)
- [SQLite](https://www.sqlite.org/docs.html)
- [bcrypt](https://pypi.org/project/bcrypt/)

---

## ✅ Resumen de la Fase 1

**Completado**:
- ✅ 6 modelos de base de datos
- ✅ Sistema de validación robusto
- ✅ Constantes y enumeraciones
- ✅ Script de inicialización automática
- ✅ Usuario admin por defecto
- ✅ Estructura de almacén (2 hab, 8 rep, 40 baldas)
- ✅ Documentación completa

**Próximos pasos (Fase 2)**:
- ⏳ Sistema de autenticación (login/logout)
- ⏳ Controladores de lógica de negocio
- ⏳ Gestión de sesión de usuario

---

**Documentación actualizada**: Enero 2025  
**Versión del sistema**: 1.0.0-beta  
**Fase actual**: Fase 1 completada ✅
