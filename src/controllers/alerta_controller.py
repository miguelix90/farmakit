"""
Alerta Controller - Controlador de Alertas

Gestiona alertas automáticas calculadas en tiempo real
"""

from typing import Tuple, List, Dict
from datetime import date
from sqlalchemy.orm import Session

from ..models import Lote, Producto, ConfiguracionAlertas
from ..database.connection import DatabaseSession
from ..utils.constants import EstadoLote


class AlertaController:
    """
    Controlador de Alertas
    
    Calcula alertas en tiempo real basándose en:
    - Configuración de umbrales (días para caducidad)
    - Stock mínimo por producto
    
    NO usa la tabla 'alertas', todo se calcula dinámicamente
    """
    
    @staticmethod
    def inicializar_configuracion() -> bool:
        """
        Inicializa la configuración con valores por defecto si no existe
        
        Returns:
            True si se inicializó correctamente
        """
        try:
            with DatabaseSession() as db:
                # Verificar si ya existe configuración
                existe = db.query(ConfiguracionAlertas).first()
                
                if not existe:
                    # Crear configuración por defecto
                    defaults = ConfiguracionAlertas.get_defaults()
                    
                    for clave, valor, descripcion in defaults:
                        config = ConfiguracionAlertas(
                            clave=clave,
                            valor=valor,
                            descripcion=descripcion
                        )
                        db.add(config)
                    
                    db.commit()
                    print("✅ Configuración de alertas inicializada")
                
                return True
                
        except Exception as e:
            print(f"Error al inicializar configuración: {e}")
            return False
    
    @staticmethod
    def get_configuracion() -> Dict[str, int]:
        """
        Obtiene la configuración actual de alertas
        
        Returns:
            Diccionario con la configuración {clave: valor}
        """
        try:
            with DatabaseSession() as db:
                configs = db.query(ConfiguracionAlertas).all()
                
                return {config.clave: config.valor for config in configs}
                
        except Exception as e:
            print(f"Error al obtener configuración: {e}")
            # Retornar valores por defecto si falla
            return {
                'dias_alerta_alta': 30,
                'dias_alerta_media': 90,
                'stock_minimo_default': 10
            }
    
    @staticmethod
    def actualizar_configuracion(clave: str, valor: int) -> Tuple[bool, str]:
        """
        Actualiza un valor de configuración
        
        Args:
            clave: Clave de configuración
            valor: Nuevo valor
            
        Returns:
            Tupla (success, message)
        """
        if valor < 0:
            return False, "El valor debe ser positivo"
        
        try:
            with DatabaseSession() as db:
                config = db.query(ConfiguracionAlertas).filter(
                    ConfiguracionAlertas.clave == clave
                ).first()
                
                if not config:
                    return False, f"Configuración '{clave}' no encontrada"
                
                config.valor = valor
                db.commit()
                
                return True, f"Configuración '{clave}' actualizada a {valor}"
                
        except Exception as e:
            return False, f"Error al actualizar configuración: {str(e)}"
    
    @staticmethod
    def calcular_alertas_tiempo_real() -> List[dict]:
        """
        Calcula TODAS las alertas en tiempo real
        
        Returns:
            Lista de alertas (diccionarios)
        """
        alertas = []
        
        try:
            # Obtener configuración
            config = AlertaController.get_configuracion()
            dias_alta = config.get('dias_alerta_alta', 30)
            dias_media = config.get('dias_alerta_media', 90)
            
            with DatabaseSession() as db:
                # ============================================================
                # ALERTAS DE CADUCIDAD
                # ============================================================
                
                lotes = db.query(Lote).filter(
                    Lote.estado == EstadoLote.DISPONIBLE,
                    Lote.cantidad_actual > 0
                ).all()
                
                for lote in lotes:
                    dias = (lote.fecha_caducidad - date.today()).days
                    
                    if 0 <= dias <= dias_alta:
                        # ALERTA ALTA (ROJA)
                        producto = db.query(Producto).filter(Producto.id == lote.producto_id).first()
                        alertas.append({
                            'tipo': 'caducidad',
                            'prioridad': 'alta',
                            'prioridad_num': 1,
                            'numero_lote': lote.numero_lote,
                            'lote_id': lote.id,
                            'producto': producto.nombre if producto else 'Desconocido',
                            'producto_id': lote.producto_id,
                            'dias_caducidad': dias,
                            'cantidad': lote.cantidad_actual,
                            'mensaje': f"🔴 URGENTE: Caduca en {dias} días"
                        })
                    
                    elif dias_alta < dias <= dias_media:
                        # ALERTA MEDIA (NARANJA)
                        producto = db.query(Producto).filter(Producto.id == lote.producto_id).first()
                        alertas.append({
                            'tipo': 'caducidad',
                            'prioridad': 'media',
                            'prioridad_num': 2,
                            'numero_lote': lote.numero_lote,
                            'lote_id': lote.id,
                            'producto': producto.nombre if producto else 'Desconocido',
                            'producto_id': lote.producto_id,
                            'dias_caducidad': dias,
                            'cantidad': lote.cantidad_actual,
                            'mensaje': f"🟠 Caduca en {dias} días"
                        })
                
                # ============================================================
                # ALERTAS DE STOCK BAJO
                # ============================================================
                
                productos = db.query(Producto).all()
                
                for producto in productos:
                    stock_total = producto.get_stock_total()
                    stock_minimo = getattr(producto, 'stock_minimo', config.get('stock_minimo_default', 10))
                    
                    if stock_total < stock_minimo:
                        # ALERTA BAJA (AMARILLA)
                        alertas.append({
                            'tipo': 'stock_bajo',
                            'prioridad': 'baja',
                            'prioridad_num': 3,
                            'numero_lote': '-',
                            'lote_id': None,
                            'producto': producto.nombre,
                            'producto_id': producto.id,
                            'stock_actual': stock_total,
                            'stock_minimo': stock_minimo,
                            'cantidad': stock_total,
                            'mensaje': f"🟡 Stock bajo: {stock_total}/{stock_minimo} unidades"
                        })
                
                # Ordenar por prioridad
                alertas.sort(key=lambda x: x['prioridad_num'])
                
                return alertas
                
        except Exception as e:
            print(f"Error al calcular alertas: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    @staticmethod
    def get_estadisticas() -> dict:
        """
        Obtiene estadísticas de alertas actuales
        
        Returns:
            Diccionario con estadísticas
        """
        alertas = AlertaController.calcular_alertas_tiempo_real()
        
        alta = sum(1 for a in alertas if a['prioridad'] == 'alta')
        media = sum(1 for a in alertas if a['prioridad'] == 'media')
        baja = sum(1 for a in alertas if a['prioridad'] == 'baja')
        
        caducidad = sum(1 for a in alertas if a['tipo'] == 'caducidad')
        stock_bajo = sum(1 for a in alertas if a['tipo'] == 'stock_bajo')
        
        return {
            'total': len(alertas),
            'alta': alta,
            'media': media,
            'baja': baja,
            'caducidad': caducidad,
            'stock_bajo': stock_bajo
        }
    
    @staticmethod
    def get_alertas_criticas() -> List[dict]:
        """
        Obtiene solo alertas críticas (alta prioridad)
        
        Returns:
            Lista de alertas críticas
        """
        alertas = AlertaController.calcular_alertas_tiempo_real()
        return [a for a in alertas if a['prioridad'] == 'alta']
