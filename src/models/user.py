"""
Modelo de Usuario

Define la estructura de la tabla de usuarios del sistema
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import bcrypt

from ..database.base import Base
from ..utils.constants import UserRole


class User(Base):
    """
    Modelo de Usuario
    
    Representa un usuario del sistema con su rol y permisos
    
    Roles:
    - Admin: Acceso completo
    - Farmacia: Gestión de productos y movimientos
    - Investigador: Consulta y reservas
    - Auditor: Solo lectura y reportes
    """
    
    __tablename__ = "users"
    
    # ========================================================================
    # COLUMNAS
    # ========================================================================
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False, default=UserRole.INVESTIGADOR)
    email = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # ========================================================================
    # RELACIONES
    # ========================================================================
    
    # Relación con movimientos (un usuario puede hacer muchos movimientos)
    movimientos = relationship("Movimiento", back_populates="user", cascade="all, delete-orphan")
    
    # ========================================================================
    # MÉTODOS
    # ========================================================================
    
    def set_password(self, password: str):
        """
        Establece la contraseña hasheada
        
        Args:
            password: Contraseña en texto plano
        """
        # Generar salt y hashear la contraseña
        salt = bcrypt.gensalt()
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def check_password(self, password: str) -> bool:
        """
        Verifica si la contraseña es correcta
        
        Args:
            password: Contraseña a verificar
            
        Returns:
            True si la contraseña es correcta
        """
        return bcrypt.checkpw(
            password.encode('utf-8'),
            self.password_hash.encode('utf-8')
        )
    
    def is_admin(self) -> bool:
        """Verifica si el usuario es administrador"""
        return self.role == UserRole.ADMIN
    
    def is_farmacia(self) -> bool:
        """Verifica si el usuario es del rol Farmacia"""
        return self.role == UserRole.FARMACIA
    
    def is_investigador(self) -> bool:
        """Verifica si el usuario es investigador"""
        return self.role == UserRole.INVESTIGADOR
    
    def is_auditor(self) -> bool:
        """Verifica si el usuario es auditor"""
        return self.role == UserRole.AUDITOR
    
    def can_write(self) -> bool:
        """
        Verifica si el usuario tiene permisos de escritura
        
        Returns:
            True si puede modificar datos (Admin o Farmacia)
        """
        return self.role in [UserRole.ADMIN, UserRole.FARMACIA]
    
    def can_delete(self) -> bool:
        """
        Verifica si el usuario puede eliminar datos
        
        Returns:
            True si puede eliminar (solo Admin)
        """
        return self.role == UserRole.ADMIN
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}', role='{self.role.value}')>"
