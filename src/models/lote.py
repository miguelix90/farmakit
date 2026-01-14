"""
Modelo de Lote

Define lotes de productos con trazabilidad completa
"""

from sqlalchemy import Column, Integer, String, Date, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime, date

from ..database.base import Base
from ..utils.constants import EstadoLote


class Lote(Base):
    """
    Modelo de Lote
    
    Un lote representa una cantidad específica de un producto
    con número de lote y fecha de caducidad únicos.
    
    Estados posibles:
    - Disponible: Stock activo
    - Bloqueado: Bloqueado manualmente
    - Caducado: Caducado automáticamente
    """
    
    __tablename__ = "lotes"
    
    # ========================================================================
    # COLUMNAS
    # ========================================================================
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Relación con producto
    producto_id = Column(Integer, ForeignKey('productos.id'), nullable=False, index=True)
    
    # Información del lote
    numero_lote = Column(String(50), nullable=False, index=True)
    fecha_caducidad = Column(Date, nullable=False, index=True)
    
    # Cantidades
    cantidad_inicial = Column(Integer, nullable=False)
    cantidad_actual = Column(Integer, nullable=False)
    
    # Ubicación actual
    ubicacion_id = Column(Integer, ForeignKey('ubicaciones.id'), nullable=True, index=True)
    
    # Estado del lote
    estado = Column(SQLEnum(EstadoLote), nullable=False, default=EstadoLote.DISPONIBLE, index=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # ========================================================================
    # RELACIONES
    # ========================================================================
    
    # Relación con producto
    producto = relationship("Producto", back_populates="lotes")
    
    # Relación con ubicación
    ubicacion = relationship("Ubicacion", back_populates="lotes")
    
    # Relación con movimientos (un lote puede tener muchos movimientos)
    movimientos = relationship("Movimiento", back_populates="lote", cascade="all, delete-orphan")
    
    # Relación con alertas
    alertas = relationship("Alerta", back_populates="lote", cascade="all, delete-orphan")
    
    # ========================================================================
    # MÉTODOS
    # ========================================================================
    
    def esta_disponible(self) -> bool:
        """Verifica si el lote está disponible para uso"""
        return self.estado == EstadoLote.DISPONIBLE
    
    def esta_bloqueado(self) -> bool:
        """Verifica si el lote está bloqueado"""
        return self.estado == EstadoLote.BLOQUEADO
    
    def esta_caducado(self) -> bool:
        """Verifica si el lote está marcado como caducado"""
        return self.estado == EstadoLote.CADUCADO
    
    def verificar_caducidad(self) -> bool:
        """
        Verifica si el lote ha caducado y actualiza su estado
        
        Returns:
            True si el lote acaba de caducar (cambió estado)
        """
        if self.fecha_caducidad < date.today() and self.estado == EstadoLote.DISPONIBLE:
            self.estado = EstadoLote.CADUCADO
            return True
        return False
    
    def dias_hasta_caducidad(self) -> int:
        """
        Calcula los días que faltan hasta la caducidad
        
        Returns:
            Número de días (negativo si ya caducó)
        """
        delta = self.fecha_caducidad - date.today()
        return delta.days
    
    def requiere_alerta_90_dias(self) -> bool:
        """Verifica si requiere alerta de 90 días"""
        dias = self.dias_hasta_caducidad()
        return 0 <= dias <= 90
    
    def requiere_alerta_30_dias(self) -> bool:
        """Verifica si requiere alerta de 30 días"""
        dias = self.dias_hasta_caducidad()
        return 0 <= dias <= 30
    
    def tiene_stock(self) -> bool:
        """Verifica si el lote tiene stock disponible"""
        return self.cantidad_actual > 0
    
    def puede_retirar(self, cantidad: int) -> bool:
        """
        Verifica si se puede retirar una cantidad del lote
        
        Args:
            cantidad: Cantidad a retirar
            
        Returns:
            True si hay stock suficiente y está disponible
        """
        return (
            self.esta_disponible() and
            self.tiene_stock() and
            self.cantidad_actual >= cantidad
        )
    
    def retirar_cantidad(self, cantidad: int) -> bool:
        """
        Retira una cantidad del lote (actualiza cantidad_actual)
        
        Args:
            cantidad: Cantidad a retirar
            
        Returns:
            True si se pudo retirar
        """
        if not self.puede_retirar(cantidad):
            return False
        
        self.cantidad_actual -= cantidad
        return True
    
    def agregar_cantidad(self, cantidad: int):
        """
        Agrega cantidad al lote
        
        Args:
            cantidad: Cantidad a agregar
        """
        self.cantidad_actual += cantidad
    
    def bloquear(self):
        """Bloquea el lote (no disponible para uso)"""
        self.estado = EstadoLote.BLOQUEADO
    
    def desbloquear(self):
        """Desbloquea el lote (vuelve a estar disponible)"""
        if self.estado == EstadoLote.BLOQUEADO:
            # Verificar que no esté caducado antes de desbloquear
            if self.fecha_caducidad >= date.today():
                self.estado = EstadoLote.DISPONIBLE
            else:
                self.estado = EstadoLote.CADUCADO
    
    def get_porcentaje_uso(self) -> float:
        """
        Calcula el porcentaje de uso del lote
        
        Returns:
            Porcentaje de 0 a 100
        """
        if self.cantidad_inicial == 0:
            return 0.0
        
        usado = self.cantidad_inicial - self.cantidad_actual
        return (usado / self.cantidad_inicial) * 100
    
    def get_identificador_completo(self) -> str:
        """
        Obtiene un identificador completo del lote
        
        Returns:
            String con producto, lote y caducidad
        """
        return f"{self.producto.nombre} - Lote: {self.numero_lote} - Cad: {self.fecha_caducidad}"
    
    def __repr__(self) -> str:
        return (f"<Lote(id={self.id}, producto_id={self.producto_id}, "
                f"numero_lote='{self.numero_lote}', cantidad={self.cantidad_actual})>")
