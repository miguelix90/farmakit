"""
Ubicacion Controller - Controlador de Ubicaciones

Gestiona operaciones CRUD de ubicaciones del almacén
"""

from typing import Tuple, List, Optional
from sqlalchemy.orm import Session

from ..models import Ubicacion
from ..database.connection import DatabaseSession
from ..utils.constants import TipoUbicacion
from .session_manager import session_manager


class UbicacionController:
    """
    Controlador de Ubicaciones
    
    Gestiona:
    - Crear ubicaciones (habitaciones, repisas, baldas)
    - Listar ubicaciones con jerarquía
    - Actualizar ubicaciones
    - Eliminar ubicaciones
    """
    
    @staticmethod
    def create_ubicacion(
        nombre: str,
        codigo: str,
        tipo: TipoUbicacion,
        ubicacion_padre_id: int = None,
        capacidad_maxima: int = None,
        observaciones: str = None
    ) -> Tuple[bool, str, Optional[Ubicacion]]:
        """
        Crea una nueva ubicación
        
        Args:
            nombre: Nombre de la ubicación
            codigo: Código único identificador
            tipo: Tipo de ubicación (Habitacion, Repisa, Balda)
            ubicacion_padre_id: ID de la ubicación padre (None para habitaciones)
            capacidad_maxima: Capacidad máxima de lotes
            observaciones: Observaciones adicionales (se ignora por ahora)
            
        Returns:
            Tupla (success, message, ubicacion)
        """
        # Verificar permisos (solo Admin y Farmacia)
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            return False, "Permiso denegado. Solo Admin y Farmacia pueden crear ubicaciones", None
        
        # Validar campos obligatorios
        if not nombre or not nombre.strip():
            return False, "El nombre es obligatorio", None
        
        if not codigo or not codigo.strip():
            return False, "El código es obligatorio", None
        
        try:
            with DatabaseSession() as db:
                # Verificar que el código no exista
                existing = db.query(Ubicacion).filter(
                    Ubicacion.codigo == codigo.strip()
                ).first()
                
                if existing:
                    return False, f"Ya existe una ubicación con código '{codigo}'", None
                
                # Validar jerarquía
                if ubicacion_padre_id:
                    padre = db.query(Ubicacion).filter(Ubicacion.id == ubicacion_padre_id).first()
                    if not padre:
                        return False, "La ubicación padre no existe", None
                    
                    # Validar jerarquía correcta
                    if tipo == TipoUbicacion.HABITACION:
                        return False, "Una habitación no puede tener padre", None
                    elif tipo == TipoUbicacion.REPISA and padre.tipo != TipoUbicacion.HABITACION:
                        return False, "Una repisa solo puede estar dentro de una habitación", None
                    elif tipo == TipoUbicacion.BALDA and padre.tipo != TipoUbicacion.REPISA:
                        return False, "Una balda solo puede estar dentro de una repisa", None
                else:
                    # Sin padre, debe ser habitación
                    if tipo != TipoUbicacion.HABITACION:
                        return False, "Solo las habitaciones pueden no tener ubicación padre", None
                
                # Crear ubicación
                ubicacion = Ubicacion(
                    nombre=nombre.strip(),
                    codigo=codigo.strip(),
                    tipo=tipo,
                    parent_id=ubicacion_padre_id,
                    capacidad_max=capacidad_maxima if capacidad_maxima else 100
                )
                
                db.add(ubicacion)
                db.commit()
                db.refresh(ubicacion)
                
                return True, f"Ubicación '{nombre}' creada exitosamente", ubicacion
                
        except Exception as e:
            return False, f"Error al crear ubicación: {str(e)}", None
    
    @staticmethod
    def get_all_ubicaciones() -> List[dict]:
        """
        Obtiene todas las ubicaciones como diccionarios
        
        Returns:
            Lista de diccionarios con datos de ubicaciones
        """
        try:
            with DatabaseSession() as db:
                ubicaciones = db.query(Ubicacion).order_by(
                    Ubicacion.parent_id.nullsfirst(),
                    Ubicacion.nombre
                ).all()
                
                # Convertir a diccionarios
                ubicaciones_list = []
                for ubicacion in ubicaciones:
                    # Obtener nombre del padre
                    nombre_padre = None
                    if ubicacion.parent_id:
                        padre = db.query(Ubicacion).filter(
                            Ubicacion.id == ubicacion.parent_id
                        ).first()
                        if padre:
                            nombre_padre = padre.nombre
                    
                    ubicaciones_list.append({
                        'id': ubicacion.id,
                        'nombre': ubicacion.nombre,
                        'codigo': ubicacion.codigo,
                        'tipo': ubicacion.tipo.value,
                        'ubicacion_padre_id': ubicacion.parent_id,
                        'nombre_padre': nombre_padre,
                        'capacidad_maxima': ubicacion.capacidad_max,
                        'observaciones': None,  # No existe en el modelo
                        'created_at': ubicacion.created_at.strftime("%Y-%m-%d %H:%M:%S") if ubicacion.created_at else None
                    })
                
                return ubicaciones_list
                
        except Exception as e:
            print(f"Error al obtener ubicaciones: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    @staticmethod
    def get_ubicaciones_jerarquia() -> List[dict]:
        """
        Obtiene ubicaciones organizadas jerárquicamente
        
        Returns:
            Lista de habitaciones con sus repisas y baldas anidadas
        """
        try:
            with DatabaseSession() as db:
                # Obtener solo habitaciones (sin padre)
                habitaciones = db.query(Ubicacion).filter(
                    Ubicacion.tipo == TipoUbicacion.HABITACION
                ).order_by(Ubicacion.nombre).all()
                
                result = []
                
                for habitacion in habitaciones:
                    hab_dict = {
                        'id': habitacion.id,
                        'nombre': habitacion.nombre,
                        'codigo': habitacion.codigo,
                        'tipo': habitacion.tipo.value,
                        'capacidad_maxima': habitacion.capacidad_max,
                        'repisas': []
                    }
                    
                    # Obtener repisas de esta habitación
                    repisas = db.query(Ubicacion).filter(
                        Ubicacion.parent_id == habitacion.id,
                        Ubicacion.tipo == TipoUbicacion.REPISA
                    ).order_by(Ubicacion.nombre).all()
                    
                    for repisa in repisas:
                        rep_dict = {
                            'id': repisa.id,
                            'nombre': repisa.nombre,
                            'codigo': repisa.codigo,
                            'tipo': repisa.tipo.value,
                            'capacidad_maxima': repisa.capacidad_max,
                            'baldas': []
                        }
                        
                        # Obtener baldas de esta repisa
                        baldas = db.query(Ubicacion).filter(
                            Ubicacion.parent_id == repisa.id,
                            Ubicacion.tipo == TipoUbicacion.BALDA
                        ).order_by(Ubicacion.nombre).all()
                        
                        for balda in baldas:
                            bald_dict = {
                                'id': balda.id,
                                'nombre': balda.nombre,
                                'codigo': balda.codigo,
                                'tipo': balda.tipo.value,
                                'capacidad_maxima': balda.capacidad_max
                            }
                            rep_dict['baldas'].append(bald_dict)
                        
                        hab_dict['repisas'].append(rep_dict)
                    
                    result.append(hab_dict)
                
                return result
                
        except Exception as e:
            print(f"Error al obtener jerarquía: {e}")
            return []
    
    @staticmethod
    def get_ubicaciones_by_tipo(tipo: TipoUbicacion) -> List[dict]:
        """
        Obtiene ubicaciones de un tipo específico
        
        Args:
            tipo: Tipo de ubicación a filtrar
            
        Returns:
            Lista de ubicaciones del tipo especificado
        """
        try:
            with DatabaseSession() as db:
                ubicaciones = db.query(Ubicacion).filter(
                    Ubicacion.tipo == tipo
                ).order_by(Ubicacion.nombre).all()
                
                ubicaciones_list = []
                for ubicacion in ubicaciones:
                    ubicaciones_list.append({
                        'id': ubicacion.id,
                        'nombre': ubicacion.nombre,
                        'codigo': ubicacion.codigo,
                        'tipo': ubicacion.tipo.value,
                        'ubicacion_padre_id': ubicacion.parent_id
                    })
                
                return ubicaciones_list
                
        except Exception as e:
            print(f"Error al obtener ubicaciones por tipo: {e}")
            return []
    
    @staticmethod
    def update_ubicacion(
        ubicacion_id: int,
        nombre: str = None,
        capacidad_maxima: int = None,
        observaciones: str = None
    ) -> Tuple[bool, str]:
        """
        Actualiza información de una ubicación
        
        Args:
            ubicacion_id: ID de la ubicación
            nombre: Nuevo nombre (opcional)
            capacidad_maxima: Nueva capacidad (opcional)
            observaciones: Nuevas observaciones (se ignora por ahora)
            
        Returns:
            Tupla (success, message)
        """
        # Verificar permisos (solo Admin y Farmacia)
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            return False, "Permiso denegado. Solo Admin y Farmacia pueden actualizar ubicaciones"
        
        try:
            with DatabaseSession() as db:
                # Buscar ubicación
                ubicacion = db.query(Ubicacion).filter(Ubicacion.id == ubicacion_id).first()
                
                if not ubicacion:
                    return False, "Ubicación no encontrada"
                
                # Actualizar campos si se proporcionan
                updated = False
                
                if nombre is not None and nombre.strip():
                    ubicacion.nombre = nombre.strip()
                    updated = True
                
                if capacidad_maxima is not None:
                    ubicacion.capacidad_max = capacidad_maxima
                    updated = True
                
                if not updated:
                    return False, "No se proporcionaron campos para actualizar"
                
                db.commit()
                
                return True, f"Ubicación '{ubicacion.nombre}' actualizada exitosamente"
                
        except Exception as e:
            return False, f"Error al actualizar ubicación: {str(e)}"
    
    @staticmethod
    def delete_ubicacion(ubicacion_id: int) -> Tuple[bool, str]:
        """
        Elimina una ubicación
        
        Args:
            ubicacion_id: ID de la ubicación
            
        Returns:
            Tupla (success, message)
        """
        # Verificar permisos (solo Admin)
        if not session_manager.is_admin():
            return False, "Permiso denegado. Solo administradores pueden eliminar ubicaciones"
        
        try:
            with DatabaseSession() as db:
                # Buscar ubicación
                ubicacion = db.query(Ubicacion).filter(Ubicacion.id == ubicacion_id).first()
                
                if not ubicacion:
                    return False, "Ubicación no encontrada"
                
                # Verificar que no tenga hijos
                hijos = db.query(Ubicacion).filter(
                    Ubicacion.parent_id == ubicacion_id
                ).count()
                
                if hijos > 0:
                    return False, f"No se puede eliminar. La ubicación tiene {hijos} ubicación(es) hija(s)"
                
                # Verificar que no tenga lotes
                # TODO: Cuando implementemos lotes, verificar aquí
                
                nombre = ubicacion.nombre
                db.delete(ubicacion)
                db.commit()
                
                return True, f"Ubicación '{nombre}' eliminada exitosamente"
                
        except Exception as e:
            return False, f"Error al eliminar ubicación: {str(e)}"
