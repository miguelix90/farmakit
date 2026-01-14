"""
Movimiento Controller - Controlador de Movimientos

Gestiona operaciones de movimientos de stock con trazabilidad completa
"""

from typing import Tuple, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from ..models import Movimiento, Lote, Ubicacion, User
from ..database.connection import DatabaseSession
from ..utils.constants import TipoMovimiento
from .session_manager import session_manager


class MovimientoController:
    """
    Controlador de Movimientos
    
    Gestiona:
    - Registrar movimientos (entrada, salida, transferencia, ajuste)
    - Listar movimientos con filtros
    - Auditoría completa
    """
    
    @staticmethod
    def registrar_entrada(
        lote_id: int,
        cantidad: int,
        ubicacion_destino_id: int,
        motivo: str = None,
        observaciones: str = None
    ) -> Tuple[bool, str]:
        """
        Registra una entrada de stock
        
        Args:
            lote_id: ID del lote
            cantidad: Cantidad a ingresar
            ubicacion_destino_id: Ubicación de destino
            motivo: Motivo de la entrada
            observaciones: Observaciones adicionales
            
        Returns:
            Tupla (success, message)
        """
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            return False, "Permiso denegado"
        
        try:
            with DatabaseSession() as db:
                lote = db.query(Lote).filter(Lote.id == lote_id).first()
                if not lote:
                    return False, "Lote no encontrado"
                
                # Actualizar cantidad del lote
                lote.cantidad_actual += cantidad
                
                # Registrar movimiento
                movimiento = Movimiento(
                    lote_id=lote_id,
                    user_id=session_manager.get_current_user()['id'],
                    tipo_movimiento=TipoMovimiento.ENTRADA,
                    cantidad=cantidad,
                    ubicacion_destino_id=ubicacion_destino_id,
                    motivo=motivo,
                    observaciones=observaciones
                )
                
                db.add(movimiento)
                db.commit()
                
                return True, f"Entrada registrada: +{cantidad} unidades"
                
        except Exception as e:
            return False, f"Error al registrar entrada: {str(e)}"
    
    @staticmethod
    def registrar_salida(
        lote_id: int,
        cantidad: int,
        ubicacion_origen_id: int,
        motivo: str = None,
        observaciones: str = None
    ) -> Tuple[bool, str]:
        """
        Registra una salida de stock
        
        Args:
            lote_id: ID del lote
            cantidad: Cantidad a retirar
            ubicacion_origen_id: Ubicación de origen
            motivo: Motivo de la salida
            observaciones: Observaciones adicionales
            
        Returns:
            Tupla (success, message)
        """
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            return False, "Permiso denegado"
        
        try:
            with DatabaseSession() as db:
                lote = db.query(Lote).filter(Lote.id == lote_id).first()
                if not lote:
                    return False, "Lote no encontrado"
                
                if lote.cantidad_actual < cantidad:
                    return False, f"Stock insuficiente. Disponible: {lote.cantidad_actual}"
                
                # Actualizar cantidad del lote
                lote.cantidad_actual -= cantidad
                
                # Registrar movimiento
                movimiento = Movimiento(
                    lote_id=lote_id,
                    user_id=session_manager.get_current_user()['id'],
                    tipo_movimiento=TipoMovimiento.SALIDA,
                    cantidad=cantidad,
                    ubicacion_origen_id=ubicacion_origen_id,
                    motivo=motivo,
                    observaciones=observaciones
                )
                
                db.add(movimiento)
                db.commit()
                
                return True, f"Salida registrada: -{cantidad} unidades"
                
        except Exception as e:
            return False, f"Error al registrar salida: {str(e)}"
    
    @staticmethod
    def registrar_transferencia(
        lote_id: int,
        cantidad: int,
        ubicacion_origen_id: int,
        ubicacion_destino_id: int,
        motivo: str = None,
        observaciones: str = None
    ) -> Tuple[bool, str]:
        """
        Registra una transferencia entre ubicaciones
        
        Args:
            lote_id: ID del lote
            cantidad: Cantidad a transferir
            ubicacion_origen_id: Ubicación origen
            ubicacion_destino_id: Ubicación destino
            motivo: Motivo de la transferencia
            observaciones: Observaciones adicionales
            
        Returns:
            Tupla (success, message)
        """
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            return False, "Permiso denegado"
        
        try:
            with DatabaseSession() as db:
                lote = db.query(Lote).filter(Lote.id == lote_id).first()
                if not lote:
                    return False, "Lote no encontrado"
                
                # Actualizar ubicación del lote
                lote.ubicacion_id = ubicacion_destino_id
                
                # Registrar movimiento
                movimiento = Movimiento(
                    lote_id=lote_id,
                    user_id=session_manager.get_current_user()['id'],
                    tipo_movimiento=TipoMovimiento.TRANSFERENCIA,
                    cantidad=cantidad,
                    ubicacion_origen_id=ubicacion_origen_id,
                    ubicacion_destino_id=ubicacion_destino_id,
                    motivo=motivo,
                    observaciones=observaciones
                )
                
                db.add(movimiento)
                db.commit()
                
                return True, "Transferencia registrada correctamente"
                
        except Exception as e:
            return False, f"Error al registrar transferencia: {str(e)}"
    
    @staticmethod
    def registrar_ajuste(
        lote_id: int,
        cantidad: int,
        ubicacion_id: int,
        motivo: str,
        observaciones: str = None
    ) -> Tuple[bool, str]:
        """
        Registra un ajuste de inventario
        
        Args:
            lote_id: ID del lote
            cantidad: Cantidad del ajuste (puede ser negativa)
            ubicacion_id: Ubicación del ajuste
            motivo: Motivo del ajuste (obligatorio)
            observaciones: Observaciones adicionales
            
        Returns:
            Tupla (success, message)
        """
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            return False, "Permiso denegado"
        
        if not motivo:
            return False, "El motivo es obligatorio para ajustes"
        
        try:
            with DatabaseSession() as db:
                lote = db.query(Lote).filter(Lote.id == lote_id).first()
                if not lote:
                    return False, "Lote no encontrado"
                
                # Actualizar cantidad del lote
                nueva_cantidad = lote.cantidad_actual + cantidad
                if nueva_cantidad < 0:
                    return False, "El ajuste resultaría en cantidad negativa"
                
                lote.cantidad_actual = nueva_cantidad
                
                # Registrar movimiento
                movimiento = Movimiento(
                    lote_id=lote_id,
                    user_id=session_manager.get_current_user()['id'],
                    tipo_movimiento=TipoMovimiento.AJUSTE,
                    cantidad=abs(cantidad),
                    ubicacion_origen_id=ubicacion_id if cantidad < 0 else None,
                    ubicacion_destino_id=ubicacion_id if cantidad > 0 else None,
                    motivo=motivo,
                    observaciones=observaciones
                )
                
                db.add(movimiento)
                db.commit()
                
                signo = "+" if cantidad > 0 else ""
                return True, f"Ajuste registrado: {signo}{cantidad} unidades"
                
        except Exception as e:
            return False, f"Error al registrar ajuste: {str(e)}"
    
    @staticmethod
    def get_all_movimientos() -> List[dict]:
        """
        Obtiene todos los movimientos
        
        Returns:
            Lista de movimientos como diccionarios
        """
        try:
            with DatabaseSession() as db:
                movimientos = db.query(Movimiento).order_by(
                    Movimiento.timestamp.desc()
                ).all()
                
                movimientos_list = []
                for mov in movimientos:
                    # Obtener datos relacionados
                    lote = db.query(Lote).filter(Lote.id == mov.lote_id).first()
                    user = db.query(User).filter(User.id == mov.user_id).first()
                    
                    origen = None
                    if mov.ubicacion_origen_id:
                        ubi_origen = db.query(Ubicacion).filter(
                            Ubicacion.id == mov.ubicacion_origen_id
                        ).first()
                        if ubi_origen:
                            origen = ubi_origen.codigo
                    
                    destino = None
                    if mov.ubicacion_destino_id:
                        ubi_destino = db.query(Ubicacion).filter(
                            Ubicacion.id == mov.ubicacion_destino_id
                        ).first()
                        if ubi_destino:
                            destino = ubi_destino.codigo
                    
                    movimientos_list.append({
                        'id': mov.id,
                        'tipo_movimiento': mov.tipo_movimiento.value,
                        'numero_lote': lote.numero_lote if lote else "Desconocido",
                        'lote_id': mov.lote_id,
                        'cantidad': mov.cantidad,
                        'ubicacion_origen': origen or "-",
                        'ubicacion_destino': destino or "-",
                        'usuario': user.username if user else "Desconocido",
                        'motivo': mov.motivo or "-",
                        'observaciones': mov.observaciones or "-",
                        'timestamp': mov.timestamp.strftime("%Y-%m-%d %H:%M:%S")
                    })
                
                return movimientos_list
                
        except Exception as e:
            print(f"Error al obtener movimientos: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    @staticmethod
    def get_movimientos_by_lote(lote_id: int) -> List[dict]:
        """
        Obtiene movimientos de un lote específico
        
        Args:
            lote_id: ID del lote
            
        Returns:
            Lista de movimientos del lote
        """
        try:
            with DatabaseSession() as db:
                movimientos = db.query(Movimiento).filter(
                    Movimiento.lote_id == lote_id
                ).order_by(Movimiento.timestamp.desc()).all()
                
                return [
                    {
                        'id': mov.id,
                        'tipo_movimiento': mov.tipo_movimiento.value,
                        'cantidad': mov.cantidad,
                        'usuario': mov.user.username if mov.user else "Desconocido",
                        'timestamp': mov.timestamp.strftime("%Y-%m-%d %H:%M:%S")
                    }
                    for mov in movimientos
                ]
                
        except Exception as e:
            print(f"Error al obtener movimientos por lote: {e}")
            return []
    
    @staticmethod
    def get_movimientos_by_tipo(tipo: TipoMovimiento) -> List[dict]:
        """
        Obtiene movimientos por tipo
        
        Args:
            tipo: Tipo de movimiento
            
        Returns:
            Lista de movimientos del tipo especificado
        """
        try:
            with DatabaseSession() as db:
                movimientos = db.query(Movimiento).filter(
                    Movimiento.tipo_movimiento == tipo
                ).order_by(Movimiento.timestamp.desc()).all()
                
                return MovimientoController.get_all_movimientos()  # Reusa lógica
                
        except Exception as e:
            print(f"Error al obtener movimientos por tipo: {e}")
            return []
