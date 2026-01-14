"""
Base declarativa para SQLAlchemy

Define la clase base para todos los modelos
"""

from sqlalchemy.orm import DeclarativeBase, declared_attr
from datetime import datetime


class Base(DeclarativeBase):
    """
    Clase base para todos los modelos de SQLAlchemy
    
    Proporciona funcionalidad común a todos los modelos:
    - Nombre de tabla automático basado en el nombre de la clase
    - Método __repr__ para representación string
    """
    
    @declared_attr.directive
    def __tablename__(cls) -> str:
        """
        Genera automáticamente el nombre de la tabla
        basado en el nombre de la clase en minúsculas
        
        Ejemplo: UserModel -> usermodel
        """
        return cls.__name__.lower()
    
    def __repr__(self) -> str:
        """
        Representación string del modelo
        
        Returns:
            String con el nombre de la clase y sus atributos
        """
        attrs = []
        for column in self.__table__.columns:
            attrs.append(f"{column.name}={getattr(self, column.name)!r}")
        return f"{self.__class__.__name__}({', '.join(attrs)})"
    
    def to_dict(self) -> dict:
        """
        Convierte el modelo a diccionario
        
        Returns:
            Diccionario con los atributos del modelo
        """
        result = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            # Convertir datetime a string ISO
            if isinstance(value, datetime):
                value = value.isoformat()
            result[column.name] = value
        return result
