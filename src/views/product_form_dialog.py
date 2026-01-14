"""
Product Form Dialog - Diálogo para crear/editar productos

Permite crear nuevos productos o editar existentes
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QFormLayout, QTextEdit
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from ..controllers.producto_controller import ProductoController


class ProductFormDialog(QDialog):
    """
    Diálogo para crear/editar productos
    """
    
    def __init__(self, product_data=None, ean=None, parent=None):
        """
        Inicializa el diálogo
        
        Args:
            product_data: Diccionario con datos del producto (None para nuevo)
            ean: Código EAN para pre-rellenar (opcional)
            parent: Widget padre
        """
        super().__init__(parent)
        
        self.product_data = product_data
        self.ean_prefill = ean  # Guardar EAN para pre-rellenar
        self.is_edit_mode = product_data is not None
        
        self.setWindowTitle("Editar Producto" if self.is_edit_mode else "Nuevo Producto")
        self.setModal(True)
        self.setMinimumWidth(500)
        
        self.setup_ui()
        
        if self.is_edit_mode:
            self.load_product_data()
        elif self.ean_prefill:
            # Pre-rellenar EAN si se proporciona
            self.ean_input.setText(self.ean_prefill)
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Título
        title = QLabel("Editar Producto" if self.is_edit_mode else "Nuevo Producto")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("color: #2c3e50;")
        layout.addWidget(title)
        
        # Formulario
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        # Código Nacional (no editable en modo edición)
        self.codigo_input = QLineEdit()
        self.codigo_input.setPlaceholderText("Código único del producto")
        self.codigo_input.setStyleSheet(self._input_style())
        if self.is_edit_mode:
            self.codigo_input.setEnabled(False)
        form_layout.addRow("Código Nacional*:", self.codigo_input)
        
        # Nombre
        self.nombre_input = QLineEdit()
        self.nombre_input.setPlaceholderText("Nombre del medicamento")
        self.nombre_input.setStyleSheet(self._input_style())
        form_layout.addRow("Nombre*:", self.nombre_input)
        
        # EAN
        self.ean_input = QLineEdit()
        self.ean_input.setPlaceholderText("Código de barras EAN/GTIN")
        self.ean_input.setStyleSheet(self._input_style())
        form_layout.addRow("EAN/GTIN:", self.ean_input)
        
        # Laboratorio
        self.laboratorio_input = QLineEdit()
        self.laboratorio_input.setPlaceholderText("Nombre del laboratorio")
        self.laboratorio_input.setStyleSheet(self._input_style())
        form_layout.addRow("Laboratorio:", self.laboratorio_input)
        
        # Forma Farmacéutica
        self.forma_input = QLineEdit()
        self.forma_input.setPlaceholderText("Ej: Comprimido, Jarabe, Inyectable")
        self.forma_input.setStyleSheet(self._input_style())
        form_layout.addRow("Forma Farmacéutica:", self.forma_input)
        
        # Código ATC
        self.atc_input = QLineEdit()
        self.atc_input.setPlaceholderText("Código anatómico-terapéutico")
        self.atc_input.setStyleSheet(self._input_style())
        form_layout.addRow("Código ATC:", self.atc_input)
        
        # Observaciones
        self.observaciones_input = QTextEdit()
        self.observaciones_input.setPlaceholderText("Observaciones adicionales...")
        self.observaciones_input.setStyleSheet(self._textarea_style())
        self.observaciones_input.setMaximumHeight(80)
        form_layout.addRow("Observaciones:", self.observaciones_input)
        
        layout.addLayout(form_layout)
        
        # Nota
        note = QLabel("* Campos obligatorios")
        note.setStyleSheet("color: #e67e22; font-size: 9pt; font-style: italic;")
        layout.addWidget(note)
        
        # Botones
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.setStyleSheet(self._button_style("#95a5a6", "#7f8c8d"))
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Guardar" if self.is_edit_mode else "Crear")
        save_btn.setStyleSheet(self._button_style("#3498db", "#2980b9"))
        save_btn.clicked.connect(self.save_product)
        buttons_layout.addWidget(save_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_product_data(self):
        """Carga los datos del producto en el formulario"""
        if not self.product_data:
            return
        
        self.codigo_input.setText(self.product_data['codigo_nacional'])
        self.nombre_input.setText(self.product_data['nombre'])
        self.ean_input.setText(self.product_data['ean'] or "")
        self.laboratorio_input.setText(self.product_data['laboratorio'] or "")
        self.forma_input.setText(self.product_data['forma_farmaceutica'] or "")
        self.atc_input.setText(self.product_data['atc'] or "")
        self.observaciones_input.setPlainText(self.product_data['observaciones'] or "")
    
    def save_product(self):
        """Guarda el producto (crear o editar)"""
        # Validar campos
        codigo = self.codigo_input.text().strip()
        nombre = self.nombre_input.text().strip()
        ean = self.ean_input.text().strip()
        laboratorio = self.laboratorio_input.text().strip()
        forma = self.forma_input.text().strip()
        atc = self.atc_input.text().strip()
        observaciones = self.observaciones_input.toPlainText().strip()
        
        if not codigo:
            QMessageBox.warning(self, "Error", "El código nacional es obligatorio")
            return
        
        if not nombre:
            QMessageBox.warning(self, "Error", "El nombre del producto es obligatorio")
            return
        
        try:
            if self.is_edit_mode:
                # Editar producto existente
                success, message = ProductoController.update_producto(
                    producto_id=self.product_data['id'],
                    nombre=nombre,
                    ean=ean if ean else None,
                    laboratorio=laboratorio if laboratorio else None,
                    forma_farmaceutica=forma if forma else None,
                    atc=atc if atc else None,
                    observaciones=observaciones if observaciones else None
                )
            else:
                # Crear nuevo producto
                success, message, producto = ProductoController.create_producto(
                    codigo_nacional=codigo,
                    nombre=nombre,
                    ean=ean if ean else None,
                    laboratorio=laboratorio if laboratorio else None,
                    forma_farmaceutica=forma if forma else None,
                    atc=atc if atc else None,
                    observaciones=observaciones if observaciones else None
                )
            
            if success:
                QMessageBox.information(
                    self,
                    "Éxito",
                    f"Producto {'actualizado' if self.is_edit_mode else 'creado'} correctamente"
                )
                self.accept()
            else:
                QMessageBox.warning(self, "Error", message)
                
        except PermissionError as e:
            QMessageBox.critical(self, "Error de Permisos", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar producto: {str(e)}")
    
    def _input_style(self):
        """Estilo para inputs"""
        return """
            QLineEdit {
                padding: 8px;
                border: 2px solid #dcdcdc;
                border-radius: 5px;
                font-size: 10pt;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
            QLineEdit:disabled {
                background-color: #ecf0f1;
                color: #7f8c8d;
            }
        """
    
    def _textarea_style(self):
        """Estilo para textarea"""
        return """
            QTextEdit {
                padding: 8px;
                border: 2px solid #dcdcdc;
                border-radius: 5px;
                font-size: 10pt;
            }
            QTextEdit:focus {
                border: 2px solid #3498db;
            }
        """
    
    def _button_style(self, bg_color, hover_color):
        """Estilo para botones"""
        return f"""
            QPushButton {{
                background-color: {bg_color};
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 25px;
                font-size: 11pt;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
        """
