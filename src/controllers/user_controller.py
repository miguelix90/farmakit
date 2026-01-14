"""
User Controller - Controlador de Usuarios

Gestiona operaciones CRUD de usuarios
"""

from typing import Tuple, List, Optional
from sqlalchemy.orm import Session

from ..models import User
from ..database.connection import DatabaseSession
from ..utils.constants import UserRole
from ..utils.validators import validar_username, validar_password, validar_email
from .session_manager import session_manager


class UserController:
    """
    Controlador de Usuarios
    
    Gestiona:
    - Crear usuarios
    - Listar usuarios
    - Actualizar usuarios
    - Eliminar usuarios
    - Activar/desactivar usuarios
    """
    
    @staticmethod
    def create_user(
        username: str,
        password: str,
        full_name: str,
        role: UserRole,
        email: str = None
    ) -> Tuple[bool, str, Optional[User]]:
        """
        Crea un nuevo usuario
        
        Args:
            username: Nombre de usuario
            password: Contraseña
            full_name: Nombre completo
            role: Rol del usuario
            email: Email (opcional)
            
        Returns:
            Tupla (success, message, user)
        """
        # Verificar permisos (solo Admin puede crear usuarios)
        if not session_manager.is_admin():
            return False, "Permiso denegado. Solo administradores pueden crear usuarios", None
        
        # Validar username
        es_valido, mensaje = validar_username(username)
        if not es_valido:
            return False, mensaje, None
        
        # Validar password
        es_valido, mensaje = validar_password(password)
        if not es_valido:
            return False, mensaje, None
        
        # Validar full_name
        if not full_name or not full_name.strip():
            return False, "El nombre completo no puede estar vacío", None
        
        # Validar email si se proporciona
        if email:
            es_valido, mensaje = validar_email(email)
            if not es_valido:
                return False, mensaje, None
        
        try:
            with DatabaseSession() as db:
                # Verificar que el username no exista
                existing = db.query(User).filter(User.username == username).first()
                if existing:
                    return False, f"El usuario '{username}' ya existe", None
                
                # Crear usuario
                user = User(
                    username=username.strip(),
                    full_name=full_name.strip(),
                    role=role,
                    email=email.strip() if email else None,
                    is_active=True
                )
                user.set_password(password)
                
                db.add(user)
                db.commit()
                db.refresh(user)
                
                return True, f"Usuario '{username}' creado exitosamente", user
                
        except Exception as e:
            return False, f"Error al crear usuario: {str(e)}", None
    
    @staticmethod
    def get_all_users() -> List[dict]:
        """
        Obtiene todos los usuarios como diccionarios
        
        Returns:
            Lista de diccionarios con datos de usuarios
        """
        try:
            with DatabaseSession() as db:
                users = db.query(User).order_by(User.username).all()
                
                # Convertir a diccionarios
                users_list = []
                for user in users:
                    users_list.append({
                        'id': user.id,
                        'username': user.username,
                        'full_name': user.full_name,
                        'email': user.email,
                        'role': user.role.value,
                        'is_active': user.is_active,
                        'created_at': user.created_at.strftime("%Y-%m-%d %H:%M:%S") if user.created_at else None
                    })
                
                return users_list
                
        except Exception as e:
            print(f"Error al obtener usuarios: {e}")
            return []
    
    @staticmethod
    def get_user_by_id(user_id: int) -> Tuple[bool, str, Optional[User]]:
        """
        Obtiene un usuario por ID
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Tupla (success, message, user)
        """
        try:
            with DatabaseSession() as db:
                user = db.query(User).filter(User.id == user_id).first()
                
                if not user:
                    return False, "Usuario no encontrado", None
                
                return True, "Usuario encontrado", user
                
        except Exception as e:
            return False, f"Error al buscar usuario: {str(e)}", None
    
    @staticmethod
    def get_user_by_username(username: str) -> Tuple[bool, str, Optional[User]]:
        """
        Obtiene un usuario por username
        
        Args:
            username: Username del usuario
            
        Returns:
            Tupla (success, message, user)
        """
        try:
            with DatabaseSession() as db:
                user = db.query(User).filter(User.username == username).first()
                
                if not user:
                    return False, "Usuario no encontrado", None
                
                return True, "Usuario encontrado", user
                
        except Exception as e:
            return False, f"Error al buscar usuario: {str(e)}", None
    
    @staticmethod
    def update_user(
        user_id: int,
        full_name: str = None,
        email: str = None,
        role: UserRole = None
    ) -> Tuple[bool, str]:
        """
        Actualiza información de un usuario
        
        Args:
            user_id: ID del usuario
            full_name: Nuevo nombre completo (opcional)
            email: Nuevo email (opcional)
            role: Nuevo rol (opcional)
            
        Returns:
            Tupla (success, message)
        """
        # Verificar permisos (solo Admin puede actualizar usuarios)
        if not session_manager.is_admin():
            return False, "Permiso denegado. Solo administradores pueden actualizar usuarios"
        
        try:
            with DatabaseSession() as db:
                # Buscar usuario
                user = db.query(User).filter(User.id == user_id).first()
                
                if not user:
                    return False, "Usuario no encontrado"
                
                # Actualizar campos si se proporcionan
                updated = False
                
                if full_name is not None and full_name.strip():
                    user.full_name = full_name.strip()
                    updated = True
                
                if email is not None:
                    if email.strip():
                        # Validar email
                        es_valido, mensaje = validar_email(email)
                        if not es_valido:
                            return False, mensaje
                        user.email = email.strip()
                    else:
                        user.email = None
                    updated = True
                
                if role is not None:
                    user.role = role
                    updated = True
                
                if not updated:
                    return False, "No se proporcionaron campos para actualizar"
                
                db.commit()
                
                return True, f"Usuario '{user.username}' actualizado exitosamente"
                
        except Exception as e:
            return False, f"Error al actualizar usuario: {str(e)}"
    
    @staticmethod
    def delete_user(user_id: int) -> Tuple[bool, str]:
        """
        Elimina un usuario
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Tupla (success, message)
        """
        # Verificar permisos (solo Admin puede eliminar usuarios)
        if not session_manager.is_admin():
            return False, "Permiso denegado. Solo administradores pueden eliminar usuarios"
        
        # No permitir que el admin se elimine a sí mismo
        if user_id == session_manager.get_user_id():
            return False, "No puede eliminar su propia cuenta"
        
        try:
            with DatabaseSession() as db:
                # Buscar usuario
                user = db.query(User).filter(User.id == user_id).first()
                
                if not user:
                    return False, "Usuario no encontrado"
                
                username = user.username
                db.delete(user)
                db.commit()
                
                return True, f"Usuario '{username}' eliminado exitosamente"
                
        except Exception as e:
            return False, f"Error al eliminar usuario: {str(e)}"
    
    @staticmethod
    def toggle_user_status(user_id: int) -> Tuple[bool, str]:
        """
        Activa o desactiva un usuario
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Tupla (success, message)
        """
        # Verificar permisos (solo Admin puede cambiar estado)
        if not session_manager.is_admin():
            return False, "Permiso denegado. Solo administradores pueden cambiar el estado de usuarios"
        
        # No permitir que el admin se desactive a sí mismo
        if user_id == session_manager.get_user_id():
            return False, "No puede desactivar su propia cuenta"
        
        try:
            with DatabaseSession() as db:
                # Buscar usuario
                user = db.query(User).filter(User.id == user_id).first()
                
                if not user:
                    return False, "Usuario no encontrado"
                
                # Cambiar estado
                user.is_active = not user.is_active
                db.commit()
                
                estado = "activado" if user.is_active else "desactivado"
                return True, f"Usuario '{user.username}' {estado} exitosamente"
                
        except Exception as e:
            return False, f"Error al cambiar estado de usuario: {str(e)}"
    
    @staticmethod
    def change_password(user_id: int, new_password: str) -> Tuple[bool, str]:
        """
        Cambia la contraseña de un usuario
        
        Args:
            user_id: ID del usuario
            new_password: Nueva contraseña
            
        Returns:
            Tupla (success, message)
        """
        # Verificar permisos (solo Admin puede cambiar contraseñas)
        if not session_manager.is_admin():
            return False, "Permiso denegado. Solo administradores pueden cambiar contraseñas"
        
        # Validar password
        es_valido, mensaje = validar_password(new_password)
        if not es_valido:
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
                
                return True, f"Contraseña del usuario '{user.username}' actualizada exitosamente"
                
        except Exception as e:
            return False, f"Error al cambiar contraseña: {str(e)}"
    
    @staticmethod
    def get_users_by_role(role: UserRole) -> Tuple[bool, str, List[User]]:
        """
        Obtiene usuarios por rol
        
        Args:
            role: Rol a filtrar
            
        Returns:
            Tupla (success, message, users)
        """
        try:
            with DatabaseSession() as db:
                users = db.query(User).filter(
                    User.role == role
                ).order_by(User.username).all()
                
                return True, f"Se encontraron {len(users)} usuarios con rol {role.value}", users
                
        except Exception as e:
            return False, f"Error al buscar usuarios: {str(e)}", []
    
    @staticmethod
    def get_active_users() -> Tuple[bool, str, List[User]]:
        """
        Obtiene solo usuarios activos
        
        Returns:
            Tupla (success, message, users)
        """
        try:
            with DatabaseSession() as db:
                users = db.query(User).filter(
                    User.is_active == True
                ).order_by(User.username).all()
                
                return True, f"Se encontraron {len(users)} usuarios activos", users
                
        except Exception as e:
            return False, f"Error al buscar usuarios: {str(e)}", []
