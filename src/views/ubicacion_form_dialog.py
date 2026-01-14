"""
Ubicacion Form Dialog - Diálogo para crear/editar ubicaciones

Permite crear nuevas ubicaciones o editar existentes
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QFormLayout, 
    QComboBox, QSpinBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from ..controllers.ubicacion_controller import UbicacionController
from ..utils.constants import TipoUbicacion


class UbicacionFormDialog(QDialog):
    """
    Diálogo para crear/editar ubicaciones
    """
    
    def __init__(self, ubicacion_data=None, parent=None):
        """
        Inicializa el diálogo
        
        Args:
            ubicacion_data: Diccionario con datos de la ubicación (None para nueva)
            parent: Widget padre
        """
        super().__init__(parent)
        
        self.ubicacion_data = ubicacion_data
        self.is_edit_mode = ubicacion_data is not None
        
        self.setWindowTitle("Editar Ubicación" if self.is_edit_mode else "Nueva Ubicación")
        self.setModal(True)
        self.setMinimumWidth(500)
        
        self.setup_ui()
        
        if self.is_edit_mode:
            self.load_ubicacion_data()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Título
        title = QLabel("Editar Ubicación" if self.is_edit_mode else "Nueva Ubicación")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("color: #2c3e50;")
        layout.addWidget(title)
        
        # Formulario
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        # Nombre
        self.nombre_input = QLineEdit()
        self.nombre_input.setPlaceholderText("Ej: Habitación 1, Repisa A, Balda 3")
        self.nombre_input.setStyleSheet(self._input_style())
        form_layout.addRow("Nombre*:", self.nombre_input)
        
        # Código (no editable en modo edición)
        self.codigo_input = QLineEdit()
        self.codigo_input.setPlaceholderText("Código único identificador")
        self.codigo_input.setStyleSheet(self._input_style())
        if self.is_edit_mode:
            self.codigo_input.setEnabled(False)
        form_layout.addRow("Código*:", self.codigo_input)
        
        # Tipo
        self.tipo_combo = QComboBox()
        self.tipo_combo.addItem("🏠 Habitación", TipoUbicacion.HABITACION)
        self.tipo_combo.addItem("📚 Repisa", TipoUbicacion.REPISA)
        self.tipo_combo.addItem("📦 Balda", TipoUbicacion.BALDA)
        self.tipo_combo.setStyleSheet(self._combo_style())
        if self.is_edit_mode:
            self.tipo_combo.setEnabled(False)
        else:
            self.tipo_combo.currentIndexChanged.connect(self.on_tipo_changed)
        form_layout.addRow("Tipo*:", self.tipo_combo)
        
        # Ubicación Padre
        self.padre_combo = QComboBox()
        self.padre_combo.setStyleSheet(self._combo_style())
        if self.is_edit_mode:
            self.padre_combo.setEnabled(False)
        form_layout.addRow("Ubicación Padre:", self.padre_combo)
        
        # Capacidad Máxima
        self.capacidad_spin = QSpinBox()
        self.capacidad_spin.setRange(1, 1000)
        self.capacidad_spin.setValue(100)
        self.capacidad_spin.setSuffix(" lotes")
        self.capacidad_spin.setStyleSheet(self._input_style())
        form_layout.addRow("Capacidad Máxima:", self.capacidad_spin)
        
        layout.addLayout(form_layout)
        
        # Cargar ubicaciones padre si es creación
        if not self.is_edit_mode:
            self.on_tipo_changed()
        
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
        save_btn.clicked.connect(self.save_ubicacion)
        buttons_layout.addWidget(save_btn)
        
        layout.addLayout(buttons_layout)
    
    def on_tipo_changed(self):
        """Actualiza el combo de padre según el tipo seleccionado"""
        self.padre_combo.clear()
        
        tipo = self.tipo_combo.currentData()
        
        if tipo == TipoUbicacion.HABITACION:
            self.padre_combo.addItem("Sin padre (nivel raíz)", None)
            self.padre_combo.setEnabled(False)
        elif tipo == TipoUbicacion.REPISA:
            self.padre_combo.setEnabled(True)
            # Cargar habitaciones
            habitaciones = UbicacionController.get_ubicaciones_by_tipo(TipoUbicacion.HABITACION)
            if habitaciones:
                for hab in habitaciones:
                    self.padre_combo.addItem(f"🏠 {hab['nombre']}", hab['id'])
            else:
                self.padre_combo.addItem("(No hay habitaciones disponibles)", None)
        elif tipo == TipoUbicacion.BALDA:
            self.padre_combo.setEnabled(True)
            # Cargar repisas
            repisas = UbicacionController.get_ubicaciones_by_tipo(TipoUbicacion.REPISA)
            if repisas:
                for rep in repisas:
                    self.padre_combo.addItem(f"📚 {rep['nombre']}", rep['id'])
            else:
                self.padre_combo.addItem("(No hay repisas disponibles)", None)
    
    def load_ubicacion_data(self):
        """Carga los datos de la ubicación en el formulario"""
        if not self.ubicacion_data:
            return
        
        self.nombre_input.setText(self.ubicacion_data['nombre'])
        self.codigo_input.setText(self.ubicacion_data['codigo'])
        
        # Seleccionar tipo
        tipo_value = self.ubicacion_data['tipo']
        for i in range(self.tipo_combo.count()):
            if self.tipo_combo.itemData(i).value == tipo_value:
                self.tipo_combo.setCurrentIndex(i)
                break
        
        # Padre
        if self.ubicacion_data['nombre_padre']:
            self.padre_combo.addItem(self.ubicacion_data['nombre_padre'], 
                                     self.ubicacion_data['ubicacion_padre_id'])
        
        # Capacidad
        if self.ubicacion_data['capacidad_maxima']:
            self.capacidad_spin.setValue(self.ubicacion_data['capacidad_maxima'])
    
    def save_ubicacion(self):
        """Guarda la ubicación (crear o editar)"""
        # Validar campos
        nombre = self.nombre_input.text().strip()
        codigo = self.codigo_input.text().strip()
        tipo = self.tipo_combo.currentData()
        padre_id = self.padre_combo.currentData()
        capacidad = self.capacidad_spin.value()
        
        if not nombre:
            QMessageBox.warning(self, "Error", "El nombre es obligatorio")
            return
        
        if not codigo:
            QMessageBox.warning(self, "Error", "El código es obligatorio")
            return
        
        try:
            if self.is_edit_mode:
                # Editar ubicación existente
                success, message = UbicacionController.update_ubicacion(
                    ubicacion_id=self.ubicacion_data['id'],
                    nombre=nombre,
                    capacidad_maxima=capacidad
                )
            else:
                # Crear nueva ubicación
                success, message, ubicacion = UbicacionController.create_ubicacion(
                    nombre=nombre,
                    codigo=codigo,
                    tipo=tipo,
                    ubicacion_padre_id=padre_id,
                    capacidad_maxima=capacidad
                )
            
            if success:
                QMessageBox.information(
                    self,
                    "Éxito",
                    f"Ubicación {'actualizada' if self.is_edit_mode else 'creada'} correctamente"
                )
                self.accept()
            else:
                QMessageBox.warning(self, "Error", message)
                
        except PermissionError as e:
            QMessageBox.critical(self, "Error de Permisos", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar ubicación: {str(e)}")
    
    def _input_style(self):
        """Estilo para inputs"""
        return """
            QLineEdit, QSpinBox {
                padding: 8px;
                border: 2px solid #dcdcdc;
                border-radius: 5px;
                font-size: 10pt;
            }
            QLineEdit:focus, QSpinBox:focus {
                border: 2px solid #3498db;
            }
            QLineEdit:disabled, QSpinBox:disabled {
                background-color: #ecf0f1;
                color: #7f8c8d;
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
            QComboBox:disabled {
                background-color: #ecf0f1;
                color: #7f8c8d;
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
