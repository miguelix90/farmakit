# 📚 FARMAKIT - Documentación de Autenticación (Fase 2)

**Sistema de Gestión de Almacén Farmacéutico**  
Hospital Ramon y Cajal  
Versión: 1.0.0-beta  
Fecha: Enero 2025

---

## 📋 Índice

1. [Introducción](#introducción)
2. [Componentes Desarrollados](#componentes-desarrollados)
3. [Sistema de Autenticación](#sistema-de-autenticación)
4. [Gestión de Sesión](#gestión-de-sesión)
5. [Gestión de Usuarios](#gestión-de-usuarios)
6. [Control de Permisos](#control-de-permisos)
7. [Interfaz Gráfica de Login](#interfaz-gráfica-de-login)
8. [Uso de la Aplicación](#uso-de-la-aplicación)
9. [Ejemplos de Código](#ejemplos-de-código)
10. [Preguntas Frecuentes](#preguntas-frecuentes)

---

## 🎯 Introducción

### ¿Qué es la Fase 2?

La Fase 2 del proyecto Farmakit implementa el **sistema de autenticación y gestión de usuarios**. En esta fase se ha desarrollado:

- ✅ **Login con usuario y contraseña**
- ✅ **Gestión de sesión global** (SessionManager)
- ✅ **CRUD completo de usuarios** (UserController)
- ✅ **Control de permisos** por rol
- ✅ **Decoradores de autorización**
- ✅ **Interfaz gráfica de login** (PySide6)
- ✅ **Estilos modernos** con QSS

### Tecnologías utilizadas

| Tecnología | Versión | Uso |
|------------|---------|-----|
| **PySide6** | 6.6+ | Framework GUI |
| **bcrypt** | 4.1+ | Hash de contraseñas |
| **Python** | 3.12.3 | Lenguaje de programación |

---

## 🗂️ Componentes Desarrollados

### Archivos creados en la Fase 2

```
src/
├── controllers/
│   ├── __init__.py                 # ✅ Actualizado
│   ├── session_manager.py          # ✅ NUEVO - Gestor de sesión
│   ├── auth_controller.py          # ✅ NUEVO - Autenticación
│   └── user_controller.py          # ✅ NUEVO - CRUD de usuarios
│
├── utils/
│   └── decorators.py               # ✅ NUEVO - Decoradores de permisos
│
└── views/
    ├── __init__.py                 # ✅ Actualizado
    ├── base_window.py              # ✅ NUEVO - Clase base para ventanas
    └── login_window.py             # ✅ NUEVO - Ventana de login

resources/
└── styles/
    └── main.qss                    # ✅ NUEVO - Estilos de la interfaz

main.py                             # ✅ Actualizado - Integración completa
```

---

## 🔐 Sistema de Autenticación

### AuthController

El `AuthController` gestiona todo lo relacionado con autenticación.

**Métodos principales**:

#### 1. Login

```python
from src.controllers import AuthController

# Intentar login
success, message, user = AuthController.login("admin", "admin123")

if success:
    print(f"✅ {message}")
    print(f"Usuario: {user.username}")
    print(f"Rol: {user.role.value}")
else:
    print(f"❌ {message}")
```

**Parámetros**:
- `username` (str): Nombre de usuario
- `password` (str): Contraseña

**Retorna**:
- Tupla `(success, message, user)`
  - `success` (bool): True si login exitoso
  - `message` (str): Mensaje descriptivo
  - `user` (User | None): Objeto User si exitoso

**Validaciones**:
- ✅ Usuario existe
- ✅ Contraseña correcta
- ✅ Usuario está activo

#### 2. Logout

```python
success, message = AuthController.logout()
print(message)
```

**Retorna**:
- Tupla `(success, message)`

#### 3. Cambiar contraseña

```python
# Cambiar contraseña del usuario actual
success, message = AuthController.change_password(
    old_password="admin123",
    new_password="nueva_contraseña_segura",
    confirm_password="nueva_contraseña_segura"
)

if success:
    print(f"✅ {message}")
else:
    print(f"❌ {message}")
```

**Parámetros**:
- `old_password` (str): Contraseña actual
- `new_password` (str): Nueva contraseña
- `confirm_password` (str): Confirmación
- `user_id` (int | None): ID del usuario (None = actual)

#### 4. Resetear contraseña (solo Admin)

```python
# Admin resetea contraseña de otro usuario
success, message = AuthController.reset_password(
    user_id=2,
    new_password="temporal123"
)
```

**Requiere**: Rol de Admin

#### 5. Verificar permisos

```python
# Verificar si tiene un rol específico
has_perm, msg = AuthController.verify_permissions(required_role="Admin")

# Verificar permisos de escritura
has_perm, msg = AuthController.verify_permissions(can_write=True)

# Verificar permisos de eliminación
has_perm, msg = AuthController.verify_permissions(can_delete=True)
```

---

## 🔄 Gestión de Sesión

### SessionManager (Singleton)

El `SessionManager` mantiene información del usuario autenticado de forma global.

**Importación**:
```python
from src.controllers import session_manager
```

### Métodos del SessionManager

#### Gestión de usuario

```python
# Obtener usuario actual
user = session_manager.get_current_user()

# Verificar si hay sesión
if session_manager.is_authenticated():
    print("Usuario autenticado")

# Obtener información básica
user_id = session_manager.get_user_id()
username = session_manager.get_username()
full_name = session_manager.get_full_name()
role = session_manager.get_role()
```

#### Verificación de permisos

```python
# Verificar rol
if session_manager.is_admin():
    print("Es administrador")

if session_manager.is_farmacia():
    print("Es farmacia")

if session_manager.is_investigador():
    print("Es investigador")

if session_manager.is_auditor():
    print("Es auditor")

# Verificar permisos
if session_manager.can_write():
    print("Puede escribir/modificar")

if session_manager.can_delete():
    print("Puede eliminar")

# Verificar rol específico
if session_manager.has_role("Admin"):
    print("Tiene rol Admin")
```

#### Información de sesión

```python
# Timestamp del login
login_time = session_manager.get_login_timestamp()

# Duración de la sesión en segundos
duration = session_manager.get_session_duration()
print(f"Sesión activa: {duration} segundos")
```

---

## 👥 Gestión de Usuarios

### UserController

El `UserController` gestiona operaciones CRUD de usuarios.

**Importación**:
```python
from src.controllers import UserController
from src.utils.constants import UserRole
```

### Métodos del UserController

#### 1. Crear usuario

```python
success, message, user = UserController.create_user(
    username="juan.perez",
    password="password123",
    full_name="Juan Pérez García",
    role=UserRole.FARMACIA,
    email="juan@hospital.es"
)

if success:
    print(f"✅ {message}")
    print(f"ID: {user.id}")
else:
    print(f"❌ {message}")
```

**Requiere**: Rol de Admin

**Validaciones**:
- ✅ Username único
- ✅ Username válido (3-50 caracteres)
- ✅ Password válido (mínimo 6 caracteres)
- ✅ Email válido (si se proporciona)

#### 2. Listar todos los usuarios

```python
success, message, users = UserController.get_all_users()

for user in users:
    print(f"{user.username} - {user.full_name} ({user.role.value})")
```

#### 3. Buscar usuario por ID

```python
success, message, user = UserController.get_user_by_id(user_id=1)

if success:
    print(f"Usuario: {user.username}")
else:
    print(f"❌ {message}")
```

#### 4. Buscar usuario por username

```python
success, message, user = UserController.get_user_by_username("admin")

if success:
    print(f"Usuario: {user.full_name}")
```

#### 5. Actualizar usuario

```python
success, message = UserController.update_user(
    user_id=2,
    full_name="Juan Pérez García (Actualizado)",
    email="juan.perez@hospital.es",
    role=UserRole.ADMIN
)

if success:
    print(f"✅ {message}")
```

**Requiere**: Rol de Admin

#### 6. Eliminar usuario

```python
success, message = UserController.delete_user(user_id=2)

if success:
    print(f"✅ {message}")
```

**Requiere**: Rol de Admin  
**Restricción**: No puede eliminar su propia cuenta

#### 7. Activar/Desactivar usuario

```python
success, message = UserController.toggle_user_status(user_id=2)

if success:
    print(f"✅ {message}")
```

**Requiere**: Rol de Admin  
**Restricción**: No puede desactivar su propia cuenta

#### 8. Filtrar por rol

```python
success, message, users = UserController.get_users_by_role(UserRole.FARMACIA)

print(f"Usuarios con rol Farmacia: {len(users)}")
```

#### 9. Listar solo usuarios activos

```python
success, message, users = UserController.get_active_users()

print(f"Usuarios activos: {len(users)}")
```

---

## 🔒 Control de Permisos

### Decoradores de permisos

Los decoradores facilitan la verificación de permisos en funciones.

**Importación**:
```python
from src.utils.decorators import (
    require_login,
    require_admin,
    require_farmacia,
    require_role,
    require_write_permission,
    require_delete_permission
)
```

### Uso de decoradores

#### 1. Requiere login

```python
@require_login
def ver_inventario():
    print("Mostrando inventario...")
    # Solo usuarios autenticados

# Uso
try:
    ver_inventario()
except PermissionError as e:
    print(f"Error: {e}")
```

#### 2. Requiere ser Admin

```python
@require_admin
def crear_usuario():
    print("Creando usuario...")
    # Solo administradores

# Uso
try:
    crear_usuario()
except PermissionError as e:
    print(f"Error: {e}")
```

#### 3. Requiere rol específico

```python
from src.utils.constants import UserRole

@require_role(UserRole.AUDITOR)
def generar_reporte():
    print("Generando reporte...")
    # Solo auditores

# Uso
try:
    generar_reporte()
except PermissionError as e:
    print(f"Error: {e}")
```

#### 4. Requiere permisos de escritura

```python
@require_write_permission
def registrar_movimiento():
    print("Registrando movimiento...")
    # Admin o Farmacia pueden escribir

# Uso
try:
    registrar_movimiento()
except PermissionError as e:
    print(f"Error: {e}")
```

#### 5. Requiere permisos de eliminación

```python
@require_delete_permission
def eliminar_producto():
    print("Eliminando producto...")
    # Solo Admin puede eliminar

# Uso
try:
    eliminar_producto()
except PermissionError as e:
    print(f"Error: {e}")
```

#### 6. Múltiples decoradores

```python
@require_login
@require_admin
def funcion_critica():
    print("Función crítica...")
    # Requiere estar autenticado Y ser admin

# Uso
try:
    funcion_critica()
except PermissionError as e:
    print(f"Error: {e}")
```

---

## 🖥️ Interfaz Gráfica de Login

### LoginWindow

La ventana de login proporciona una interfaz moderna para autenticación.

**Características**:
- ✅ Diseño moderno y limpio
- ✅ Validación en tiempo real
- ✅ Mensajes de error amigables
- ✅ Opción "Recordar usuario"
- ✅ Tecla Enter para login
- ✅ Tecla Escape para salir

### Elementos de la interfaz

#### Campos:
- **Usuario**: Campo de texto para username
- **Contraseña**: Campo de texto oculto
- **Recordar usuario**: Checkbox para guardar último usuario

#### Botones:
- **Iniciar Sesión**: Ejecuta el login

### Señales (Signals)

```python
# La ventana emite una señal cuando el login es exitoso
login_window.login_successful.connect(callback)

def callback(user):
    print(f"Login exitoso: {user.username}")
```

### Funcionalidad "Recordar usuario"

Si se marca el checkbox, el último usuario se guarda en:
```
data/.last_user
```

Al abrir la ventana nuevamente, se pre-rellena el campo de usuario.

---

## 🚀 Uso de la Aplicación

### Modo 1: Menú de consola

```bash
python main.py
```

**Opciones**:
1. Inicializar base de datos
2. Ejecutar aplicación con interfaz gráfica ⭐
3. Verificar estado del sistema
4. Salir

### Modo 2: Directo a GUI

```bash
python main.py --gui
```

Abre directamente la ventana de login.

### Flujo de uso

```
1. Ejecutar: python main.py
2. Seleccionar opción 2
3. Aparece ventana de login
4. Ingresar: admin / admin123
5. Clic en "Iniciar Sesión"
6. Se abre ventana principal (placeholder)
7. Clic en "Cerrar Sesión"
```

### Credenciales por defecto

```
Usuario: admin
Contraseña: admin123
```

⚠️ **IMPORTANTE**: Cambiar la contraseña en primer uso.

---

## 📝 Ejemplos de Código

### Ejemplo 1: Login programático

```python
from src.controllers import AuthController

# Intentar login
success, message, user = AuthController.login("admin", "admin123")

if success:
    print(f"✅ Login exitoso")
    print(f"Usuario: {user.username}")
    print(f"Nombre: {user.full_name}")
    print(f"Rol: {user.role.value}")
else:
    print(f"❌ Error: {message}")
```

### Ejemplo 2: Verificar sesión actual

```python
from src.controllers import session_manager

if session_manager.is_authenticated():
    print(f"Usuario actual: {session_manager.get_username()}")
    print(f"Rol: {session_manager.get_role()}")
    print(f"Duración: {session_manager.get_session_duration()}s")
else:
    print("No hay sesión activa")
```

### Ejemplo 3: Crear un nuevo usuario

```python
from src.controllers import UserController, AuthController
from src.utils.constants import UserRole

# Primero hacer login como admin
success, _, _ = AuthController.login("admin", "admin123")

if success:
    # Crear usuario
    success, message, user = UserController.create_user(
        username="maria.garcia",
        password="password123",
        full_name="María García López",
        role=UserRole.FARMACIA,
        email="maria@hospital.es"
    )
    
    if success:
        print(f"✅ Usuario creado: {user.username}")
    else:
        print(f"❌ Error: {message}")
```

### Ejemplo 4: Cambiar contraseña

```python
from src.controllers import AuthController

# Login
AuthController.login("admin", "admin123")

# Cambiar contraseña
success, message = AuthController.change_password(
    old_password="admin123",
    new_password="nueva_password_segura",
    confirm_password="nueva_password_segura"
)

if success:
    print(f"✅ {message}")
else:
    print(f"❌ {message}")
```

### Ejemplo 5: Listar usuarios

```python
from src.controllers import UserController

# Obtener todos los usuarios
success, message, users = UserController.get_all_users()

print(f"\n{'Username':<15} {'Nombre Completo':<30} {'Rol':<15} {'Activo':<10}")
print("-" * 70)

for user in users:
    activo = "✅" if user.is_active else "❌"
    print(f"{user.username:<15} {user.full_name:<30} {user.role.value:<15} {activo:<10}")
```

### Ejemplo 6: Uso de decoradores

```python
from src.utils.decorators import require_admin, require_write_permission
from src.controllers import AuthController

# Login
AuthController.login("admin", "admin123")

@require_admin
def funcion_admin():
    print("Solo admins pueden ejecutar esto")

@require_write_permission
def funcion_escritura():
    print("Admin y Farmacia pueden ejecutar esto")

# Ejecutar funciones
try:
    funcion_admin()  # ✅ Funciona (es admin)
    funcion_escritura()  # ✅ Funciona (puede escribir)
except PermissionError as e:
    print(f"Error: {e}")
```

---

## ❓ Preguntas Frecuentes

### ¿Cómo ejecuto la aplicación con interfaz gráfica?

```bash
# Método 1: Desde el menú
python main.py
# Seleccionar opción 2

# Método 2: Directo
python main.py --gui
```

### ¿Cuáles son las credenciales por defecto?

```
Usuario: admin
Contraseña: admin123
```

### ¿Cómo cambio la contraseña del admin?

**Opción 1: Programáticamente**
```python
from src.controllers import AuthController

# Login
AuthController.login("admin", "admin123")

# Cambiar contraseña
AuthController.change_password(
    old_password="admin123",
    new_password="nueva_password",
    confirm_password="nueva_password"
)
```

**Opción 2: Desde la base de datos**
```python
from src.database.connection import DatabaseSession
from src.models import User

with DatabaseSession() as db:
    admin = db.query(User).filter(User.username == "admin").first()
    admin.set_password("nueva_password")
    db.commit()
```

### ¿Cómo creo un nuevo usuario?

Debes estar autenticado como Admin:

```python
from src.controllers import UserController, AuthController
from src.utils.constants import UserRole

# Login como admin
AuthController.login("admin", "admin123")

# Crear usuario
UserController.create_user(
    username="nuevo_usuario",
    password="password123",
    full_name="Nombre Completo",
    role=UserRole.FARMACIA
)
```

### ¿Qué permisos tiene cada rol?

| Rol | Login | Ver | Escribir | Eliminar |
|-----|-------|-----|----------|----------|
| **Admin** | ✅ | ✅ | ✅ | ✅ |
| **Farmacia** | ✅ | ✅ | ✅ | ❌ |
| **Investigador** | ✅ | ✅ | ❌ | ❌ |
| **Auditor** | ✅ | ✅ | ❌ | ❌ |

### ¿Dónde se guardan los estilos de la interfaz?

En el archivo:
```
resources/styles/main.qss
```

Puedes modificarlo para cambiar colores, fuentes, etc.

### ¿Cómo personalizo la ventana de login?

Edita el archivo:
```
src/views/login_window.py
```

Y el archivo de estilos:
```
resources/styles/main.qss
```

### ¿La contraseña se guarda en texto plano?

**NO**. Las contraseñas se hashean con **bcrypt** antes de guardarse en la base de datos. Es imposible recuperar la contraseña original.

### ¿Puedo tener múltiples sesiones simultáneas?

No. El `SessionManager` es un Singleton, por lo que solo hay una sesión activa a la vez por instancia de la aplicación.

### ¿Cómo cierro la sesión?

```python
from src.controllers import AuthController

success, message = AuthController.logout()
```

### ¿Puedo desactivar un usuario sin eliminarlo?

Sí:

```python
from src.controllers import UserController

# Cambiar estado (activo <-> inactivo)
UserController.toggle_user_status(user_id=2)
```

Los usuarios desactivados no pueden hacer login.

---

## ✅ Resumen de la Fase 2

**Completado**:
- ✅ Sistema de autenticación (login/logout)
- ✅ Gestión de sesión global (SessionManager)
- ✅ CRUD completo de usuarios (UserController)
- ✅ Control de permisos por rol
- ✅ Decoradores de autorización
- ✅ Interfaz gráfica de login (PySide6)
- ✅ Estilos modernos con QSS
- ✅ Documentación completa

**Próximos pasos (Fase 3)**:
- ⏳ Ventana principal con menú
- ⏳ Dashboard con información clave
- ⏳ Navegación entre módulos
- ⏳ Barra de herramientas
- ⏳ Panel de estado

---

**Documentación actualizada**: Enero 2025  
**Versión del sistema**: 1.0.0-beta  
**Fase actual**: Fase 2 completada ✅
