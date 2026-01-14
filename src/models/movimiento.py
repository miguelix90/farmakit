"""
Modelo de Movimiento

Registra todos los movimientos de stock para auditoría completa
"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SQLEnum, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from ..database.base import Base
from ..utils.constants import TipoMovimiento


class Movimiento(Base):
    """
    Modelo de Movimiento
    
    Registra todos los movimientos de stock para trazabilidad completa:
    - Entrada: Nueva mercancía
    - Salida: Dispensación
    - Ajuste: Corrección de inventario
    - Transferencia: Cambio de ubicación
    
    Cada movimiento queda registrado de forma inmutable para auditoría
    """
    
    __tablename__ = "movimientos"
    
    # ========================================================================
    # COLUMNAS
    # ========================================================================
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Relación con lote
    lote_id = Column(Integer, ForeignKey('lotes.id'), nullable=False, index=True)
    
    # Usuario que realiza el movimiento
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    
    # Tipo de movimiento
    tipo_movimiento = Column(SQLEnum(TipoMovimiento), nullable=False, index=True)
    
    # Cantidad movida
    cantidad = Column(Integer, nullable=False)
    
    # Ubicaciones (origen y destino)
    ubicacion_origen_id = Column(Integer, ForeignKey('ubicaciones.id'), nullable=True, index=True)
    ubicacion_destino_id = Column(Integer, ForeignKey('ubicaciones.id'), nullable=True, index=True)
    
    # Información adicional
    motivo = Column(String(100), nullable=True)
    observaciones = Column(Text, nullable=True)
    
    # Timestamp (inmutable para auditoría)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # ========================================================================
    # RELACIONES
    # ========================================================================
    
    # Relación con lote
    lote = relationship("Lote", back_populates="movimientos")
    
    # Relación con usuario
    user = relationship("User", back_populates="movimientos")
    
    # Relación con ubicación origen
    ubicacion_origen = relationship(
        "Ubicacion",
        foreign_keys=[ubicacion_origen_id],
        back_populates="movimientos_origen"
    )
    
    # Relación con ubicación destino
    ubicacion_destino = relationship(
        "Ubicacion",
        foreign_keys=[ubicacion_destino_id],
        back_populates="movimientos_destino"
    )
    
    # ========================================================================
    # MÉTODOS
    # ========================================================================
    
    def es_entrada(self) -> bool:
        """Verifica si es un movimiento de entrada"""
        return self.tipo_movimiento == TipoMovimiento.ENTRADA
    
    def es_salida(self) -> bool:
        """Verifica si es un movimiento de salida"""
        return self.tipo_movimiento == TipoMovimiento.SALIDA
    
    def es_ajuste(self) -> bool:
        """Verifica si es un movimiento de ajuste"""
        return self.tipo_movimiento == TipoMovimiento.AJUSTE
    
    def es_transferencia(self) -> bool:
        """Verifica si es un movimiento de transferencia"""
        return self.tipo_movimiento == TipoMovimiento.TRANSFERENCIA
    
    def get_descripcion_completa(self) -> str:
        """
        Obtiene una descripción completa del movimiento
        
        Returns:
            String descriptivo del movimiento
        """
        producto = self.lote.producto.nombre
        lote = self.lote.numero_lote
        usuario = self.user.username
        
        descripcion = (
            f"{self.tipo_movimiento.value}: {self.cantidad} unidades de "
            f"{producto} (Lote: {lote}) - Usuario: {usuario}"
        )
        
        if self.ubicacion_origen and self.ubicacion_destino:
            descripcion += (
                f" - De: {self.ubicacion_origen.codigo} "
                f"a: {self.ubicacion_destino.codigo}"
            )
        elif self.ubicacion_destino:
            descripcion += f" - Destino: {self.ubicacion_destino.codigo}"
        elif self.ubicacion_origen:
            descripcion += f" - Origen: {self.ubicacion_origen.codigo}"
        
        return descripcion
    
    def get_impacto_en_stock(self) -> int:
        """
        Calcula el impacto de este movimiento en el stock
        
        Returns:
            Número positivo (entrada/ajuste positivo) o negativo (salida/ajuste negativo)
        """
        if self.es_entrada():
            return self.cantidad
        elif self.es_salida():
            return -self.cantidad
        elif self.es_ajuste():
            # El ajuste puede ser positivo o negativo
            # Se determina comparando con la cantidad actual del lote
            return 0  # El ajuste ya está reflejado en el lote
        elif self.es_transferencia():
            return 0  # No cambia el stock total, solo la ubicación
        
        return 0
    
    def __repr__(self) -> str:
        return (f"<Movimiento(id={self.id}, tipo='{self.tipo_movimiento.value}', "
                f"cantidad={self.cantidad}, timestamp='{self.timestamp}')>")
