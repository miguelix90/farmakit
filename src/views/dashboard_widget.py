"""
Dashboard Widget - Pantalla de inicio mejorada

Muestra resumen completo del sistema con estadísticas reales y alertas
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QFrame, QScrollArea, QGridLayout, QPushButton, QProgressBar
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QCursor

from ..database.connection import DatabaseSession
from ..models import User, Producto, Lote, Ubicacion, Movimiento
from ..controllers.alerta_controller import AlertaController
from ..utils.constants import EstadoLote
from .widgets.stat_card import StatCard


class DashboardWidget(QWidget):
    """
    Widget del Dashboard mejorado
    
    Muestra estadísticas completas del sistema con datos reales
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.load_statistics()
        
        # Auto-refresh cada 30 segundos
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh)
        self.refresh_timer.start(30000)  # 30 segundos
    
    def setup_ui(self):
        """Configura la interfaz"""
        # Scroll area para todo el contenido
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: #f5f5f5; border: none; }")
        
        # Contenedor del contenido
        content = QWidget()
        content.setStyleSheet("background: #f5f5f5;")
        
        # Layout principal
        main_layout = QVBoxLayout(content)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(30, 30, 30, 30)
        
        # ====================================================================
        # HEADER CON TÍTULO Y BOTÓN REFRESH
        # ====================================================================
        
        header_layout = QHBoxLayout()
        
        title = QLabel("📊 Dashboard - Resumen del Sistema")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; background: transparent;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        refresh_btn = QPushButton("🔄 Actualizar")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 11pt;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #2980b9; }
        """)
        refresh_btn.setCursor(QCursor(Qt.PointingHandCursor))
        refresh_btn.clicked.connect(self.refresh)
        header_layout.addWidget(refresh_btn)
        
        main_layout.addLayout(header_layout)
        
        # ====================================================================
        # TARJETAS DE ESTADÍSTICAS PRINCIPALES
        # ====================================================================
        
        # Grid de tarjetas (2 filas x 4 columnas)
        stats_grid = QGridLayout()
        stats_grid.setSpacing(15)
        
        # Primera fila
        self.card_productos = StatCard("📦", "Productos", "0", "#3498db")
        self.card_lotes_activos = StatCard("🏷️", "Lotes Activos", "0", "#9b59b6")
        self.card_stock_total = StatCard("📊", "Stock Total", "0", "#16a085")
        self.card_alertas = StatCard("⚠️", "Alertas Activas", "0", "#e74c3c")
        
        # Segunda fila
        self.card_caducando = StatCard("🔴", "Caducando (30d)", "0", "#e74c3c")
        self.card_stock_bajo = StatCard("🟡", "Stock Bajo", "0", "#f39c12")
        self.card_movimientos_hoy = StatCard("📋", "Mov. Hoy", "0", "#27ae60")
        self.card_ubicaciones = StatCard("📍", "Baldas", "0", "#34495e")
        
        # Añadir al grid
        stats_grid.addWidget(self.card_productos, 0, 0)
        stats_grid.addWidget(self.card_lotes_activos, 0, 1)
        stats_grid.addWidget(self.card_stock_total, 0, 2)
        stats_grid.addWidget(self.card_alertas, 0, 3)
        
        stats_grid.addWidget(self.card_caducando, 1, 0)
        stats_grid.addWidget(self.card_stock_bajo, 1, 1)
        stats_grid.addWidget(self.card_movimientos_hoy, 1, 2)
        stats_grid.addWidget(self.card_ubicaciones, 1, 3)
        
        main_layout.addLayout(stats_grid)
        
        # ====================================================================
        # PANEL DE ALERTAS CRÍTICAS
        # ====================================================================
        
        alerts_section = self._create_alerts_section()
        main_layout.addWidget(alerts_section)
        
        # ====================================================================
        # PRODUCTOS CON STOCK BAJO
        # ====================================================================
        
        low_stock_section = self._create_low_stock_section()
        main_layout.addWidget(low_stock_section)
        
        # ====================================================================
        # LOTES PRÓXIMOS A CADUCAR
        # ====================================================================
        
        expiring_section = self._create_expiring_section()
        main_layout.addWidget(expiring_section)
        
        # ====================================================================
        # ACTIVIDAD RECIENTE
        # ====================================================================
        
        activity_section = self._create_activity_section()
        main_layout.addWidget(activity_section)
        
        # Añadir stretch al final
        main_layout.addStretch()
        
        # Configurar scroll
        scroll.setWidget(content)
        
        # Layout de este widget
        widget_layout = QVBoxLayout(self)
        widget_layout.setContentsMargins(0, 0, 0, 0)
        widget_layout.addWidget(scroll)
    
    def _create_alerts_section(self):
        """Crea la sección de alertas críticas"""
        section = QFrame()
        section.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dcdcdc;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        
        layout = QVBoxLayout(section)
        layout.setSpacing(15)
        
        # Título
        title = QLabel("⚠️ Resumen de Alertas")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; background: transparent;")
        layout.addWidget(title)
        
        # Contenedor de barras de progreso por prioridad
        self.alerts_container = QVBoxLayout()
        layout.addLayout(self.alerts_container)
        
        return section
    
    def _create_low_stock_section(self):
        """Crea la sección de productos con stock bajo"""
        section = QFrame()
        section.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dcdcdc;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        
        layout = QVBoxLayout(section)
        layout.setSpacing(10)
        
        # Título
        title = QLabel("📉 Productos con Stock Bajo (Top 5)")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; background: transparent;")
        layout.addWidget(title)
        
        # Contenedor de productos
        self.low_stock_container = QVBoxLayout()
        layout.addLayout(self.low_stock_container)
        
        return section
    
    def _create_expiring_section(self):
        """Crea la sección de lotes próximos a caducar"""
        section = QFrame()
        section.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dcdcdc;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        
        layout = QVBoxLayout(section)
        layout.setSpacing(10)
        
        # Título
        title = QLabel("🔴 Lotes Próximos a Caducar (Top 5)")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; background: transparent;")
        layout.addWidget(title)
        
        # Contenedor de lotes
        self.expiring_container = QVBoxLayout()
        layout.addLayout(self.expiring_container)
        
        return section
    
    def _create_activity_section(self):
        """Crea la sección de actividad reciente"""
        section = QFrame()
        section.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dcdcdc;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        
        layout = QVBoxLayout(section)
        layout.setSpacing(10)
        
        # Título
        title = QLabel("📋 Actividad Reciente")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; background: transparent;")
        layout.addWidget(title)
        
        # Contenedor de movimientos
        self.activity_container = QVBoxLayout()
        layout.addLayout(self.activity_container)
        
        return section
    
    def load_statistics(self):
        """Carga todas las estadísticas"""
        try:
            with DatabaseSession() as db:
                # Estadísticas básicas
                num_productos = db.query(Producto).count()
                num_lotes_activos = db.query(Lote).filter(
                    Lote.estado == EstadoLote.DISPONIBLE,
                    Lote.cantidad_actual > 0
                ).count()
                num_baldas = db.query(Ubicacion).filter(
                    Ubicacion.tipo == "Balda"
                ).count()
                
                # Calcular stock total
                stock_total = 0
                lotes = db.query(Lote).filter(
                    Lote.estado == EstadoLote.DISPONIBLE
                ).all()
                for lote in lotes:
                    stock_total += lote.cantidad_actual
                
                # Movimientos de hoy
                from datetime import date
                movimientos_hoy = db.query(Movimiento).filter(
                    Movimiento.timestamp >= date.today()
                ).count()
                
                # Alertas (usando AlertaController)
                alertas = AlertaController.calcular_alertas_tiempo_real()
                stats_alertas = AlertaController.get_estadisticas()
                
                num_alertas = stats_alertas['total']
                num_caducando = stats_alertas['alta']  # Alta prioridad (≤30 días)
                num_stock_bajo = stats_alertas['stock_bajo']
                
                # Actualizar tarjetas
                self.card_productos.update_value(str(num_productos))
                self.card_lotes_activos.update_value(str(num_lotes_activos))
                self.card_stock_total.update_value(str(stock_total))
                self.card_alertas.update_value(str(num_alertas))
                self.card_caducando.update_value(str(num_caducando))
                self.card_stock_bajo.update_value(str(num_stock_bajo))
                self.card_movimientos_hoy.update_value(str(movimientos_hoy))
                self.card_ubicaciones.update_value(str(num_baldas))
                
                # Cargar secciones detalladas
                self.load_alerts_detail(stats_alertas)
                self.load_low_stock_products(db)
                self.load_expiring_lots(db)
                self.load_recent_activity(db)
                
        except Exception as e:
            print(f"Error al cargar estadísticas: {e}")
            import traceback
            traceback.print_exc()
    
    def load_alerts_detail(self, stats):
        """Carga el detalle de alertas con barras de progreso"""
        # Limpiar contenedor
        while self.alerts_container.count():
            item = self.alerts_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        total = stats['total']
        
        if total == 0:
            no_alerts = QLabel("✅ No hay alertas activas")
            no_alerts.setStyleSheet("color: #27ae60; background: transparent; font-size: 11pt;")
            self.alerts_container.addWidget(no_alerts)
            return
        
        # Alertas Alta (roja)
        self._add_alert_bar("🔴 Alta prioridad", stats['alta'], total, "#e74c3c")
        
        # Alertas Media (naranja)
        self._add_alert_bar("🟠 Media prioridad", stats['media'], total, "#e67e22")
        
        # Alertas Baja (amarilla)
        self._add_alert_bar("🟡 Baja prioridad", stats['baja'], total, "#f39c12")
    
    def _add_alert_bar(self, label_text, count, total, color):
        """Añade una barra de progreso para un tipo de alerta"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # Label
        label = QLabel(f"{label_text}: {count}")
        label.setMinimumWidth(200)
        label.setStyleSheet("color: #2c3e50; background: transparent; font-size: 10pt;")
        layout.addWidget(label)
        
        # Barra de progreso
        bar = QProgressBar()
        bar.setMaximum(total if total > 0 else 1)
        bar.setValue(count)
        bar.setTextVisible(False)
        bar.setFixedHeight(20)
        bar.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid #dcdcdc;
                border-radius: 5px;
                background-color: #ecf0f1;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 4px;
            }}
        """)
        layout.addWidget(bar)
        
        self.alerts_container.addWidget(container)
    
    def load_low_stock_products(self, db):
        """Carga productos con stock bajo"""
        # Limpiar contenedor
        while self.low_stock_container.count():
            item = self.low_stock_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Obtener todos los productos
        productos = db.query(Producto).all()
        
        # Filtrar los que tienen stock bajo
        productos_bajo_stock = []
        for producto in productos:
            stock_total = producto.get_stock_total()
            stock_minimo = getattr(producto, 'stock_minimo', 10)
            
            if stock_total < stock_minimo:
                productos_bajo_stock.append({
                    'nombre': producto.nombre,
                    'stock': stock_total,
                    'minimo': stock_minimo,
                    'porcentaje': (stock_total / stock_minimo * 100) if stock_minimo > 0 else 0
                })
        
        # Ordenar por porcentaje (más críticos primero)
        productos_bajo_stock.sort(key=lambda x: x['porcentaje'])
        
        # Mostrar top 5
        if not productos_bajo_stock:
            no_items = QLabel("✅ Todos los productos tienen stock suficiente")
            no_items.setStyleSheet("color: #27ae60; background: transparent; font-size: 10pt;")
            self.low_stock_container.addWidget(no_items)
        else:
            for prod in productos_bajo_stock[:5]:
                item = self._create_stock_item(
                    prod['nombre'],
                    prod['stock'],
                    prod['minimo'],
                    prod['porcentaje']
                )
                self.low_stock_container.addWidget(item)
    
    def _create_stock_item(self, nombre, stock, minimo, porcentaje):
        """Crea un item de producto con stock bajo"""
        container = QFrame()
        container.setStyleSheet("""
            QFrame {
                background-color: #fff5e6;
                border-left: 4px solid #f39c12;
                border-radius: 4px;
                padding: 10px;
            }
        """)
        
        layout = QVBoxLayout(container)
        layout.setSpacing(5)
        
        # Nombre del producto
        name_label = QLabel(nombre)
        name_label.setFont(QFont("Arial", 10, QFont.Bold))
        name_label.setStyleSheet("color: #2c3e50; background: transparent;")
        layout.addWidget(name_label)
        
        # Stock info
        stock_text = f"Stock: {stock} / {minimo} unidades ({porcentaje:.0f}%)"
        stock_label = QLabel(stock_text)
        stock_label.setStyleSheet("color: #7f8c8d; background: transparent; font-size: 9pt;")
        layout.addWidget(stock_label)
        
        # Barra de progreso
        bar = QProgressBar()
        bar.setMaximum(minimo if minimo > 0 else 1)
        bar.setValue(stock)
        bar.setTextVisible(False)
        bar.setFixedHeight(8)
        bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 4px;
                background-color: #ecf0f1;
            }
            QProgressBar::chunk {
                background-color: #f39c12;
                border-radius: 4px;
            }
        """)
        layout.addWidget(bar)
        
        return container
    
    def load_expiring_lots(self, db):
        """Carga lotes próximos a caducar"""
        # Limpiar contenedor
        while self.expiring_container.count():
            item = self.expiring_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        from datetime import date
        
        # Obtener lotes disponibles ordenados por caducidad
        lotes = db.query(Lote).filter(
            Lote.estado == EstadoLote.DISPONIBLE,
            Lote.cantidad_actual > 0
        ).order_by(Lote.fecha_caducidad.asc()).limit(5).all()
        
        if not lotes:
            no_items = QLabel("📭 No hay lotes activos")
            no_items.setStyleSheet("color: #7f8c8d; background: transparent; font-size: 10pt;")
            self.expiring_container.addWidget(no_items)
        else:
            for lote in lotes:
                dias = (lote.fecha_caducidad - date.today()).days
                producto = db.query(Producto).filter(Producto.id == lote.producto_id).first()
                
                item = self._create_expiring_item(
                    producto.nombre if producto else "Desconocido",
                    lote.numero_lote,
                    dias,
                    lote.cantidad_actual
                )
                self.expiring_container.addWidget(item)
    
    def _create_expiring_item(self, producto, lote, dias, cantidad):
        """Crea un item de lote próximo a caducar"""
        # Color según días
        if dias < 0:
            color = "#c0392b"
            bg_color = "#fadbd8"
            icon = "🔴"
        elif dias <= 30:
            color = "#e74c3c"
            bg_color = "#fadbd8"
            icon = "🔴"
        elif dias <= 90:
            color = "#e67e22"
            bg_color = "#fef5e7"
            icon = "🟠"
        else:
            color = "#27ae60"
            bg_color = "#eafaf1"
            icon = "✅"
        
        container = QFrame()
        container.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border-left: 4px solid {color};
                border-radius: 4px;
                padding: 10px;
            }}
        """)
        
        layout = QHBoxLayout(container)
        layout.setSpacing(15)
        
        # Info izquierda
        left_layout = QVBoxLayout()
        left_layout.setSpacing(5)
        
        # Producto
        prod_label = QLabel(f"{icon} {producto[:40]}")
        prod_label.setFont(QFont("Arial", 10, QFont.Bold))
        prod_label.setStyleSheet(f"color: {color}; background: transparent;")
        left_layout.addWidget(prod_label)
        
        # Lote
        lote_label = QLabel(f"Lote: {lote} • {cantidad} unidades")
        lote_label.setStyleSheet("color: #7f8c8d; background: transparent; font-size: 9pt;")
        left_layout.addWidget(lote_label)
        
        layout.addLayout(left_layout, 1)
        
        # Días a la derecha
        dias_text = f"{dias} días" if dias >= 0 else "CADUCADO"
        dias_label = QLabel(dias_text)
        dias_label.setFont(QFont("Arial", 12, QFont.Bold))
        dias_label.setStyleSheet(f"color: {color}; background: transparent;")
        dias_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        layout.addWidget(dias_label)
        
        return container
    
    def load_recent_activity(self, db):
        """Carga actividad reciente"""
        # Limpiar contenedor
        while self.activity_container.count():
            item = self.activity_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Obtener últimos 5 movimientos
        movimientos = db.query(Movimiento).order_by(
            Movimiento.timestamp.desc()
        ).limit(5).all()
        
        if not movimientos:
            no_items = QLabel("📭 No hay actividad reciente")
            no_items.setStyleSheet("color: #7f8c8d; background: transparent; font-size: 10pt;")
            self.activity_container.addWidget(no_items)
        else:
            for mov in movimientos:
                item = self._create_activity_item(mov, db)
                self.activity_container.addWidget(item)
    
    def _create_activity_item(self, movimiento, db):
        """Crea un item de actividad"""
        # Color según tipo
        tipo = movimiento.tipo_movimiento.value
        if tipo == "Entrada":
            color = "#27ae60"
            icon = "📥"
        elif tipo == "Salida":
            color = "#e74c3c"
            icon = "📤"
        elif tipo == "Transferencia":
            color = "#3498db"
            icon = "🔄"
        else:  # Ajuste
            color = "#f39c12"
            icon = "⚙️"
        
        container = QFrame()
        container.setStyleSheet(f"""
            QFrame {{
                background-color: #f8f9fa;
                border-left: 4px solid {color};
                border-radius: 4px;
                padding: 10px;
            }}
        """)
        
        layout = QHBoxLayout(container)
        layout.setSpacing(15)
        
        # Fecha y hora
        fecha_str = movimiento.timestamp.strftime("%d/%m %H:%M")
        fecha_label = QLabel(fecha_str)
        fecha_label.setFont(QFont("Arial", 9))
        fecha_label.setStyleSheet("color: #7f8c8d; background: transparent;")
        fecha_label.setMinimumWidth(80)
        layout.addWidget(fecha_label)
        
        # Descripción
        lote = db.query(Lote).filter(Lote.id == movimiento.lote_id).first()
        if lote:
            producto = db.query(Producto).filter(Producto.id == lote.producto_id).first()
            desc = f"{icon} {tipo}: {producto.nombre[:30]} - Lote {lote.numero_lote} ({movimiento.cantidad} unid)"
        else:
            desc = f"{icon} {tipo}: {movimiento.cantidad} unidades"
        
        desc_label = QLabel(desc)
        desc_label.setStyleSheet(f"color: {color}; background: transparent; font-size: 10pt;")
        layout.addWidget(desc_label, 1)
        
        return container
    
    def refresh(self):
        """Refresca todos los datos del dashboard"""
        self.load_statistics()
