"""
Producto Controller - Controlador de Productos

Gestiona operaciones CRUD de productos farmacéuticos
"""

from typing import Tuple, List, Optional
from sqlalchemy.orm import Session

from ..models import Producto
from ..database.connection import DatabaseSession
from .session_manager import session_manager


class ProductoController:
    """
    Controlador de Productos
    
    Gestiona:
    - Crear productos
    - Listar productos
    - Actualizar productos
    - Eliminar productos
    - Buscar productos
    """
    
    @staticmethod
    def create_producto(
        codigo_nacional: str,
        nombre: str,
        ean: str = None,
        laboratorio: str = None,
        forma_farmaceutica: str = None,
        atc: str = None,
        observaciones: str = None
    ) -> Tuple[bool, str, Optional[Producto]]:
        """
        Crea un nuevo producto
        
        Args:
            codigo_nacional: Código nacional único
            nombre: Nombre del producto
            ean: Código EAN/GTIN
            laboratorio: Nombre del laboratorio
            forma_farmaceutica: Forma farmacéutica
            atc: Código ATC
            observaciones: Observaciones adicionales
            
        Returns:
            Tupla (success, message, producto)
        """
        # Verificar permisos (solo Admin y Farmacia)
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            return False, "Permiso denegado. Solo Admin y Farmacia pueden crear productos", None
        
        # Validar campos obligatorios
        if not codigo_nacional or not codigo_nacional.strip():
            return False, "El código nacional es obligatorio", None
        
        if not nombre or not nombre.strip():
            return False, "El nombre del producto es obligatorio", None
        
        try:
            with DatabaseSession() as db:
                # Verificar que el código nacional no exista
                existing = db.query(Producto).filter(
                    Producto.codigo_nacional == codigo_nacional.strip()
                ).first()
                
                if existing:
                    return False, f"Ya existe un producto con código nacional '{codigo_nacional}'", None
                
                # Crear producto
                producto = Producto(
                    codigo_nacional=codigo_nacional.strip(),
                    nombre=nombre.strip(),
                    ean=ean.strip() if ean else None,
                    laboratorio=laboratorio.strip() if laboratorio else None,
                    forma_farmaceutica=forma_farmaceutica.strip() if forma_farmaceutica else None,
                    codigo_atc=atc.strip() if atc else None,
                    observaciones=observaciones.strip() if observaciones else None
                )
                
                db.add(producto)
                db.commit()
                db.refresh(producto)
                
                return True, f"Producto '{nombre}' creado exitosamente", producto
                
        except Exception as e:
            return False, f"Error al crear producto: {str(e)}", None
    
    @staticmethod
    def get_all_productos() -> List[dict]:
        """
        Obtiene todos los productos como diccionarios
        
        Returns:
            Lista de diccionarios con datos de productos
        """
        try:
            with DatabaseSession() as db:
                productos = db.query(Producto).order_by(Producto.nombre).all()
                
                # Convertir a diccionarios
                productos_list = []
                for producto in productos:
                    productos_list.append({
                        'id': producto.id,
                        'codigo_nacional': producto.codigo_nacional,
                        'ean': producto.ean,
                        'nombre': producto.nombre,
                        'laboratorio': producto.laboratorio,
                        'forma_farmaceutica': producto.forma_farmaceutica,
                        'atc': producto.codigo_atc,
                        'observaciones': producto.observaciones,
                        'created_at': producto.created_at.strftime("%Y-%m-%d %H:%M:%S") if producto.created_at else None
                    })
                
                return productos_list
                
        except Exception as e:
            print(f"Error al obtener productos: {e}")
            return []
    
    @staticmethod
    def get_producto_by_id(producto_id: int) -> Tuple[bool, str, Optional[Producto]]:
        """
        Obtiene un producto por ID
        
        Args:
            producto_id: ID del producto
            
        Returns:
            Tupla (success, message, producto)
        """
        try:
            with DatabaseSession() as db:
                producto = db.query(Producto).filter(Producto.id == producto_id).first()
                
                if not producto:
                    return False, "Producto no encontrado", None
                
                return True, "Producto encontrado", producto
                
        except Exception as e:
            return False, f"Error al buscar producto: {str(e)}", None
    
    @staticmethod
    def get_producto_by_codigo(codigo_nacional: str) -> Tuple[bool, str, Optional[Producto]]:
        """
        Obtiene un producto por código nacional
        
        Args:
            codigo_nacional: Código nacional del producto
            
        Returns:
            Tupla (success, message, producto)
        """
        try:
            with DatabaseSession() as db:
                producto = db.query(Producto).filter(
                    Producto.codigo_nacional == codigo_nacional
                ).first()
                
                if not producto:
                    return False, "Producto no encontrado", None
                
                return True, "Producto encontrado", producto
                
        except Exception as e:
            return False, f"Error al buscar producto: {str(e)}", None
    
    @staticmethod
    def update_producto(
        producto_id: int,
        nombre: str = None,
        ean: str = None,
        laboratorio: str = None,
        forma_farmaceutica: str = None,
        atc: str = None,
        observaciones: str = None
    ) -> Tuple[bool, str]:
        """
        Actualiza información de un producto
        
        Args:
            producto_id: ID del producto
            nombre: Nuevo nombre (opcional)
            ean: Nuevo EAN (opcional)
            laboratorio: Nuevo laboratorio (opcional)
            forma_farmaceutica: Nueva forma farmacéutica (opcional)
            atc: Nuevo código ATC (opcional)
            observaciones: Nuevas observaciones (opcional)
            
        Returns:
            Tupla (success, message)
        """
        # Verificar permisos (solo Admin y Farmacia)
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            return False, "Permiso denegado. Solo Admin y Farmacia pueden actualizar productos"
        
        try:
            with DatabaseSession() as db:
                # Buscar producto
                producto = db.query(Producto).filter(Producto.id == producto_id).first()
                
                if not producto:
                    return False, "Producto no encontrado"
                
                # Actualizar campos si se proporcionan
                updated = False
                
                if nombre is not None and nombre.strip():
                    producto.nombre = nombre.strip()
                    updated = True
                
                if ean is not None:
                    producto.ean = ean.strip() if ean.strip() else None
                    updated = True
                
                if laboratorio is not None:
                    producto.laboratorio = laboratorio.strip() if laboratorio.strip() else None
                    updated = True
                
                if forma_farmaceutica is not None:
                    producto.forma_farmaceutica = forma_farmaceutica.strip() if forma_farmaceutica.strip() else None
                    updated = True
                
                if atc is not None:
                    producto.codigo_atc = atc.strip() if atc.strip() else None
                    updated = True
                
                if observaciones is not None:
                    producto.observaciones = observaciones.strip() if observaciones.strip() else None
                    updated = True
                
                if not updated:
                    return False, "No se proporcionaron campos para actualizar"
                
                db.commit()
                
                return True, f"Producto '{producto.nombre}' actualizado exitosamente"
                
        except Exception as e:
            return False, f"Error al actualizar producto: {str(e)}"
    
    @staticmethod
    def delete_producto(producto_id: int) -> Tuple[bool, str]:
        """
        Elimina un producto
        
        Args:
            producto_id: ID del producto
            
        Returns:
            Tupla (success, message)
        """
        # Verificar permisos (solo Admin)
        if not session_manager.is_admin():
            return False, "Permiso denegado. Solo administradores pueden eliminar productos"
        
        try:
            with DatabaseSession() as db:
                # Buscar producto
                producto = db.query(Producto).filter(Producto.id == producto_id).first()
                
                if not producto:
                    return False, "Producto no encontrado"
                
                nombre = producto.nombre
                db.delete(producto)
                db.commit()
                
                return True, f"Producto '{nombre}' eliminado exitosamente"
                
        except Exception as e:
            return False, f"Error al eliminar producto: {str(e)}"
    
    @staticmethod
    def search_productos(query: str) -> List[dict]:
        """
        Busca productos por nombre, código nacional o EAN
        
        Args:
            query: Texto de búsqueda
            
        Returns:
            Lista de productos que coinciden
        """
        try:
            with DatabaseSession() as db:
                search = f"%{query.lower()}%"
                
                productos = db.query(Producto).filter(
                    (Producto.nombre.ilike(search)) |
                    (Producto.codigo_nacional.ilike(search)) |
                    (Producto.ean.ilike(search)) |
                    (Producto.laboratorio.ilike(search))
                ).order_by(Producto.nombre).all()
                
                # Convertir a diccionarios
                productos_list = []
                for producto in productos:
                    productos_list.append({
                        'id': producto.id,
                        'codigo_nacional': producto.codigo_nacional,
                        'ean': producto.ean,
                        'nombre': producto.nombre,
                        'laboratorio': producto.laboratorio,
                        'forma_farmaceutica': producto.forma_farmaceutica,
                        'atc': producto.codigo_atc,
                        'observaciones': producto.observaciones
                    })
                
                return productos_list
                
        except Exception as e:
            print(f"Error al buscar productos: {e}")
            return []
