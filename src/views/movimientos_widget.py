"""
Movimientos Widget - Gestión de movimientos

Vista principal para gestión de movimientos con tabla y acciones
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QComboBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QCursor, QColor

from ..controllers.movimiento_controller import MovimientoController
from ..controllers.session_manager import session_manager
from .movimiento_form_dialog import MovimientoFormDialog
from ..utils.constants import TipoMovimiento


class MovimientosWidget(QWidget):
    """
    Widget de gestión de movimientos
    
    Permite listar y registrar movimientos de stock
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.load_movimientos()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # ====================================================================
        # HEADER
        # ====================================================================
        
        header_layout = QHBoxLayout()
        
        title = QLabel("📋 Gestión de Movimientos")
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
        self.search_input.setPlaceholderText("🔍 Buscar por lote, ubicación o usuario...")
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
        self.search_input.setMaximumWidth(300)
        self.search_input.textChanged.connect(self.filter_movimientos)
        toolbar_layout.addWidget(self.search_input)
        
        # Filtro por tipo
        self.tipo_filter = QComboBox()
        self.tipo_filter.addItem("Todos los tipos", None)
        self.tipo_filter.addItem("📥 Entradas", "Entrada")
        self.tipo_filter.addItem("📤 Salidas", "Salida")
        self.tipo_filter.addItem("🔄 Transferencias", "Transferencia")
        self.tipo_filter.addItem("⚙️ Ajustes", "Ajuste")
        self.tipo_filter.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 2px solid #dcdcdc;
                border-radius: 5px;
                font-size: 10pt;
            }
        """)
        self.tipo_filter.currentIndexChanged.connect(self.filter_movimientos)
        toolbar_layout.addWidget(self.tipo_filter)
        
        toolbar_layout.addStretch()
        
        # Botón nuevo movimiento
        new_mov_btn = QPushButton("➕ Registrar Movimiento")
        new_mov_btn.setStyleSheet("""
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
        new_mov_btn.setCursor(QCursor(Qt.PointingHandCursor))
        new_mov_btn.clicked.connect(self.create_movimiento)
        
        # Deshabilitar si no tiene permisos
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            new_mov_btn.setEnabled(False)
            new_mov_btn.setToolTip("Solo Admin y Farmacia pueden registrar movimientos")
        
        toolbar_layout.addWidget(new_mov_btn)
        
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
        refresh_btn.clicked.connect(self.load_movimientos)
        toolbar_layout.addWidget(refresh_btn)
        
        layout.addLayout(toolbar_layout)
        
        # ====================================================================
        # TABLA
        # ====================================================================
        
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Fecha/Hora", "Tipo", "Lote", "Cantidad", "Origen", "Destino", "Usuario", "Motivo"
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
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # Fecha
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Tipo
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Lote
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Cantidad
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Origen
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Destino
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)  # Usuario
        header.setSectionResizeMode(7, QHeaderView.Stretch)           # Motivo
        
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setAlternatingRowColors(True)
        
        # Doble click para ver detalles
        self.table.doubleClicked.connect(self.view_movimiento_details)
        
        layout.addWidget(self.table)
        
        # ====================================================================
        # FOOTER
        # ====================================================================
        
        self.status_label = QLabel()
        self.status_label.setStyleSheet("color: #7f8c8d; font-size: 10pt;")
        layout.addWidget(self.status_label)
    
    def load_movimientos(self):
        """Carga los movimientos en la tabla"""
        try:
            movimientos = MovimientoController.get_all_movimientos()
            
            self.all_movimientos = movimientos  # Guardar para filtros
            self.display_movimientos(movimientos)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cargar movimientos: {str(e)}")
    
    def display_movimientos(self, movimientos):
        """Muestra movimientos en la tabla"""
        self.table.setRowCount(0)
        
        for mov in movimientos:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # Fecha/Hora
            self.table.setItem(row, 0, QTableWidgetItem(mov['timestamp']))
            
            # Tipo con icono
            tipo = mov['tipo_movimiento']
            icono = {
                'Entrada': '📥',
                'Salida': '📤',
                'Transferencia': '🔄',
                'Ajuste': '⚙️'
            }.get(tipo, '')
            tipo_item = QTableWidgetItem(f"{icono} {tipo}")
            
            # Color según tipo
            if tipo == "Entrada":
                tipo_item.setBackground(QColor(46, 204, 113))
                tipo_item.setForeground(QColor(255, 255, 255))
            elif tipo == "Salida":
                tipo_item.setBackground(QColor(231, 76, 60))
                tipo_item.setForeground(QColor(255, 255, 255))
            elif tipo == "Transferencia":
                tipo_item.setBackground(QColor(52, 152, 219))
                tipo_item.setForeground(QColor(255, 255, 255))
            elif tipo == "Ajuste":
                tipo_item.setBackground(QColor(241, 196, 15))
            
            self.table.setItem(row, 1, tipo_item)
            
            # Lote
            self.table.setItem(row, 2, QTableWidgetItem(mov['numero_lote']))
            
            # Cantidad
            self.table.setItem(row, 3, QTableWidgetItem(str(mov['cantidad'])))
            
            # Origen
            self.table.setItem(row, 4, QTableWidgetItem(mov['ubicacion_origen']))
            
            # Destino
            self.table.setItem(row, 5, QTableWidgetItem(mov['ubicacion_destino']))
            
            # Usuario
            self.table.setItem(row, 6, QTableWidgetItem(mov['usuario']))
            
            # Motivo
            self.table.setItem(row, 7, QTableWidgetItem(mov['motivo']))
        
        # Actualizar estadísticas
        total = len(movimientos)
        entradas = sum(1 for m in movimientos if m['tipo_movimiento'] == 'Entrada')
        salidas = sum(1 for m in movimientos if m['tipo_movimiento'] == 'Salida')
        
        self.status_label.setText(
            f"Total: {total} movimientos | "
            f"📥 {entradas} entradas | "
            f"📤 {salidas} salidas"
        )
    
    def filter_movimientos(self):
        """Filtra movimientos por búsqueda y tipo"""
        if not hasattr(self, 'all_movimientos'):
            return
        
        search_text = self.search_input.text().lower()
        tipo_filter = self.tipo_filter.currentData()
        
        filtered = []
        for mov in self.all_movimientos:
            # Filtro por tipo
            if tipo_filter and mov['tipo_movimiento'] != tipo_filter:
                continue
            
            # Filtro por búsqueda
            if search_text:
                if not (
                    search_text in mov['numero_lote'].lower() or
                    search_text in mov['ubicacion_origen'].lower() or
                    search_text in mov['ubicacion_destino'].lower() or
                    search_text in mov['usuario'].lower()
                ):
                    continue
            
            filtered.append(mov)
        
        self.display_movimientos(filtered)
    
    def create_movimiento(self):
        """Abre diálogo para registrar movimiento"""
        dialog = MovimientoFormDialog(parent=self)
        if dialog.exec():
            self.load_movimientos()
    
    def view_movimiento_details(self):
        """Muestra detalles del movimiento seleccionado"""
        row = self.table.currentRow()
        if row < 0:
            return
        
        # Obtener datos de la fila
        timestamp = self.table.item(row, 0).text()
        tipo = self.table.item(row, 1).text()
        lote = self.table.item(row, 2).text()
        cantidad = self.table.item(row, 3).text()
        origen = self.table.item(row, 4).text()
        destino = self.table.item(row, 5).text()
        usuario = self.table.item(row, 6).text()
        motivo = self.table.item(row, 7).text()
        
        # Buscar observaciones en datos originales
        observaciones = "-"
        if hasattr(self, 'all_movimientos'):
            for mov in self.all_movimientos:
                if mov['timestamp'] == timestamp and mov['numero_lote'] == lote:
                    observaciones = mov.get('observaciones', '-')
                    break
        
        details = f"""
<b>Fecha/Hora:</b> {timestamp}<br>
<b>Tipo:</b> {tipo}<br>
<b>Lote:</b> {lote}<br>
<b>Cantidad:</b> {cantidad}<br>
<b>Origen:</b> {origen}<br>
<b>Destino:</b> {destino}<br>
<b>Usuario:</b> {usuario}<br>
<b>Motivo:</b> {motivo}<br>
<b>Observaciones:</b> {observaciones}
        """
        
        QMessageBox.information(
            self,
            "Detalles del Movimiento",
            details
        )
