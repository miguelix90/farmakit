"""
Modelo de Producto (Medicamento)

Define la estructura de productos/medicamentos del almacén
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from ..database.base import Base


class Producto(Base):
    """
    Modelo de Producto/Medicamento
    
    Contiene información del medicamento según base CIMA (AEMPS):
    - Código Nacional
    - EAN/GTIN (código de barras)
    - Nombre comercial
    - Laboratorio
    - Forma farmacéutica
    - Código ATC
    - Dosis
    - Etc.
    """
    
    __tablename__ = "productos"
    
    # ========================================================================
    # COLUMNAS
    # ========================================================================
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Código Nacional (CIMA)
    codigo_nacional = Column(String(20), nullable=True, index=True)
    
    # EAN13/GTIN (código de barras)
    ean = Column(String(13), unique=True, nullable=True, index=True)
    
    # Información básica
    nombre = Column(String(255), nullable=False, index=True)
    laboratorio = Column(String(100), nullable=True)
    
    # Clasificación
    forma_farmaceutica = Column(String(100), nullable=True)
    codigo_atc = Column(String(20), nullable=True, index=True)
    
    # Características
    dosis = Column(String(100), nullable=True)
    unidades_envase = Column(Integer, nullable=True)
    
    # Observaciones
    observaciones = Column(String(500), nullable=True)
    
    # Condiciones especiales
    requiere_refrigeracion = Column(Boolean, default=False, nullable=False)
    
    # Control de stock (para alertas)
    stock_minimo = Column(Integer, default=10, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # ========================================================================
    # RELACIONES
    # ========================================================================
    
    # Relación con lotes (un producto puede tener muchos lotes)
    lotes = relationship("Lote", back_populates="producto", cascade="all, delete-orphan")
    
    # ========================================================================
    # MÉTODOS
    # ========================================================================
    
    def get_stock_total(self) -> int:
        """
        Calcula el stock total disponible de este producto
        (suma de todos los lotes disponibles)
        
        Returns:
            Cantidad total disponible
        """
        total = 0
        for lote in self.lotes:
            if lote.estado.value == "Disponible":
                total += lote.cantidad_actual
        return total
    
    def get_num_lotes_activos(self) -> int:
        """
        Cuenta el número de lotes activos (disponibles) de este producto
        
        Returns:
            Número de lotes disponibles
        """
        count = 0
        for lote in self.lotes:
            if lote.estado.value == "Disponible":
                count += 1
        return count
    
    def get_lote_mas_proximo_caducidad(self):
        """
        Obtiene el lote con fecha de caducidad más próxima
        (solo lotes disponibles)
        
        Returns:
            Lote más próximo a caducar o None
        """
        lotes_disponibles = [l for l in self.lotes if l.estado.value == "Disponible"]
        if not lotes_disponibles:
            return None
        
        return min(lotes_disponibles, key=lambda x: x.fecha_caducidad)
    
    def tiene_stock_disponible(self, cantidad: int = 1) -> bool:
        """
        Verifica si hay stock suficiente disponible
        
        Args:
            cantidad: Cantidad requerida
            
        Returns:
            True si hay stock suficiente
        """
        return self.get_stock_total() >= cantidad
    
    def tiene_stock_bajo(self) -> bool:
        """
        Verifica si el stock está por debajo del mínimo configurado
        
        Returns:
            True si el stock total es menor al stock mínimo
        """
        return self.get_stock_total() < self.stock_minimo
    
    def get_nombre_completo(self) -> str:
        """
        Obtiene el nombre completo del producto con dosis
        
        Returns:
            String con nombre y dosis (si existe)
        """
        if self.dosis:
            return f"{self.nombre} {self.dosis}"
        return self.nombre
    
    def __repr__(self) -> str:
        return f"<Producto(id={self.id}, nombre='{self.nombre}', ean='{self.ean}')>"
