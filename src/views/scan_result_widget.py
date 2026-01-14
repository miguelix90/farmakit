"""
Scan Result Widget - Muestra resultados del escaneo

Muestra información del producto si existe, o formulario si no existe
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QMessageBox, QFrame, QScrollArea, QTableWidget,
    QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QCursor, QColor

from ..database.connection import DatabaseSession
from ..models import Producto, Lote, Ubicacion
from ..utils.constants import EstadoLote
from .product_form_dialog import ProductFormDialog
from .lote_form_dialog import LoteFormDialog


class ScanResultWidget(QWidget):
    """
    Widget de resultados del escaneo
    
    Muestra información del producto o formulario de creación
    """
    
    # Señal para volver al escaneo
    back_to_scanner = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_code = None
        self.current_product = None
        self.setup_ui()
    
    def setup_ui(self):
        """Configura la interfaz"""
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: #f5f5f5; border: none; }")
        
        # Contenedor
        content = QWidget()
        content.setStyleSheet("background: #f5f5f5;")
        
        self.main_layout = QVBoxLayout(content)
        self.main_layout.setSpacing(20)
        self.main_layout.setContentsMargins(30, 30, 30, 30)
        
        # ====================================================================
        # HEADER
        # ====================================================================
        
        header_layout = QHBoxLayout()
        
        self.title = QLabel("📦 Resultado del Escaneo")
        self.title.setFont(QFont("Arial", 18, QFont.Bold))
        self.title.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(self.title)
        
        header_layout.addStretch()
        
        back_btn = QPushButton("← Volver a Escanear")
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 11pt;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #7f8c8d; }
        """)
        back_btn.setCursor(QCursor(Qt.PointingHandCursor))
        back_btn.clicked.connect(self.back_to_scanner.emit)
        header_layout.addWidget(back_btn)
        
        self.main_layout.addLayout(header_layout)
        
        # Contenedor dinámico (se llenará según el resultado)
        self.content_container = QVBoxLayout()
        self.main_layout.addLayout(self.content_container)
        
        self.main_layout.addStretch()
        
        # Configurar scroll
        scroll.setWidget(content)
        
        # Layout principal
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(scroll)
    
    def show_result(self, code_data: dict):
        """
        Muestra el resultado del escaneo
        
        Args:
            code_data: {'type': str, 'data': str}
        """
        self.current_code = code_data
        
        # Limpiar contenido anterior
        while self.content_container.count():
            item = self.content_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Buscar producto por EAN
        with DatabaseSession() as db:
            self.current_product = db.query(Producto).filter(
                Producto.ean == code_data['data']
            ).first()
            
            if self.current_product:
                self._show_product_found()
            else:
                self._show_product_not_found()
    
    def _show_product_found(self):
        """Muestra información del producto encontrado"""
        with DatabaseSession() as db:
            # Refrescar producto
            producto = db.query(Producto).filter(Producto.id == self.current_product.id).first()
            
            # ================================================================
            # INFO DEL CÓDIGO
            # ================================================================
            
            code_frame = self._create_info_frame(
                "✅ Código Encontrado",
                f"Tipo: {self.current_code['type']} | Código: {self.current_code['data']}",
                "#27ae60"
            )
            self.content_container.addWidget(code_frame)
            
            # ================================================================
            # INFO DEL PRODUCTO
            # ================================================================
            
            product_frame = QFrame()
            product_frame.setStyleSheet("""
                QFrame {
                    background-color: white;
                    border: 1px solid #dcdcdc;
                    border-radius: 8px;
                    padding: 20px;
                }
            """)
            
            product_layout = QVBoxLayout(product_frame)
            product_layout.setSpacing(10)
            
            # Título
            title = QLabel(f"📦 {producto.nombre}")
            title.setFont(QFont("Arial", 16, QFont.Bold))
            title.setStyleSheet("color: #2c3e50;")
            product_layout.addWidget(title)
            
            # Información
            info_text = f"""
<b>Laboratorio:</b> {producto.laboratorio or 'N/A'}<br>
<b>Forma Farmacéutica:</b> {producto.forma_farmaceutica or 'N/A'}<br>
<b>Código ATC:</b> {producto.codigo_atc or 'N/A'}<br>
<b>Dosis:</b> {producto.dosis or 'N/A'}<br>
<b>Código Nacional:</b> {producto.codigo_nacional or 'N/A'}<br>
<b>EAN:</b> {producto.ean or 'N/A'}<br>
<b>Stock Mínimo:</b> {getattr(producto, 'stock_minimo', 10)} unidades
            """
            
            info_label = QLabel(info_text)
            info_label.setStyleSheet("color: #34495e; font-size: 10pt; line-height: 1.5;")
            product_layout.addWidget(info_label)
            
            self.content_container.addWidget(product_frame)
            
            # ================================================================
            # ESTADÍSTICAS DE STOCK
            # ================================================================
            
            stock_total = producto.get_stock_total()
            num_lotes = producto.get_num_lotes_activos()
            
            stats_layout = QHBoxLayout()
            stats_layout.setSpacing(15)
            
            # Stock total
            stock_card = self._create_stat_card("📊", "Stock Total", str(stock_total), "#3498db")
            stats_layout.addWidget(stock_card)
            
            # Lotes activos
            lotes_card = self._create_stat_card("🏷️", "Lotes Activos", str(num_lotes), "#9b59b6")
            stats_layout.addWidget(lotes_card)
            
            self.content_container.addLayout(stats_layout)
            
            # ================================================================
            # LOTES DISPONIBLES
            # ================================================================
            
            lotes_title = QLabel("🏷️ Lotes Disponibles")
            lotes_title.setFont(QFont("Arial", 14, QFont.Bold))
            lotes_title.setStyleSheet("color: #2c3e50; margin-top: 10px;")
            self.content_container.addWidget(lotes_title)
            
            # CAMBIO: Mostrar TODOS los lotes que no estén agotados o eliminados
            lotes = db.query(Lote).filter(
                Lote.producto_id == producto.id
            ).all()
            
            # Filtrar en Python para excluir solo agotados
            lotes_activos = [l for l in lotes if l.cantidad_actual > 0]
            
            if lotes_activos:
                lotes_table = self._create_lotes_table(lotes_activos, db)
                self.content_container.addWidget(lotes_table)
            else:
                no_lotes = QLabel("⚠️ No hay lotes disponibles para este producto")
                no_lotes.setStyleSheet("""
                    color: #e67e22;
                    font-size: 11pt;
                    padding: 15px;
                    background-color: #fef5e7;
                    border-radius: 5px;
                """)
                self.content_container.addWidget(no_lotes)
            
            # ================================================================
            # BOTONES DE ACCIÓN
            # ================================================================
            
            # IMPORTANTE: Guardar el ID ANTES de cerrar la sesión
            producto_id = producto.id
            
            actions_layout = QHBoxLayout()
            actions_layout.setSpacing(15)
            
            add_lote_btn = QPushButton("➕ Añadir Nuevo Lote")
            add_lote_btn.setStyleSheet("""
                QPushButton {
                    background-color: #27ae60;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    padding: 15px 30px;
                    font-size: 12pt;
                    font-weight: bold;
                }
                QPushButton:hover { background-color: #229954; }
            """)
            add_lote_btn.setCursor(QCursor(Qt.PointingHandCursor))
            add_lote_btn.clicked.connect(lambda: self.add_new_lote(producto_id))
            actions_layout.addWidget(add_lote_btn)
            
            edit_product_btn = QPushButton("✏️ Editar Producto")
            edit_product_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    padding: 15px 30px;
                    font-size: 12pt;
                    font-weight: bold;
                }
                QPushButton:hover { background-color: #2980b9; }
            """)
            edit_product_btn.setCursor(QCursor(Qt.PointingHandCursor))
            edit_product_btn.clicked.connect(lambda: self.edit_product(producto_id))
            actions_layout.addWidget(edit_product_btn)
            
            self.content_container.addLayout(actions_layout)
    
    def _show_product_not_found(self):
        """Muestra formulario para crear producto"""
        # Info del código
        code_frame = self._create_info_frame(
            "❌ Producto No Encontrado",
            f"Tipo: {self.current_code['type']} | Código: {self.current_code['data']}",
            "#e74c3c"
        )
        self.content_container.addWidget(code_frame)
        
        # Mensaje
        message_frame = QFrame()
        message_frame.setStyleSheet("""
            QFrame {
                background-color: #fef5e7;
                border-left: 4px solid #f39c12;
                border-radius: 5px;
                padding: 20px;
            }
        """)
        
        message_layout = QVBoxLayout(message_frame)
        message_layout.setSpacing(15)
        
        message_title = QLabel("⚠️ Este producto no está registrado en el sistema")
        message_title.setFont(QFont("Arial", 14, QFont.Bold))
        message_title.setStyleSheet("color: #d68910; background: transparent;")
        message_layout.addWidget(message_title)
        
        message_text = QLabel(
            f"El código <b>{self.current_code['data']}</b> no se encontró en la base de datos.<br><br>"
            "Puedes crear este producto ahora y el código EAN se asignará automáticamente."
        )
        message_text.setStyleSheet("color: #7f8c8d; font-size: 11pt; background: transparent;")
        message_text.setWordWrap(True)
        message_layout.addWidget(message_text)
        
        self.content_container.addWidget(message_frame)
        
        # Botón crear
        create_btn = QPushButton("➕ Crear Nuevo Producto")
        create_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 20px 40px;
                font-size: 14pt;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #229954; }
        """)
        create_btn.setCursor(QCursor(Qt.PointingHandCursor))
        create_btn.clicked.connect(self.create_new_product)
        self.content_container.addWidget(create_btn, alignment=Qt.AlignCenter)
    
    def _create_info_frame(self, title: str, text: str, color: str):
        """Crea un frame de información"""
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-left: 4px solid {color};
                border-radius: 5px;
                padding: 15px;
            }}
        """)
        
        layout = QVBoxLayout(frame)
        layout.setSpacing(5)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 12, QFont.Bold))
        title_label.setStyleSheet(f"color: {color}; background: transparent;")
        layout.addWidget(title_label)
        
        text_label = QLabel(text)
        text_label.setStyleSheet("color: #7f8c8d; font-size: 10pt; background: transparent;")
        layout.addWidget(text_label)
        
        return frame
    
    def _create_stat_card(self, icon: str, title: str, value: str, color: str):
        """Crea una tarjeta de estadística pequeña"""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border: 2px solid {color};
                border-radius: 8px;
                padding: 15px;
            }}
        """)
        card.setMinimumWidth(150)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(5)
        layout.setAlignment(Qt.AlignCenter)
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 24))
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("background: transparent; border: none;")
        layout.addWidget(icon_label)
        
        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 20, QFont.Bold))
        value_label.setAlignment(Qt.AlignCenter)
        value_label.setStyleSheet(f"color: {color}; background: transparent; border: none;")
        layout.addWidget(value_label)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 9))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #7f8c8d; background: transparent; border: none;")
        layout.addWidget(title_label)
        
        return card
    
    def _create_lotes_table(self, lotes, db):
        """Crea tabla de lotes"""
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["Número Lote", "Ubicación", "Cantidad", "Caducidad", "Estado"])
        
        table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #dcdcdc;
                border-radius: 5px;
                gridline-color: #ecf0f1;
            }
            QTableWidget::item { padding: 8px; }
            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)
        
        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        
        table.verticalHeader().setVisible(False)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setAlternatingRowColors(True)
        
        table.setRowCount(len(lotes))
        
        for row, lote in enumerate(lotes):
            # Número lote
            table.setItem(row, 0, QTableWidgetItem(lote.numero_lote))
            
            # Ubicación
            ubicacion = db.query(Ubicacion).filter(Ubicacion.id == lote.ubicacion_id).first()
            table.setItem(row, 1, QTableWidgetItem(ubicacion.codigo if ubicacion else "N/A"))
            
            # Cantidad
            table.setItem(row, 2, QTableWidgetItem(str(lote.cantidad_actual)))
            
            # Caducidad
            from datetime import date
            dias = (lote.fecha_caducidad - date.today()).days
            fecha_text = f"{lote.fecha_caducidad.strftime('%d/%m/%Y')} ({dias} días)"
            table.setItem(row, 3, QTableWidgetItem(fecha_text))
            
            # Estado
            estado_item = QTableWidgetItem(lote.estado.value)
            if dias <= 30:
                estado_item.setBackground(QColor(231, 76, 60))
                estado_item.setForeground(QColor(255, 255, 255))
            elif dias <= 90:
                estado_item.setBackground(QColor(230, 126, 34))
                estado_item.setForeground(QColor(255, 255, 255))
            table.setItem(row, 4, estado_item)
        
        # ALTURA DINÁMICA: 50px header + 40px por fila (mínimo 150px, máximo 400px)
        altura_calculada = 50 + (len(lotes) * 40)
        altura_final = max(150, min(altura_calculada, 400))
        table.setMinimumHeight(altura_final)
        table.setMaximumHeight(400)
        
        return table
    
    def add_new_lote(self, producto_id):
        """Añade un nuevo lote al producto"""
        dialog = LoteFormDialog(producto_id=producto_id, parent=self)
        if dialog.exec():
            QMessageBox.information(self, "Éxito", "Lote añadido correctamente")
            # Recargar resultados
            self.show_result(self.current_code)
    
    def edit_product(self, producto_id):
        """Edita el producto"""
        dialog = ProductFormDialog(product_id=producto_id, parent=self)
        if dialog.exec():
            QMessageBox.information(self, "Éxito", "Producto actualizado correctamente")
            # Recargar resultados
            self.show_result(self.current_code)
    
    def create_new_product(self):
        """Crea un nuevo producto con el EAN escaneado"""
        dialog = ProductFormDialog(ean=self.current_code['data'], parent=self)
        if dialog.exec():
            QMessageBox.information(
                self,
                "Éxito",
                "Producto creado correctamente.\n\n¿Deseas añadir un lote ahora?"
            )
            # Recargar resultados
            self.show_result(self.current_code)
