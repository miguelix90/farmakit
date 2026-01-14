"""
Lote Form Dialog - Diálogo para crear lotes

Permite crear nuevos lotes
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QFormLayout, 
    QComboBox, QSpinBox, QDateEdit
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont

from ..controllers.lote_controller import LoteController
from ..controllers.producto_controller import ProductoController
from ..controllers.ubicacion_controller import UbicacionController
from datetime import date


class LoteFormDialog(QDialog):
    """
    Diálogo para crear lotes
    """
    
    def __init__(self, producto_id=None, parent=None):
        """
        Inicializa el diálogo
        
        Args:
            producto_id: ID del producto para pre-seleccionar (opcional)
            parent: Widget padre
        """
        super().__init__(parent)
        
        self.producto_id_prefill = producto_id
        
        self.setWindowTitle("Nuevo Lote")
        self.setModal(True)
        self.setMinimumWidth(550)
        
        self.setup_ui()
        self.load_combos()
        
        # Pre-seleccionar producto si se proporciona
        if self.producto_id_prefill:
            self._select_producto(self.producto_id_prefill)
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Título
        title = QLabel("Nuevo Lote de Producto")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("color: #2c3e50;")
        layout.addWidget(title)
        
        # Formulario
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        # Número de Lote
        self.numero_lote_input = QLineEdit()
        self.numero_lote_input.setPlaceholderText("Ej: LOT-2024-001")
        self.numero_lote_input.setStyleSheet(self._input_style())
        form_layout.addRow("Número de Lote*:", self.numero_lote_input)
        
        # Producto
        self.producto_combo = QComboBox()
        self.producto_combo.setStyleSheet(self._combo_style())
        form_layout.addRow("Producto*:", self.producto_combo)
        
        # Ubicación
        self.ubicacion_combo = QComboBox()
        self.ubicacion_combo.setStyleSheet(self._combo_style())
        form_layout.addRow("Ubicación*:", self.ubicacion_combo)
        
        # Cantidad Inicial
        self.cantidad_spin = QSpinBox()
        self.cantidad_spin.setRange(1, 10000)
        self.cantidad_spin.setValue(1)
        self.cantidad_spin.setSuffix(" unidades")
        self.cantidad_spin.setStyleSheet(self._input_style())
        form_layout.addRow("Cantidad*:", self.cantidad_spin)
        
        # Fecha de Caducidad
        self.fecha_caducidad_edit = QDateEdit()
        self.fecha_caducidad_edit.setCalendarPopup(True)
        self.fecha_caducidad_edit.setDate(QDate.currentDate().addMonths(12))
        self.fecha_caducidad_edit.setDisplayFormat("dd/MM/yyyy")
        self.fecha_caducidad_edit.setStyleSheet(self._input_style())
        form_layout.addRow("Fecha Caducidad*:", self.fecha_caducidad_edit)
        
        layout.addLayout(form_layout)
        
        # Nota
        note = QLabel("* Campos obligatorios")
        note.setStyleSheet("color: #e67e22; font-size: 9pt; font-style: italic;")
        layout.addWidget(note)
        
        # Info
        info = QLabel("💡 El estado del lote se calculará automáticamente según la fecha de caducidad")
        info.setStyleSheet("color: #7f8c8d; font-size: 9pt; font-style: italic;")
        info.setWordWrap(True)
        layout.addWidget(info)
        
        # Botones
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.setStyleSheet(self._button_style("#95a5a6", "#7f8c8d"))
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Crear Lote")
        save_btn.setStyleSheet(self._button_style("#3498db", "#2980b9"))
        save_btn.clicked.connect(self.save_lote)
        buttons_layout.addWidget(save_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_combos(self):
        """Carga los datos en los combos"""
        # Cargar productos
        productos = ProductoController.get_all_productos()
        if productos:
            for producto in productos:
                self.producto_combo.addItem(
                    f"{producto['codigo_nacional']} - {producto['nombre']}", 
                    producto['id']
                )
        else:
            self.producto_combo.addItem("(No hay productos disponibles)", None)
        
        # Cargar ubicaciones (solo baldas)
        ubicaciones = UbicacionController.get_all_ubicaciones()
        baldas = [u for u in ubicaciones if u['tipo'] == 'Balda']
        
        if baldas:
            for balda in baldas:
                # Mostrar ruta completa
                if balda['nombre_padre']:
                    texto = f"📦 {balda['codigo']} - {balda['nombre']} ({balda['nombre_padre']})"
                else:
                    texto = f"📦 {balda['codigo']} - {balda['nombre']}"
                self.ubicacion_combo.addItem(texto, balda['id'])
        else:
            self.ubicacion_combo.addItem("(No hay baldas disponibles)", None)
    
    def save_lote(self):
        """Guarda el lote"""
        # Validar campos
        numero_lote = self.numero_lote_input.text().strip()
        producto_id = self.producto_combo.currentData()
        ubicacion_id = self.ubicacion_combo.currentData()
        cantidad = self.cantidad_spin.value()
        
        if not numero_lote:
            QMessageBox.warning(self, "Error", "El número del lote es obligatorio")
            return
        
        if not producto_id:
            QMessageBox.warning(self, "Error", "Debe seleccionar un producto")
            return
        
        if not ubicacion_id:
            QMessageBox.warning(self, "Error", "Debe seleccionar una ubicación")
            return
        
        # Convertir fecha
        fecha_caducidad_qt = self.fecha_caducidad_edit.date()
        fecha_caducidad = date(
            fecha_caducidad_qt.year(),
            fecha_caducidad_qt.month(),
            fecha_caducidad_qt.day()
        )
        
        # Validar fecha
        if fecha_caducidad < date.today():
            reply = QMessageBox.question(
                self,
                "Fecha Caducada",
                "La fecha de caducidad ya pasó. ¿Desea continuar?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply == QMessageBox.No:
                return
        
        try:
            # Crear lote
            success, message, lote = LoteController.create_lote(
                producto_id=producto_id,
                ubicacion_id=ubicacion_id,
                numero_lote=numero_lote,
                fecha_caducidad=fecha_caducidad,
                cantidad_inicial=cantidad
            )
            
            if success:
                QMessageBox.information(
                    self,
                    "Éxito",
                    "Lote creado correctamente"
                )
                self.accept()
            else:
                QMessageBox.warning(self, "Error", message)
                
        except PermissionError as e:
            QMessageBox.critical(self, "Error de Permisos", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar lote: {str(e)}")
    
    def _input_style(self):
        """Estilo para inputs"""
        return """
            QLineEdit, QSpinBox, QDateEdit {
                padding: 8px;
                border: 2px solid #dcdcdc;
                border-radius: 5px;
                font-size: 10pt;
            }
            QLineEdit:focus, QSpinBox:focus, QDateEdit:focus {
                border: 2px solid #3498db;
            }
        """
    
    def _combo_style(self):
        """Estilo para ComboBox"""
        return """
            QComboBox {
                padding: 8px;
                border: 2px solid #dcdcdc;
                border-radius: 5px;
                font-size: 10pt;
            }
            QComboBox:focus {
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
    
    def _select_producto(self, producto_id):
        """Pre-selecciona un producto en el combo"""
        for i in range(self.producto_combo.count()):
            if self.producto_combo.itemData(i) == producto_id:
                self.producto_combo.setCurrentIndex(i)
                break
