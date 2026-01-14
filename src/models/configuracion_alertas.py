"""
Modelo de Configuración de Alertas

Define umbrales configurables para el sistema de alertas
"""

from sqlalchemy import Column, Integer, String
from datetime import datetime

from ..database.base import Base


class ConfiguracionAlertas(Base):
    """
    Modelo de Configuración de Alertas
    
    Almacena los umbrales configurables para:
    - Alertas de caducidad (días)
    - Alertas de stock bajo (por defecto global)
    """
    
    __tablename__ = "configuracion_alertas"
    
    # ========================================================================
    # COLUMNAS
    # ========================================================================
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Clave de configuración (única)
    clave = Column(String(50), unique=True, nullable=False, index=True)
    
    # Valor de configuración
    valor = Column(Integer, nullable=False)
    
    # Descripción
    descripcion = Column(String(255), nullable=True)
    
    # ========================================================================
    # VALORES POR DEFECTO
    # ========================================================================
    
    @staticmethod
    def get_defaults():
        """
        Retorna configuración por defecto
        
        Returns:
            Lista de tuplas (clave, valor, descripcion)
        """
        return [
            ('dias_alerta_alta', 30, 'Días para alerta ALTA (roja) de caducidad'),
            ('dias_alerta_media', 90, 'Días para alerta MEDIA (naranja) de caducidad'),
            ('stock_minimo_default', 10, 'Stock mínimo por defecto para productos'),
        ]
    
    def __repr__(self) -> str:
        return f"<ConfiguracionAlertas(clave='{self.clave}', valor={self.valor})>"
