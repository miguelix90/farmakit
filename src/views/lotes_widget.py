"""
Lotes Widget - Gestión de lotes

Vista principal para gestión de lotes con tabla y acciones
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QMenu, QInputDialog
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QCursor, QColor

from ..controllers.lote_controller import LoteController
from ..controllers.session_manager import session_manager
from .lote_form_dialog import LoteFormDialog


class LotesWidget(QWidget):
    """
    Widget de gestión de lotes
    
    Permite listar, crear y gestionar lotes
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.load_lotes()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # ====================================================================
        # HEADER
        # ====================================================================
        
        header_layout = QHBoxLayout()
        
        title = QLabel("🏷️ Gestión de Lotes")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # ====================================================================
        # TOOLBAR
        # ====================================================================
        
        toolbar_layout = QHBoxLayout()
        
        # Búsqueda
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Buscar por número, producto o ubicación...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #dcdcdc;
                border-radius: 5px;
                font-size: 10pt;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        self.search_input.setMaximumWidth(350)
        self.search_input.textChanged.connect(self.filter_lotes)
        toolbar_layout.addWidget(self.search_input)
        
        toolbar_layout.addStretch()
        
        # Botón nuevo lote
        new_lote_btn = QPushButton("➕ Nuevo Lote")
        new_lote_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 11pt;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        new_lote_btn.setCursor(QCursor(Qt.PointingHandCursor))
        new_lote_btn.clicked.connect(self.create_lote)
        
        # Deshabilitar si no tiene permisos
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            new_lote_btn.setEnabled(False)
            new_lote_btn.setToolTip("Solo Admin y Farmacia pueden crear lotes")
        
        toolbar_layout.addWidget(new_lote_btn)
        
        # Botón actualizar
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
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        refresh_btn.setCursor(QCursor(Qt.PointingHandCursor))
        refresh_btn.clicked.connect(self.load_lotes)
        toolbar_layout.addWidget(refresh_btn)
        
        layout.addLayout(toolbar_layout)
        
        # ====================================================================
        # TABLA
        # ====================================================================
        
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Número Lote", "Producto", "Ubicación", "Cantidad", "Caducidad", "Días", "Estado", "Acciones"
        ])
        
        # Configurar tabla
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #dcdcdc;
                border-radius: 5px;
                gridline-color: #ecf0f1;
            }
            QTableWidget::item {
                padding: 10px;
            }
            QTableWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 12px;
                border: none;
                font-weight: bold;
            }
        """)
        
        # Ajustar columnas
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # Número
        header.setSectionResizeMode(1, QHeaderView.Stretch)           # Producto
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Ubicación
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Cantidad
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Caducidad
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Días
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)  # Estado
        header.setSectionResizeMode(7, QHeaderView.ResizeToContents)  # Acciones
        
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
        # ====================================================================
        # FOOTER
        # ====================================================================
        
        self.status_label = QLabel()
        self.status_label.setStyleSheet("color: #7f8c8d; font-size: 10pt;")
        layout.addWidget(self.status_label)
    
    def load_lotes(self):
        """Carga los lotes en la tabla"""
        try:
            lotes = LoteController.get_all_lotes()
            
            self.table.setRowCount(0)
            
            for lote in lotes:
                row = self.table.rowCount()
                self.table.insertRow(row)
                
                # Número Lote
                self.table.setItem(row, 0, QTableWidgetItem(lote['numero_lote']))
                
                # Producto
                self.table.setItem(row, 1, QTableWidgetItem(lote['nombre_producto']))
                
                # Ubicación
                self.table.setItem(row, 2, QTableWidgetItem(lote['codigo_ubicacion']))
                
                # Cantidad
                cantidad_text = f"{lote['cantidad_actual']}/{lote['cantidad_inicial']}"
                self.table.setItem(row, 3, QTableWidgetItem(cantidad_text))
                
                # Fecha Caducidad
                self.table.setItem(row, 4, QTableWidgetItem(lote['fecha_caducidad']))
                
                # Días hasta caducidad
                dias = lote['dias_hasta_caducidad']
                dias_item = QTableWidgetItem(str(dias))
                
                # Color según días
                if dias < 0:
                    dias_item.setBackground(QColor(231, 76, 60))  # Rojo
                    dias_item.setForeground(QColor(255, 255, 255))
                elif dias <= 30:
                    dias_item.setBackground(QColor(230, 126, 34))  # Naranja
                    dias_item.setForeground(QColor(255, 255, 255))
                elif dias <= 90:
                    dias_item.setBackground(QColor(241, 196, 15))  # Amarillo
                
                self.table.setItem(row, 5, dias_item)
                
                # Estado
                estado = lote['estado']
                estado_item = QTableWidgetItem(estado)
                
                # Color según estado
                if estado == "Caducado":
                    estado_item.setBackground(QColor(231, 76, 60))
                    estado_item.setForeground(QColor(255, 255, 255))
                elif estado == "ProximoACaducar":
                    estado_item.setBackground(QColor(241, 196, 15))
                    estado = "Próximo a Caducar"
                    estado_item.setText(estado)
                elif estado == "Agotado":
                    estado_item.setBackground(QColor(149, 165, 166))
                    estado_item.setForeground(QColor(255, 255, 255))
                elif estado == "Disponible":
                    estado_item.setBackground(QColor(46, 204, 113))
                    estado_item.setForeground(QColor(255, 255, 255))
                
                self.table.setItem(row, 6, estado_item)
                
                # Botón de acciones
                actions_btn = QPushButton("⚙️ Acciones")
                actions_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #95a5a6;
                        color: white;
                        border: none;
                        border-radius: 3px;
                        padding: 5px 10px;
                    }
                    QPushButton:hover {
                        background-color: #7f8c8d;
                    }
                """)
                actions_btn.setCursor(QCursor(Qt.PointingHandCursor))
                actions_btn.clicked.connect(lambda checked, l=lote: self.show_actions_menu(l))
                self.table.setCellWidget(row, 7, actions_btn)
            
            # Actualizar estadísticas
            total = len(lotes)
            disponibles = sum(1 for l in lotes if l['estado'] == 'Disponible')
            proximos = sum(1 for l in lotes if l['estado'] == 'ProximoACaducar')
            caducados = sum(1 for l in lotes if l['estado'] == 'Caducado')
            
            self.status_label.setText(
                f"Total: {total} lotes | "
                f"✅ {disponibles} disponibles | "
                f"⚠️ {proximos} próximos a caducar | "
                f"❌ {caducados} caducados"
            )
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cargar lotes: {str(e)}")
    
    def filter_lotes(self, search_text):
        """Filtra lotes por texto de búsqueda"""
        for row in range(self.table.rowCount()):
            numero = self.table.item(row, 0).text().lower()
            producto = self.table.item(row, 1).text().lower()
            ubicacion = self.table.item(row, 2).text().lower()
            search = search_text.lower()
            
            # Mostrar/ocultar fila según coincida
            if search in numero or search in producto or search in ubicacion:
                self.table.setRowHidden(row, False)
            else:
                self.table.setRowHidden(row, True)
    
    def show_actions_menu(self, lote):
        """Muestra menú de acciones para un lote"""
        menu = QMenu(self)
        
        # Ver detalles
        view_action = menu.addAction("👁️ Ver Detalles")
        view_action.triggered.connect(lambda: self.view_lote(lote))
        
        # Ajustar cantidad
        adjust_action = menu.addAction("📊 Ajustar Cantidad")
        adjust_action.triggered.connect(lambda: self.adjust_cantidad(lote))
        
        # Eliminar
        menu.addSeparator()
        delete_action = menu.addAction("🗑️ Eliminar")
        delete_action.triggered.connect(lambda: self.delete_lote(lote))
        
        # Deshabilitar acciones según permisos
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            adjust_action.setEnabled(False)
        
        if not session_manager.is_admin():
            delete_action.setEnabled(False)
        
        # Mostrar menú
        menu.exec(QCursor.pos())
    
    def create_lote(self):
        """Abre diálogo para crear lote"""
        dialog = LoteFormDialog(parent=self)
        if dialog.exec():
            self.load_lotes()
    
    def view_lote(self, lote):
        """Muestra detalles del lote"""
        details = f"""
<b>Número Lote:</b> {lote['numero_lote']}<br>
<b>Producto:</b> {lote['nombre_producto']}<br>
<b>Ubicación:</b> {lote['codigo_ubicacion']}<br>
<b>Cantidad Actual:</b> {lote['cantidad_actual']} / {lote['cantidad_inicial']}<br>
<b>Fecha Caducidad:</b> {lote['fecha_caducidad']}<br>
<b>Días hasta caducidad:</b> {lote['dias_hasta_caducidad']}<br>
<b>Estado:</b> {lote['estado']}
        """
        
        QMessageBox.information(
            self,
            f"Detalles: {lote['numero_lote']}",
            details
        )
    
    def adjust_cantidad(self, lote):
        """Ajusta la cantidad de un lote"""
        try:
            cantidad_actual = lote['cantidad_actual']
            cantidad_max = lote['cantidad_inicial']
            
            nueva_cantidad, ok = QInputDialog.getInt(
                self,
                "Ajustar Cantidad",
                f"Cantidad actual: {cantidad_actual}\n"
                f"Cantidad máxima: {cantidad_max}\n\n"
                "Nueva cantidad:",
                cantidad_actual,
                0,
                cantidad_max,
                1
            )
            
            if ok and nueva_cantidad != cantidad_actual:
                success, message = LoteController.update_lote_cantidad(
                    lote['id'],
                    nueva_cantidad
                )
                
                if success:
                    QMessageBox.information(self, "Éxito", message)
                    self.load_lotes()
                else:
                    QMessageBox.warning(self, "Error", message)
                    
        except PermissionError as e:
            QMessageBox.critical(self, "Error de Permisos", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al ajustar cantidad: {str(e)}")
    
    def delete_lote(self, lote):
        """Elimina un lote"""
        try:
            reply = QMessageBox.question(
                self,
                "Confirmar Eliminación",
                f"¿Está seguro de eliminar el lote '{lote['numero_lote']}'?\n\n"
                "Esta acción no se puede deshacer.",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                success, message = LoteController.delete_lote(lote['id'])
                
                if success:
                    QMessageBox.information(self, "Éxito", "Lote eliminado correctamente")
                    self.load_lotes()
                else:
                    QMessageBox.warning(self, "Error", message)
                    
        except PermissionError as e:
            QMessageBox.critical(self, "Error de Permisos", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al eliminar lote: {str(e)}")
