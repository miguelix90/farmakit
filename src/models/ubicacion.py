"""
Modelo de Ubicación

Define la estructura jerárquica del almacén (Habitaciones -> Repisas -> Baldas)
"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime

from ..database.base import Base
from ..utils.constants import TipoUbicacion


class Ubicacion(Base):
    """
    Modelo de Ubicación
    
    Estructura jerárquica del almacén:
    - Habitación (H1, H2)
      - Repisa (H1-R1, H1-R2, ...)
        - Balda (H1-R1-B1, H1-R1-B2, ...)
    
    La relación parent_id permite crear la jerarquía
    """
    
    __tablename__ = "ubicaciones"
    
    # ========================================================================
    # COLUMNAS
    # ========================================================================
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Tipo de ubicación (Habitacion, Repisa, Balda)
    tipo = Column(SQLEnum(TipoUbicacion), nullable=False, index=True)
    
    # Código único de la ubicación (ej: H1, H1-R2, H1-R2-B3)
    codigo = Column(String(50), unique=True, nullable=False, index=True)
    
    # Nombre descriptivo
    nombre = Column(String(100), nullable=False)
    
    # Relación jerárquica (auto-referencial)
    parent_id = Column(Integer, ForeignKey('ubicaciones.id'), nullable=True)
    
    # Capacidad máxima (aplicable principalmente a baldas)
    capacidad_max = Column(Integer, nullable=True, default=100)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # ========================================================================
    # RELACIONES
    # ========================================================================
    
    # Relación padre-hijo (auto-referencial)
    # Una ubicación puede tener muchas ubicaciones hijas
    children = relationship(
        "Ubicacion",
        back_populates="parent",
        cascade="all, delete-orphan",
        foreign_keys=[parent_id]
    )
    
    # Una ubicación tiene un padre
    parent = relationship(
        "Ubicacion",
        back_populates="children",
        remote_side=[id],
        foreign_keys=[parent_id]
    )
    
    # Relación con lotes (una ubicación puede tener muchos lotes)
    lotes = relationship("Lote", back_populates="ubicacion")
    
    # Relación con movimientos origen
    movimientos_origen = relationship(
        "Movimiento",
        foreign_keys="Movimiento.ubicacion_origen_id",
        back_populates="ubicacion_origen"
    )
    
    # Relación con movimientos destino
    movimientos_destino = relationship(
        "Movimiento",
        foreign_keys="Movimiento.ubicacion_destino_id",
        back_populates="ubicacion_destino"
    )
    
    # ========================================================================
    # MÉTODOS
    # ========================================================================
    
    def is_habitacion(self) -> bool:
        """Verifica si es una habitación"""
        return self.tipo == TipoUbicacion.HABITACION
    
    def is_repisa(self) -> bool:
        """Verifica si es una repisa"""
        return self.tipo == TipoUbicacion.REPISA
    
    def is_balda(self) -> bool:
        """Verifica si es una balda"""
        return self.tipo == TipoUbicacion.BALDA
    
    def get_ruta_completa(self) -> str:
        """
        Obtiene la ruta completa de la ubicación
        
        Returns:
            String con la ruta (ej: "Habitación 1 > Repisa 2 > Balda 3")
        """
        if self.parent:
            return f"{self.parent.get_ruta_completa()} > {self.nombre}"
        return self.nombre
    
    def get_nivel(self) -> int:
        """
        Obtiene el nivel jerárquico de la ubicación
        
        Returns:
            0 = Habitación, 1 = Repisa, 2 = Balda
        """
        if self.is_habitacion():
            return 0
        elif self.is_repisa():
            return 1
        else:  # Balda
            return 2
    
    def calcular_stock_actual(self) -> int:
        """
        Calcula el stock actual en esta ubicación
        
        Returns:
            Cantidad total de unidades en esta ubicación
        """
        total = 0
        for lote in self.lotes:
            if lote.estado.value == "Disponible":
                total += lote.cantidad_actual
        return total
    
    def calcular_ocupacion_porcentaje(self) -> float:
        """
        Calcula el porcentaje de ocupación de la ubicación
        
        Returns:
            Porcentaje de 0 a 100
        """
        if not self.capacidad_max or self.capacidad_max == 0:
            return 0.0
        
        stock = self.calcular_stock_actual()
        return (stock / self.capacidad_max) * 100
    
    def tiene_espacio_disponible(self, cantidad: int = 1) -> bool:
        """
        Verifica si hay espacio disponible para una cantidad
        
        Args:
            cantidad: Cantidad a verificar
            
        Returns:
            True si hay espacio
        """
        if not self.capacidad_max:
            return True  # Sin límite
        
        stock_actual = self.calcular_stock_actual()
        return (stock_actual + cantidad) <= self.capacidad_max
    
    def __repr__(self) -> str:
        return f"<Ubicacion(id={self.id}, codigo='{self.codigo}', tipo='{self.tipo.value}')>"
