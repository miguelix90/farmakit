"""
Modelo de Alerta

Sistema de alertas para caducidades y stock bajo
"""

from sqlalchemy import Column, Integer, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime

from ..database.base import Base
from ..utils.constants import TipoAlerta, EstadoAlerta


class Alerta(Base):
    """
    Modelo de Alerta
    
    Gestiona alertas automáticas del sistema:
    - Caducidad a 90 días
    - Caducidad a 30 días
    - Stock bajo (opcional)
    
    Estados:
    - Pendiente: Alerta nueva, no vista
    - Vista: Usuario ha visto la alerta
    - Resuelta: Alerta resuelta (stock usado/eliminado)
    """
    
    __tablename__ = "alertas"
    
    # ========================================================================
    # COLUMNAS
    # ========================================================================
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Relación con lote
    lote_id = Column(Integer, ForeignKey('lotes.id'), nullable=False, index=True)
    
    # Tipo de alerta
    tipo_alerta = Column(SQLEnum(TipoAlerta), nullable=False, index=True)
    
    # Estado de la alerta
    estado = Column(SQLEnum(EstadoAlerta), nullable=False, default=EstadoAlerta.PENDIENTE, index=True)
    
    # Timestamps
    fecha_generacion = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    fecha_resolucion = Column(DateTime, nullable=True)
    
    # ========================================================================
    # RELACIONES
    # ========================================================================
    
    # Relación con lote
    lote = relationship("Lote", back_populates="alertas")
    
    # ========================================================================
    # MÉTODOS
    # ========================================================================
    
    def es_caducidad_90(self) -> bool:
        """Verifica si es alerta de caducidad a 90 días"""
        return self.tipo_alerta == TipoAlerta.CADUCIDAD_90
    
    def es_caducidad_30(self) -> bool:
        """Verifica si es alerta de caducidad a 30 días"""
        return self.tipo_alerta == TipoAlerta.CADUCIDAD_30
    
    def es_stock_bajo(self) -> bool:
        """Verifica si es alerta de stock bajo"""
        return self.tipo_alerta == TipoAlerta.STOCK_BAJO
    
    def esta_pendiente(self) -> bool:
        """Verifica si la alerta está pendiente"""
        return self.estado == EstadoAlerta.PENDIENTE
    
    def esta_vista(self) -> bool:
        """Verifica si la alerta ha sido vista"""
        return self.estado == EstadoAlerta.VISTA
    
    def esta_resuelta(self) -> bool:
        """Verifica si la alerta está resuelta"""
        return self.estado == EstadoAlerta.RESUELTA
    
    def marcar_como_vista(self):
        """Marca la alerta como vista"""
        if self.esta_pendiente():
            self.estado = EstadoAlerta.VISTA
    
    def marcar_como_resuelta(self):
        """Marca la alerta como resuelta"""
        if not self.esta_resuelta():
            self.estado = EstadoAlerta.RESUELTA
            self.fecha_resolucion = datetime.utcnow()
    
    def get_prioridad(self) -> int:
        """
        Obtiene la prioridad de la alerta
        
        Returns:
            1 = Alta (30 días), 2 = Media (90 días), 3 = Baja (stock bajo)
        """
        if self.es_caducidad_30():
            return 1  # Alta prioridad
        elif self.es_caducidad_90():
            return 2  # Media prioridad
        else:
            return 3  # Baja prioridad
    
    def get_color_prioridad(self) -> str:
        """
        Obtiene el color asociado a la prioridad
        
        Returns:
            Color en formato string para UI
        """
        prioridad = self.get_prioridad()
        if prioridad == 1:
            return "red"  # Rojo - Alta prioridad
        elif prioridad == 2:
            return "orange"  # Naranja - Media prioridad
        else:
            return "yellow"  # Amarillo - Baja prioridad
    
    def get_descripcion_completa(self) -> str:
        """
        Obtiene una descripción completa de la alerta
        
        Returns:
            String descriptivo de la alerta
        """
        producto = self.lote.producto.nombre
        lote = self.lote.numero_lote
        dias = self.lote.dias_hasta_caducidad()
        
        if self.es_caducidad_90():
            return (f"Alerta de caducidad (90 días): {producto} - "
                   f"Lote: {lote} - Caduca en {dias} días")
        elif self.es_caducidad_30():
            return (f"⚠️ ALERTA URGENTE (30 días): {producto} - "
                   f"Lote: {lote} - Caduca en {dias} días")
        elif self.es_stock_bajo():
            return (f"Alerta de stock bajo: {producto} - "
                   f"Lote: {lote} - Stock: {self.lote.cantidad_actual} unidades")
        
        return f"Alerta: {producto} - Lote: {lote}"
    
    def dias_desde_generacion(self) -> int:
        """
        Calcula los días desde que se generó la alerta
        
        Returns:
            Número de días
        """
        delta = datetime.utcnow() - self.fecha_generacion
        return delta.days
    
    def __repr__(self) -> str:
        return (f"<Alerta(id={self.id}, tipo='{self.tipo_alerta.value}', "
                f"estado='{self.estado.value}')>")
