"""
Products Widget - Gestión de productos

Vista principal para gestión de productos con tabla y acciones CRUD
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QMenu
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QCursor

from ..controllers.producto_controller import ProductoController
from ..controllers.session_manager import session_manager
from .product_form_dialog import ProductFormDialog


class ProductsWidget(QWidget):
    """
    Widget de gestión de productos
    
    Permite listar, crear, editar y eliminar productos
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.load_products()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # ====================================================================
        # HEADER
        # ====================================================================
        
        header_layout = QHBoxLayout()
        
        title = QLabel("📦 Gestión de Productos")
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
        self.search_input.setPlaceholderText("🔍 Buscar por nombre, código o laboratorio...")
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
        self.search_input.textChanged.connect(self.filter_products)
        toolbar_layout.addWidget(self.search_input)
        
        toolbar_layout.addStretch()
        
        # Botón nuevo producto
        new_product_btn = QPushButton("➕ Nuevo Producto")
        new_product_btn.setStyleSheet("""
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
        new_product_btn.setCursor(QCursor(Qt.PointingHandCursor))
        new_product_btn.clicked.connect(self.create_product)
        
        # Deshabilitar si no tiene permisos
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            new_product_btn.setEnabled(False)
            new_product_btn.setToolTip("Solo Admin y Farmacia pueden crear productos")
        
        toolbar_layout.addWidget(new_product_btn)
        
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
        refresh_btn.clicked.connect(self.load_products)
        toolbar_layout.addWidget(refresh_btn)
        
        layout.addLayout(toolbar_layout)
        
        # ====================================================================
        # TABLA
        # ====================================================================
        
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Código", "EAN", "Nombre", "Laboratorio", "Forma", "ATC", "Acciones"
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
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # EAN
        header.setSectionResizeMode(2, QHeaderView.Stretch)           # Nombre
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Laboratorio
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Forma
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)  # ATC
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)  # Acciones
        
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
    
    def load_products(self):
        """Carga los productos en la tabla"""
        try:
            products = ProductoController.get_all_productos()
            
            self.table.setRowCount(0)
            
            for product in products:
                row = self.table.rowCount()
                self.table.insertRow(row)
                
                # Código Nacional
                self.table.setItem(row, 0, QTableWidgetItem(product['codigo_nacional']))
                
                # EAN
                ean = product['ean'] or "-"
                self.table.setItem(row, 1, QTableWidgetItem(ean))
                
                # Nombre
                self.table.setItem(row, 2, QTableWidgetItem(product['nombre']))
                
                # Laboratorio
                laboratorio = product['laboratorio'] or "-"
                self.table.setItem(row, 3, QTableWidgetItem(laboratorio))
                
                # Forma Farmacéutica
                forma = product['forma_farmaceutica'] or "-"
                self.table.setItem(row, 4, QTableWidgetItem(forma))
                
                # ATC
                atc = product['atc'] or "-"
                self.table.setItem(row, 5, QTableWidgetItem(atc))
                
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
                actions_btn.clicked.connect(lambda checked, p=product: self.show_actions_menu(p))
                self.table.setCellWidget(row, 6, actions_btn)
            
            # Actualizar estadísticas
            total = len(products)
            self.status_label.setText(f"Total: {total} productos")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cargar productos: {str(e)}")
    
    def filter_products(self, search_text):
        """Filtra productos por texto de búsqueda"""
        for row in range(self.table.rowCount()):
            codigo = self.table.item(row, 0).text().lower()
            ean = self.table.item(row, 1).text().lower()
            nombre = self.table.item(row, 2).text().lower()
            laboratorio = self.table.item(row, 3).text().lower()
            search = search_text.lower()
            
            # Mostrar/ocultar fila según coincida
            if (search in codigo or search in ean or 
                search in nombre or search in laboratorio):
                self.table.setRowHidden(row, False)
            else:
                self.table.setRowHidden(row, True)
    
    def show_actions_menu(self, product):
        """Muestra menú de acciones para un producto"""
        menu = QMenu(self)
        
        # Ver detalles
        view_action = menu.addAction("👁️ Ver Detalles")
        view_action.triggered.connect(lambda: self.view_product(product))
        
        # Editar
        edit_action = menu.addAction("✏️ Editar")
        edit_action.triggered.connect(lambda: self.edit_product(product))
        
        # Eliminar
        menu.addSeparator()
        delete_action = menu.addAction("🗑️ Eliminar")
        delete_action.triggered.connect(lambda: self.delete_product(product))
        
        # Deshabilitar acciones según permisos
        if not session_manager.has_permission(['Admin', 'Farmacia']):
            edit_action.setEnabled(False)
        
        if not session_manager.is_admin():
            delete_action.setEnabled(False)
        
        # Mostrar menú
        menu.exec(QCursor.pos())
    
    def create_product(self):
        """Abre diálogo para crear producto"""
        dialog = ProductFormDialog(parent=self)
        if dialog.exec():
            self.load_products()
    
    def edit_product(self, product):
        """Abre diálogo para editar producto"""
        dialog = ProductFormDialog(product_data=product, parent=self)
        if dialog.exec():
            self.load_products()
    
    def view_product(self, product):
        """Muestra detalles del producto"""
        details = f"""
<b>Código Nacional:</b> {product['codigo_nacional']}<br>
<b>EAN:</b> {product['ean'] or '-'}<br>
<b>Nombre:</b> {product['nombre']}<br>
<b>Laboratorio:</b> {product['laboratorio'] or '-'}<br>
<b>Forma Farmacéutica:</b> {product['forma_farmaceutica'] or '-'}<br>
<b>Código ATC:</b> {product['atc'] or '-'}<br>
<b>Observaciones:</b> {product['observaciones'] or '-'}
        """
        
        QMessageBox.information(
            self,
            f"Detalles: {product['nombre']}",
            details
        )
    
    def delete_product(self, product):
        """Elimina un producto"""
        try:
            reply = QMessageBox.question(
                self,
                "Confirmar Eliminación",
                f"¿Está seguro de eliminar el producto '{product['nombre']}'?\n\n"
                "Esta acción no se puede deshacer.",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                success, message = ProductoController.delete_producto(product['id'])
                
                if success:
                    QMessageBox.information(self, "Éxito", "Producto eliminado correctamente")
                    self.load_products()
                else:
                    QMessageBox.warning(self, "Error", message)
                    
        except PermissionError as e:
            QMessageBox.critical(self, "Error de Permisos", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al eliminar producto: {str(e)}")
