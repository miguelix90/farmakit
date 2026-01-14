"""
Auth Controller - Controlador de Autenticación

Gestiona el login, logout y validación de credenciales
"""

from typing import Tuple, Optional
from sqlalchemy.orm import Session

from ..models import User
from ..database.connection import DatabaseSession
from .session_manager import session_manager
from ..utils.validators import validar_username, validar_password


class AuthController:
    """
    Controlador de Autenticación
    
    Gestiona:
    - Login con usuario y contraseña
    - Logout
    - Validación de credenciales
    - Actualización de sesión
    """
    
    @staticmethod
    def login(username: str, password: str) -> Tuple[bool, str, Optional[User]]:
        """
        Realiza login con usuario y contraseña
        
        Args:
            username: Nombre de usuario
            password: Contraseña
            
        Returns:
            Tupla (success, message, user)
            - success: True si login exitoso
            - message: Mensaje descriptivo
            - user: Objeto User si exitoso, None si falla
        """
        # Validar que los campos no estén vacíos
        if not username or not username.strip():
            return False, "El nombre de usuario no puede estar vacío", None
        
        if not password:
            return False, "La contraseña no puede estar vacía", None
        
        username = username.strip()
        
        try:
            with DatabaseSession() as db:
                # Buscar usuario por username
                user = db.query(User).filter(User.username == username).first()
                
                if not user:
                    return False, "Usuario o contraseña incorrectos", None
                
                # Verificar si el usuario está activo
                if not user.is_active:
                    return False, "Usuario desactivado. Contacte al administrador", None
                
                # Verificar contraseña
                if not user.check_password(password):
                    return False, "Usuario o contraseña incorrectos", None
                
                # Login exitoso - establecer sesión
                session_manager.set_current_user(user)
                
                # Retornar los datos del usuario (diccionario)
                user_data = session_manager.get_current_user()
                return True, f"Bienvenido, {user.full_name}", user_data
                
        except Exception as e:
            return False, f"Error al iniciar sesión: {str(e)}", None
    
    @staticmethod
    def logout() -> Tuple[bool, str]:
        """
        Cierra la sesión actual
        
        Returns:
            Tupla (success, message)
        """
        if not session_manager.is_authenticated():
            return False, "No hay sesión activa"
        
        username = session_manager.get_username()
        session_manager.clear_session()
        
        return True, f"Sesión cerrada: {username}"
    
    @staticmethod
    def is_authenticated() -> bool:
        """
        Verifica si hay un usuario autenticado
        
        Returns:
            True si hay sesión activa
        """
        return session_manager.is_authenticated()
    
    @staticmethod
    def get_current_user() -> Optional[User]:
        """
        Obtiene el usuario actual
        
        Returns:
            User o None
        """
        return session_manager.get_current_user()
    
    @staticmethod
    def change_password(
        old_password: str,
        new_password: str,
        confirm_password: str,
        user_id: Optional[int] = None
    ) -> Tuple[bool, str]:
        """
        Cambia la contraseña de un usuario
        
        Args:
            old_password: Contraseña actual
            new_password: Nueva contraseña
            confirm_password: Confirmación de nueva contraseña
            user_id: ID del usuario (None = usuario actual)
            
        Returns:
            Tupla (success, message)
        """
        # Si no se especifica user_id, usar el usuario actual
        if user_id is None:
            if not session_manager.is_authenticated():
                return False, "No hay sesión activa"
            user_id = session_manager.get_user_id()
        
        # Validar que las contraseñas no estén vacías
        if not old_password:
            return False, "Debe ingresar la contraseña actual"
        
        if not new_password:
            return False, "Debe ingresar la nueva contraseña"
        
        if not confirm_password:
            return False, "Debe confirmar la nueva contraseña"
        
        # Validar que las nuevas contraseñas coincidan
        if new_password != confirm_password:
            return False, "Las contraseñas nuevas no coinciden"
        
        # Validar la nueva contraseña
        es_valida, mensaje = validar_password(new_password)
        if not es_valida:
            return False, mensaje
        
        try:
            with DatabaseSession() as db:
                # Buscar usuario
                user = db.query(User).filter(User.id == user_id).first()
                
                if not user:
                    return False, "Usuario no encontrado"
                
                # Verificar contraseña actual
                if not user.check_password(old_password):
                    return False, "La contraseña actual es incorrecta"
                
                # Cambiar contraseña
                user.set_password(new_password)
                db.commit()
                
                return True, "Contraseña cambiada exitosamente"
                
        except Exception as e:
            return False, f"Error al cambiar contraseña: {str(e)}"
    
    @staticmethod
    def reset_password(user_id: int, new_password: str) -> Tuple[bool, str]:
        """
        Resetea la contraseña de un usuario (solo Admin)
        
        Args:
            user_id: ID del usuario
            new_password: Nueva contraseña
            
        Returns:
            Tupla (success, message)
        """
        # Verificar que el usuario actual sea Admin
        if not session_manager.is_admin():
            return False, "Permiso denegado. Solo administradores pueden resetear contraseñas"
        
        # Validar la nueva contraseña
        es_valida, mensaje = validar_password(new_password)
        if not es_valida:
            return False, mensaje
        
        try:
            with DatabaseSession() as db:
                # Buscar usuario
                user = db.query(User).filter(User.id == user_id).first()
                
                if not user:
                    return False, "Usuario no encontrado"
                
                # Cambiar contraseña
                user.set_password(new_password)
                db.commit()
                
                return True, f"Contraseña reseteada para {user.username}"
                
        except Exception as e:
            return False, f"Error al resetear contraseña: {str(e)}"
    
    @staticmethod
    def verify_permissions(required_role: str = None, can_write: bool = False, can_delete: bool = False) -> Tuple[bool, str]:
        """
        Verifica permisos del usuario actual
        
        Args:
            required_role: Rol requerido (opcional)
            can_write: Requiere permisos de escritura
            can_delete: Requiere permisos de eliminación
            
        Returns:
            Tupla (has_permission, message)
        """
        if not session_manager.is_authenticated():
            return False, "Debe iniciar sesión"
        
        # Verificar rol específico
        if required_role:
            if not session_manager.has_role(required_role):
                return False, f"Permiso denegado. Se requiere rol: {required_role}"
        
        # Verificar permisos de escritura
        if can_write and not session_manager.can_write():
            return False, "Permiso denegado. No tiene permisos de escritura"
        
        # Verificar permisos de eliminación
        if can_delete and not session_manager.can_delete():
            return False, "Permiso denegado. No tiene permisos de eliminación"
        
        return True, "Permisos verificados"
