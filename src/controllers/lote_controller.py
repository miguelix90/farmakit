"""
Lote Controller - Controlador de Lotes

Gestiona operaciones CRUD de lotes de productos
"""

from typing import Tuple, List, Optional
from datetime import datetime, date
from sqlalchemy.orm import Session

from ..models import Lote, Producto, Ubicacion
from ..database.connection import DatabaseSession
from ..utils.constants import EstadoLote
from .session_manager import session_manager


class LoteController:
    """
    Controlador de Lotes
    
    Gestiona:
    - Crear lotes
    - Listar lotes
    - Actualizar lotes
    - Eliminar lotes
    - Consultar stock por producto/ubicación
    """
    
    @staticmethod
    def create_lote(
        producto_id: int,
        ubicacion_id: int,
        numero_lote: str,
        fecha_caducidad: date,
        cantidad_inicial: int
    ) -> Tuple[bool, str, Optional[Lote]]:
        """
        Crea un nuevo lote
        
        Args:
            producto_id: ID del producto
            ubicacion_id: ID de la ubicación
            numero_lote: Número único del lote
            fecha_caducidad: Fecha de caducidad
            cantidad_inicial: Cantidad inicial de unidades
            
        Returns:
            Tupla (success, message, lote)
        """
        # Verificar permisos (solo Admin y Farmacia)
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            return False, "Permiso denegado. Solo Admin y Farmacia pueden crear lotes", None
        
        # Validar campos obligatorios
        if not numero_lote or not numero_lote.strip():
            return False, "El número del lote es obligatorio", None
        
        if cantidad_inicial <= 0:
            return False, "La cantidad debe ser mayor a 0", None
        
        try:
            with DatabaseSession() as db:
                # Verificar que el número de lote no exista
                existing = db.query(Lote).filter(
                    Lote.numero_lote == numero_lote.strip()
                ).first()
                
                if existing:
                    return False, f"Ya existe un lote con número '{numero_lote}'", None
                
                # Verificar que el producto exista
                producto = db.query(Producto).filter(Producto.id == producto_id).first()
                if not producto:
                    return False, "El producto no existe", None
                
                # Verificar que la ubicación exista
                ubicacion = db.query(Ubicacion).filter(Ubicacion.id == ubicacion_id).first()
                if not ubicacion:
                    return False, "La ubicación no existe", None
                
                # Verificar espacio disponible en ubicación
                if not ubicacion.tiene_espacio_disponible(cantidad_inicial):
                    stock_actual = ubicacion.calcular_stock_actual()
                    capacidad = ubicacion.capacidad_max
                    return False, f"Sin espacio suficiente. Actual: {stock_actual}/{capacidad}", None
                
                # Determinar estado inicial
                dias_hasta_caducidad = (fecha_caducidad - date.today()).days
                if dias_hasta_caducidad < 0:
                    estado = EstadoLote.CADUCADO
                elif dias_hasta_caducidad <= 90:
                    estado = EstadoLote.PROXIMO_A_CADUCAR
                else:
                    estado = EstadoLote.DISPONIBLE
                
                # Crear lote
                lote = Lote(
                    producto_id=producto_id,
                    ubicacion_id=ubicacion_id,
                    numero_lote=numero_lote.strip(),
                    fecha_caducidad=fecha_caducidad,
                    cantidad_inicial=cantidad_inicial,
                    cantidad_actual=cantidad_inicial,
                    estado=estado
                )
                
                db.add(lote)
                db.commit()
                db.refresh(lote)
                
                return True, f"Lote '{numero_lote}' creado exitosamente", lote
                
        except Exception as e:
            return False, f"Error al crear lote: {str(e)}", None
    
    @staticmethod
    def get_all_lotes() -> List[dict]:
        """
        Obtiene todos los lotes como diccionarios
        
        Returns:
            Lista de diccionarios con datos de lotes
        """
        try:
            with DatabaseSession() as db:
                lotes = db.query(Lote).order_by(Lote.fecha_caducidad).all()
                
                # Convertir a diccionarios
                lotes_list = []
                for lote in lotes:
                    # Obtener nombre del producto
                    producto = db.query(Producto).filter(Producto.id == lote.producto_id).first()
                    nombre_producto = producto.nombre if producto else "Desconocido"
                    
                    # Obtener código de ubicación
                    ubicacion = db.query(Ubicacion).filter(Ubicacion.id == lote.ubicacion_id).first()
                    codigo_ubicacion = ubicacion.codigo if ubicacion else "Sin ubicación"
                    
                    # Calcular días hasta caducidad
                    dias_hasta_caducidad = (lote.fecha_caducidad - date.today()).days
                    
                    lotes_list.append({
                        'id': lote.id,
                        'numero_lote': lote.numero_lote,
                        'producto_id': lote.producto_id,
                        'nombre_producto': nombre_producto,
                        'ubicacion_id': lote.ubicacion_id,
                        'codigo_ubicacion': codigo_ubicacion,
                        'fecha_caducidad': lote.fecha_caducidad.strftime("%Y-%m-%d"),
                        'dias_hasta_caducidad': dias_hasta_caducidad,
                        'cantidad_inicial': lote.cantidad_inicial,
                        'cantidad_actual': lote.cantidad_actual,
                        'estado': lote.estado.value,
                        'created_at': lote.created_at.strftime("%Y-%m-%d %H:%M:%S") if lote.created_at else None
                    })
                
                return lotes_list
                
        except Exception as e:
            print(f"Error al obtener lotes: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    @staticmethod
    def get_lotes_by_producto(producto_id: int) -> List[dict]:
        """
        Obtiene lotes de un producto específico
        
        Args:
            producto_id: ID del producto
            
        Returns:
            Lista de lotes del producto
        """
        try:
            with DatabaseSession() as db:
                lotes = db.query(Lote).filter(
                    Lote.producto_id == producto_id
                ).order_by(Lote.fecha_caducidad).all()
                
                return [
                    {
                        'id': lote.id,
                        'numero_lote': lote.numero_lote,
                        'cantidad_actual': lote.cantidad_actual,
                        'fecha_caducidad': lote.fecha_caducidad.strftime("%Y-%m-%d"),
                        'estado': lote.estado.value
                    }
                    for lote in lotes
                ]
                
        except Exception as e:
            print(f"Error al obtener lotes por producto: {e}")
            return []
    
    @staticmethod
    def get_lotes_by_ubicacion(ubicacion_id: int) -> List[dict]:
        """
        Obtiene lotes de una ubicación específica
        
        Args:
            ubicacion_id: ID de la ubicación
            
        Returns:
            Lista de lotes en la ubicación
        """
        try:
            with DatabaseSession() as db:
                lotes = db.query(Lote).filter(
                    Lote.ubicacion_id == ubicacion_id
                ).order_by(Lote.fecha_caducidad).all()
                
                return [
                    {
                        'id': lote.id,
                        'numero_lote': lote.numero_lote,
                        'producto_id': lote.producto_id,
                        'cantidad_actual': lote.cantidad_actual,
                        'estado': lote.estado.value
                    }
                    for lote in lotes
                ]
                
        except Exception as e:
            print(f"Error al obtener lotes por ubicación: {e}")
            return []
    
    @staticmethod
    def update_lote_cantidad(
        lote_id: int,
        nueva_cantidad: int
    ) -> Tuple[bool, str]:
        """
        Actualiza la cantidad actual de un lote
        
        Args:
            lote_id: ID del lote
            nueva_cantidad: Nueva cantidad actual
            
        Returns:
            Tupla (success, message)
        """
        # Verificar permisos (solo Admin y Farmacia)
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            return False, "Permiso denegado. Solo Admin y Farmacia pueden actualizar lotes"
        
        try:
            with DatabaseSession() as db:
                lote = db.query(Lote).filter(Lote.id == lote_id).first()
                
                if not lote:
                    return False, "Lote no encontrado"
                
                if nueva_cantidad < 0:
                    return False, "La cantidad no puede ser negativa"
                
                if nueva_cantidad > lote.cantidad_inicial:
                    return False, f"La cantidad no puede superar la inicial ({lote.cantidad_inicial})"
                
                lote.cantidad_actual = nueva_cantidad
                
                # Actualizar estado si llega a 0
                if nueva_cantidad == 0:
                    lote.estado = EstadoLote.AGOTADO
                
                db.commit()
                
                return True, f"Cantidad del lote '{lote.numero_lote}' actualizada a {nueva_cantidad}"
                
        except Exception as e:
            return False, f"Error al actualizar cantidad: {str(e)}"
    
    @staticmethod
    def update_lote_estado(
        lote_id: int,
        nuevo_estado: EstadoLote
    ) -> Tuple[bool, str]:
        """
        Actualiza el estado de un lote
        
        Args:
            lote_id: ID del lote
            nuevo_estado: Nuevo estado
            
        Returns:
            Tupla (success, message)
        """
        # Verificar permisos (solo Admin y Farmacia)
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            return False, "Permiso denegado. Solo Admin y Farmacia pueden actualizar lotes"
        
        try:
            with DatabaseSession() as db:
                lote = db.query(Lote).filter(Lote.id == lote_id).first()
                
                if not lote:
                    return False, "Lote no encontrado"
                
                lote.estado = nuevo_estado
                db.commit()
                
                return True, f"Estado del lote '{lote.numero_lote}' actualizado"
                
        except Exception as e:
            return False, f"Error al actualizar estado: {str(e)}"
    
    @staticmethod
    def delete_lote(lote_id: int) -> Tuple[bool, str]:
        """
        Elimina un lote
        
        Args:
            lote_id: ID del lote
            
        Returns:
            Tupla (success, message)
        """
        # Verificar permisos (solo Admin)
        if not session_manager.is_admin():
            return False, "Permiso denegado. Solo administradores pueden eliminar lotes"
        
        try:
            with DatabaseSession() as db:
                lote = db.query(Lote).filter(Lote.id == lote_id).first()
                
                if not lote:
                    return False, "Lote no encontrado"
                
                numero = lote.numero_lote
                db.delete(lote)
                db.commit()
                
                return True, f"Lote '{numero}' eliminado exitosamente"
                
        except Exception as e:
            return False, f"Error al eliminar lote: {str(e)}"
    
    @staticmethod
    def get_lotes_proximos_caducar(dias: int = 90) -> List[dict]:
        """
        Obtiene lotes próximos a caducar
        
        Args:
            dias: Días de anticipación (default: 90)
            
        Returns:
            Lista de lotes próximos a caducar
        """
        try:
            with DatabaseSession() as db:
                fecha_limite = date.today()
                
                lotes = db.query(Lote).filter(
                    Lote.estado != EstadoLote.CADUCADO,
                    Lote.cantidad_actual > 0
                ).order_by(Lote.fecha_caducidad).all()
                
                lotes_proximos = []
                for lote in lotes:
                    dias_hasta_caducidad = (lote.fecha_caducidad - fecha_limite).days
                    if 0 <= dias_hasta_caducidad <= dias:
                        producto = db.query(Producto).filter(Producto.id == lote.producto_id).first()
                        
                        lotes_proximos.append({
                            'id': lote.id,
                            'numero_lote': lote.numero_lote,
                            'nombre_producto': producto.nombre if producto else "Desconocido",
                            'fecha_caducidad': lote.fecha_caducidad.strftime("%Y-%m-%d"),
                            'dias_hasta_caducidad': dias_hasta_caducidad,
                            'cantidad_actual': lote.cantidad_actual
                        })
                
                return lotes_proximos
                
        except Exception as e:
            print(f"Error al obtener lotes próximos a caducar: {e}")
            return []
