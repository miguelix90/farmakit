"""
Decoradores para control de permisos

Facilitan la verificación de autenticación y roles en funciones
"""

from functools import wraps
from typing import Callable, Any

from ..controllers.session_manager import session_manager
from ..utils.constants import UserRole


def require_login(func: Callable) -> Callable:
    """
    Decorador que requiere que el usuario esté autenticado
    
    Uso:
        @require_login
        def mi_funcion():
            pass
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        if not session_manager.is_authenticated():
            raise PermissionError("Debe iniciar sesión para acceder a esta función")
        return func(*args, **kwargs)
    return wrapper


def require_admin(func: Callable) -> Callable:
    """
    Decorador que requiere rol de administrador
    
    Uso:
        @require_admin
        def mi_funcion():
            pass
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        if not session_manager.is_authenticated():
            raise PermissionError("Debe iniciar sesión")
        
        if not session_manager.is_admin():
            raise PermissionError("Permiso denegado. Se requiere rol de Administrador")
        
        return func(*args, **kwargs)
    return wrapper


def require_farmacia(func: Callable) -> Callable:
    """
    Decorador que requiere rol de Farmacia
    
    Uso:
        @require_farmacia
        def mi_funcion():
            pass
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        if not session_manager.is_authenticated():
            raise PermissionError("Debe iniciar sesión")
        
        if not session_manager.is_farmacia():
            raise PermissionError("Permiso denegado. Se requiere rol de Farmacia")
        
        return func(*args, **kwargs)
    return wrapper


def require_role(role: UserRole) -> Callable:
    """
    Decorador parametrizado que requiere un rol específico
    
    Uso:
        @require_role(UserRole.ADMIN)
        def mi_funcion():
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            if not session_manager.is_authenticated():
                raise PermissionError("Debe iniciar sesión")
            
            if not session_manager.has_role(role.value):
                raise PermissionError(f"Permiso denegado. Se requiere rol: {role.value}")
            
            return func(*args, **kwargs)
        return wrapper
    return decorator


def require_write_permission(func: Callable) -> Callable:
    """
    Decorador que requiere permisos de escritura
    (Admin o Farmacia)
    
    Uso:
        @require_write_permission
        def mi_funcion():
            pass
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        if not session_manager.is_authenticated():
            raise PermissionError("Debe iniciar sesión")
        
        if not session_manager.can_write():
            raise PermissionError("Permiso denegado. No tiene permisos de escritura")
        
        return func(*args, **kwargs)
    return wrapper


def require_delete_permission(func: Callable) -> Callable:
    """
    Decorador que requiere permisos de eliminación
    (Solo Admin)
    
    Uso:
        @require_delete_permission
        def mi_funcion():
            pass
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        if not session_manager.is_authenticated():
            raise PermissionError("Debe iniciar sesión")
        
        if not session_manager.can_delete():
            raise PermissionError("Permiso denegado. No tiene permisos de eliminación")
        
        return func(*args, **kwargs)
    return wrapper


# ============================================================================
# EJEMPLOS DE USO
# ============================================================================

"""
Ejemplo 1: Función que requiere login
-----------------------------------------

@require_login
def ver_inventario():
    print("Mostrando inventario...")
    # Solo usuarios autenticados pueden ver el inventario


Ejemplo 2: Función que requiere ser Admin
-----------------------------------------

@require_admin
def crear_usuario(username, password):
    print(f"Creando usuario {username}...")
    # Solo administradores pueden crear usuarios


Ejemplo 3: Función que requiere permisos de escritura
-----------------------------------------

@require_write_permission
def registrar_movimiento(producto, cantidad):
    print(f"Registrando movimiento de {cantidad} unidades...")
    # Admin y Farmacia pueden registrar movimientos


Ejemplo 4: Función que requiere rol específico
-----------------------------------------

@require_role(UserRole.AUDITOR)
def generar_reporte_auditoria():
    print("Generando reporte de auditoría...")
    # Solo auditores pueden generar reportes de auditoría


Ejemplo 5: Múltiples decoradores
-----------------------------------------

@require_login
@require_admin
def eliminar_usuario(user_id):
    print(f"Eliminando usuario {user_id}...")
    # Requiere estar autenticado Y ser admin


Ejemplo 6: Manejo de excepciones
-----------------------------------------

try:
    @require_admin
    def funcion_admin():
        pass
    
    funcion_admin()
except PermissionError as e:
    print(f"Error: {e}")
    # Maneja el error de permisos
"""
