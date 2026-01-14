"""
Session Manager - Gestor de sesión global

Mantiene información del usuario actualmente autenticado
y proporciona acceso global a la sesión activa
"""

from typing import Optional
from datetime import datetime


class SessionManager:
    """
    Gestor de sesión singleton
    
    Mantiene el estado de la sesión del usuario actual:
    - Datos del usuario autenticado
    - Timestamp de login
    - Permisos del usuario
    
    Uso:
        from src.controllers.session_manager import session_manager
        
        # Establecer usuario
        session_manager.set_current_user(user)
        
        # Verificar si hay sesión
        if session_manager.is_authenticated():
            print("Usuario autenticado")
    """
    
    _instance = None
    _user_data = None  # Almacena datos del usuario en lugar del objeto
    _login_timestamp = None
    
    def __new__(cls):
        """
        Implementación Singleton
        Asegura que solo existe una instancia del SessionManager
        """
        if cls._instance is None:
            cls._instance = super(SessionManager, cls).__new__(cls)
        return cls._instance
    
    def set_current_user(self, user):
        """
        Establece el usuario actual de la sesión
        
        Args:
            user: Instancia del modelo User
        """
        # Almacenar los datos del usuario en un diccionario
        # para evitar problemas de sesión de SQLAlchemy
        self._user_data = {
            'id': user.id,
            'username': user.username,
            'full_name': user.full_name,
            'role': user.role.value,  # Guardar como string
            'email': user.email,
            'is_active': user.is_active
        }
        self._login_timestamp = datetime.now()
        print(f"✅ Sesión iniciada: {user.username} ({user.role.value})")
    
    def get_current_user(self):
        """
        Obtiene los datos del usuario actual
        
        Returns:
            dict con datos del usuario o None si no hay sesión
        """
        return self._user_data
    
    def clear_session(self):
        """
        Limpia la sesión actual (logout)
        """
        if self._user_data:
            print(f"👋 Sesión cerrada: {self._user_data['username']}")
        self._user_data = None
        self._login_timestamp = None
    
    def is_authenticated(self) -> bool:
        """
        Verifica si hay un usuario autenticado
        
        Returns:
            True si hay sesión activa
        """
        return self._user_data is not None
    
    def get_user_id(self) -> Optional[int]:
        """
        Obtiene el ID del usuario actual
        
        Returns:
            ID del usuario o None
        """
        if self._user_data:
            return self._user_data['id']
        return None
    
    def get_username(self) -> Optional[str]:
        """
        Obtiene el username del usuario actual
        
        Returns:
            Username o None
        """
        if self._user_data:
            return self._user_data['username']
        return None
    
    def get_full_name(self) -> Optional[str]:
        """
        Obtiene el nombre completo del usuario actual
        
        Returns:
            Nombre completo o None
        """
        if self._user_data:
            return self._user_data['full_name']
        return None
    
    def get_role(self) -> Optional[str]:
        """
        Obtiene el rol del usuario actual
        
        Returns:
            Rol como string o None
        """
        if self._user_data:
            return self._user_data['role']
        return None
    
    def get_login_timestamp(self) -> Optional[datetime]:
        """
        Obtiene el timestamp del login
        
        Returns:
            Datetime del login o None
        """
        return self._login_timestamp
    
    def get_session_duration(self) -> Optional[int]:
        """
        Obtiene la duración de la sesión en segundos
        
        Returns:
            Segundos desde el login o None
        """
        if self._login_timestamp:
            delta = datetime.now() - self._login_timestamp
            return int(delta.total_seconds())
        return None
    
    # ========================================================================
    # MÉTODOS DE VERIFICACIÓN DE PERMISOS
    # ========================================================================
    
    def is_admin(self) -> bool:
        """Verifica si el usuario actual es Admin"""
        if self._user_data:
            return self._user_data['role'] == "Admin"
        return False
    
    def is_farmacia(self) -> bool:
        """Verifica si el usuario actual es Farmacia"""
        if self._user_data:
            return self._user_data['role'] == "Farmacia"
        return False
    
    def is_investigador(self) -> bool:
        """Verifica si el usuario actual es Investigador"""
        if self._user_data:
            return self._user_data['role'] == "Investigador"
        return False
    
    def is_auditor(self) -> bool:
        """Verifica si el usuario actual es Auditor"""
        if self._user_data:
            return self._user_data['role'] == "Auditor"
        return False
    
    def can_write(self) -> bool:
        """Verifica si el usuario puede escribir/modificar"""
        if self._user_data:
            role = self._user_data['role']
            return role in ["Admin", "Farmacia"]
        return False
    
    def can_delete(self) -> bool:
        """Verifica si el usuario puede eliminar"""
        if self._user_data:
            return self._user_data['role'] == "Admin"
        return False
    
    def has_role(self, role: str) -> bool:
        """
        Verifica si el usuario tiene un rol específico
        
        Args:
            role: Nombre del rol a verificar
            
        Returns:
            True si tiene el rol
        """
        if self._user_data:
            return self._user_data['role'] == role
        return False
    
    def has_permission(self, allowed_roles: list) -> bool:
        """
        Verifica si el usuario tiene alguno de los roles permitidos
        
        Args:
            allowed_roles: Lista de roles permitidos
            
        Returns:
            True si tiene alguno de los roles permitidos
        """
        if self._user_data:
            return self._user_data['role'] in allowed_roles
        return False
    
    def __repr__(self) -> str:
        """Representación string del SessionManager"""
        if self.is_authenticated():
            return (f"<SessionManager(user='{self.get_username()}', "
                   f"role='{self.get_role()}', "
                   f"duration={self.get_session_duration()}s)>")
        return "<SessionManager(no active session)>"


# Instancia global singleton
session_manager = SessionManager()
