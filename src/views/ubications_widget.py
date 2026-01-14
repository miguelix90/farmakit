"""
Ubications Widget - Gestión de ubicaciones

Vista principal para gestión de ubicaciones con tabla y acciones CRUD
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QMenu
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QCursor

from ..controllers.ubicacion_controller import UbicacionController
from ..controllers.session_manager import session_manager
from .ubicacion_form_dialog import UbicacionFormDialog


class UbicationsWidget(QWidget):
    """
    Widget de gestión de ubicaciones
    
    Permite listar, crear, editar y eliminar ubicaciones
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.load_ubicaciones()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # ====================================================================
        # HEADER
        # ====================================================================
        
        header_layout = QHBoxLayout()
        
        title = QLabel("📍 Gestión de Ubicaciones")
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
        self.search_input.setPlaceholderText("🔍 Buscar por nombre o código...")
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
        self.search_input.textChanged.connect(self.filter_ubicaciones)
        toolbar_layout.addWidget(self.search_input)
        
        toolbar_layout.addStretch()
        
        # Botón nueva ubicación
        new_ubicacion_btn = QPushButton("➕ Nueva Ubicación")
        new_ubicacion_btn.setStyleSheet("""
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
        new_ubicacion_btn.setCursor(QCursor(Qt.PointingHandCursor))
        new_ubicacion_btn.clicked.connect(self.create_ubicacion)
        
        # Deshabilitar si no tiene permisos
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            new_ubicacion_btn.setEnabled(False)
            new_ubicacion_btn.setToolTip("Solo Admin y Farmacia pueden crear ubicaciones")
        
        toolbar_layout.addWidget(new_ubicacion_btn)
        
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
        refresh_btn.clicked.connect(self.load_ubicaciones)
        toolbar_layout.addWidget(refresh_btn)
        
        layout.addLayout(toolbar_layout)
        
        # ====================================================================
        # TABLA
        # ====================================================================
        
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Código", "Nombre", "Tipo", "Ubicación Padre", "Capacidad", "Acciones"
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
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # Código
        header.setSectionResizeMode(1, QHeaderView.Stretch)           # Nombre
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Tipo
        header.setSectionResizeMode(3, QHeaderView.Stretch)           # Padre
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Capacidad
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Acciones
        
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
    
    def load_ubicaciones(self):
        """Carga las ubicaciones en la tabla"""
        try:
            ubicaciones = UbicacionController.get_all_ubicaciones()
            
            self.table.setRowCount(0)
            
            for ubicacion in ubicaciones:
                row = self.table.rowCount()
                self.table.insertRow(row)
                
                # Código
                self.table.setItem(row, 0, QTableWidgetItem(ubicacion['codigo']))
                
                # Nombre con icono según tipo
                tipo = ubicacion['tipo']
                icono = "🏠" if tipo == "Habitacion" else "📚" if tipo == "Repisa" else "📦"
                nombre_item = QTableWidgetItem(f"{icono} {ubicacion['nombre']}")
                self.table.setItem(row, 1, nombre_item)
                
                # Tipo
                self.table.setItem(row, 2, QTableWidgetItem(tipo))
                
                # Ubicación Padre
                padre = ubicacion['nombre_padre'] or "-"
                self.table.setItem(row, 3, QTableWidgetItem(padre))
                
                # Capacidad
                capacidad = str(ubicacion['capacidad_maxima']) if ubicacion['capacidad_maxima'] else "-"
                self.table.setItem(row, 4, QTableWidgetItem(capacidad))
                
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
                actions_btn.clicked.connect(lambda checked, u=ubicacion: self.show_actions_menu(u))
                self.table.setCellWidget(row, 5, actions_btn)
            
            # Actualizar estadísticas
            total = len(ubicaciones)
            habitaciones = sum(1 for u in ubicaciones if u['tipo'] == 'Habitacion')
            repisas = sum(1 for u in ubicaciones if u['tipo'] == 'Repisa')
            baldas = sum(1 for u in ubicaciones if u['tipo'] == 'Balda')
            
            self.status_label.setText(
                f"Total: {total} ubicaciones | "
                f"🏠 {habitaciones} habitaciones | "
                f"📚 {repisas} repisas | "
                f"📦 {baldas} baldas"
            )
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cargar ubicaciones: {str(e)}")
    
    def filter_ubicaciones(self, search_text):
        """Filtra ubicaciones por texto de búsqueda"""
        for row in range(self.table.rowCount()):
            codigo = self.table.item(row, 0).text().lower()
            nombre = self.table.item(row, 1).text().lower()
            search = search_text.lower()
            
            # Mostrar/ocultar fila según coincida
            if search in codigo or search in nombre:
                self.table.setRowHidden(row, False)
            else:
                self.table.setRowHidden(row, True)
    
    def show_actions_menu(self, ubicacion):
        """Muestra menú de acciones para una ubicación"""
        menu = QMenu(self)
        
        # Ver detalles
        view_action = menu.addAction("👁️ Ver Detalles")
        view_action.triggered.connect(lambda: self.view_ubicacion(ubicacion))
        
        # Editar
        edit_action = menu.addAction("✏️ Editar")
        edit_action.triggered.connect(lambda: self.edit_ubicacion(ubicacion))
        
        # Eliminar
        menu.addSeparator()
        delete_action = menu.addAction("🗑️ Eliminar")
        delete_action.triggered.connect(lambda: self.delete_ubicacion(ubicacion))
        
        # Deshabilitar acciones según permisos
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            edit_action.setEnabled(False)
        
        if not session_manager.is_admin():
            delete_action.setEnabled(False)
        
        # Mostrar menú
        menu.exec(QCursor.pos())
    
    def create_ubicacion(self):
        """Abre diálogo para crear ubicación"""
        dialog = UbicacionFormDialog(parent=self)
        if dialog.exec():
            self.load_ubicaciones()
    
    def edit_ubicacion(self, ubicacion):
        """Abre diálogo para editar ubicación"""
        dialog = UbicacionFormDialog(ubicacion_data=ubicacion, parent=self)
        if dialog.exec():
            self.load_ubicaciones()
    
    def view_ubicacion(self, ubicacion):
        """Muestra detalles de la ubicación"""
        details = f"""
<b>Código:</b> {ubicacion['codigo']}<br>
<b>Nombre:</b> {ubicacion['nombre']}<br>
<b>Tipo:</b> {ubicacion['tipo']}<br>
<b>Ubicación Padre:</b> {ubicacion['nombre_padre'] or '-'}<br>
<b>Capacidad Máxima:</b> {ubicacion['capacidad_maxima'] or '-'}
        """
        
        QMessageBox.information(
            self,
            f"Detalles: {ubicacion['nombre']}",
            details
        )
    
    def delete_ubicacion(self, ubicacion):
        """Elimina una ubicación"""
        try:
            reply = QMessageBox.question(
                self,
                "Confirmar Eliminación",
                f"¿Está seguro de eliminar la ubicación '{ubicacion['nombre']}'?\n\n"
                "Esta acción no se puede deshacer.",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                success, message = UbicacionController.delete_ubicacion(ubicacion['id'])
                
                if success:
                    QMessageBox.information(self, "Éxito", "Ubicación eliminada correctamente")
                    self.load_ubicaciones()
                else:
                    QMessageBox.warning(self, "Error", message)
                    
        except PermissionError as e:
            QMessageBox.critical(self, "Error de Permisos", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al eliminar ubicación: {str(e)}")
