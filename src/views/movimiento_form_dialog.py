"""
Movimiento Form Dialog - Diálogo para registrar movimientos

Permite registrar entradas, salidas, transferencias y ajustes
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QFormLayout, 
    QComboBox, QSpinBox, QTextEdit
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from ..controllers.movimiento_controller import MovimientoController
from ..controllers.lote_controller import LoteController
from ..controllers.ubicacion_controller import UbicacionController
from ..utils.constants import TipoMovimiento


class MovimientoFormDialog(QDialog):
    """
    Diálogo para registrar movimientos
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle("Registrar Movimiento")
        self.setModal(True)
        self.setMinimumWidth(550)
        
        self.setup_ui()
        self.load_combos()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Título
        title = QLabel("Registrar Movimiento de Stock")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("color: #2c3e50;")
        layout.addWidget(title)
        
        # Formulario
        self.form_layout = QFormLayout()
        self.form_layout.setSpacing(15)
        self.form_layout.setLabelAlignment(Qt.AlignRight)
        
        # Tipo de Movimiento
        self.tipo_combo = QComboBox()
        self.tipo_combo.addItem("📥 Entrada", TipoMovimiento.ENTRADA)
        self.tipo_combo.addItem("📤 Salida", TipoMovimiento.SALIDA)
        self.tipo_combo.addItem("🔄 Transferencia", TipoMovimiento.TRANSFERENCIA)
        self.tipo_combo.addItem("⚙️ Ajuste", TipoMovimiento.AJUSTE)
        self.tipo_combo.setStyleSheet(self._combo_style())
        self.tipo_combo.currentIndexChanged.connect(self.on_tipo_changed)
        self.form_layout.addRow("Tipo de Movimiento*:", self.tipo_combo)
        
        # Lote
        self.lote_combo = QComboBox()
        self.lote_combo.setStyleSheet(self._combo_style())
        self.form_layout.addRow("Lote*:", self.lote_combo)
        
        # Cantidad
        self.cantidad_spin = QSpinBox()
        self.cantidad_spin.setRange(1, 10000)
        self.cantidad_spin.setValue(1)
        self.cantidad_spin.setSuffix(" unidades")
        self.cantidad_spin.setStyleSheet(self._input_style())
        self.form_layout.addRow("Cantidad*:", self.cantidad_spin)
        
        # Ubicación Origen
        self.origen_combo = QComboBox()
        self.origen_combo.setStyleSheet(self._combo_style())
        self.origen_row = self.form_layout.rowCount()
        self.form_layout.addRow("Ubicación Origen*:", self.origen_combo)
        
        # Ubicación Destino
        self.destino_combo = QComboBox()
        self.destino_combo.setStyleSheet(self._combo_style())
        self.destino_row = self.form_layout.rowCount()
        self.form_layout.addRow("Ubicación Destino*:", self.destino_combo)
        
        # Motivo
        self.motivo_input = QLineEdit()
        self.motivo_input.setPlaceholderText("Motivo del movimiento...")
        self.motivo_input.setStyleSheet(self._input_style())
        self.motivo_row = self.form_layout.rowCount()
        self.form_layout.addRow("Motivo:", self.motivo_input)
        
        # Observaciones
        self.observaciones_input = QTextEdit()
        self.observaciones_input.setPlaceholderText("Observaciones adicionales...")
        self.observaciones_input.setStyleSheet(self._textarea_style())
        self.observaciones_input.setMaximumHeight(80)
        self.form_layout.addRow("Observaciones:", self.observaciones_input)
        
        layout.addLayout(self.form_layout)
        
        # Nota
        self.note_label = QLabel("* Campos obligatorios")
        self.note_label.setStyleSheet("color: #e67e22; font-size: 9pt; font-style: italic;")
        layout.addWidget(self.note_label)
        
        # Botones
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.setStyleSheet(self._button_style("#95a5a6", "#7f8c8d"))
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)
        
        self.save_btn = QPushButton("Registrar")
        self.save_btn.setStyleSheet(self._button_style("#3498db", "#2980b9"))
        self.save_btn.clicked.connect(self.save_movimiento)
        buttons_layout.addWidget(self.save_btn)
        
        layout.addLayout(buttons_layout)
        
        # Configurar campos según tipo inicial
        self.on_tipo_changed()
    
    def load_combos(self):
        """Carga los datos en los combos"""
        # Cargar lotes disponibles
        lotes = LoteController.get_all_lotes()
        if lotes:
            for lote in lotes:
                if lote['cantidad_actual'] > 0:  # Solo lotes con stock
                    texto = f"{lote['numero_lote']} - {lote['nombre_producto']} ({lote['cantidad_actual']} unid.)"
                    self.lote_combo.addItem(texto, lote['id'])
        
        if self.lote_combo.count() == 0:
            self.lote_combo.addItem("(No hay lotes disponibles)", None)
        
        # Cargar ubicaciones
        ubicaciones = UbicacionController.get_all_ubicaciones()
        baldas = [u for u in ubicaciones if u['tipo'] == 'Balda']
        
        if baldas:
            for balda in baldas:
                texto = f"📦 {balda['codigo']} - {balda['nombre']}"
                self.origen_combo.addItem(texto, balda['id'])
                self.destino_combo.addItem(texto, balda['id'])
        else:
            self.origen_combo.addItem("(No hay ubicaciones)", None)
            self.destino_combo.addItem("(No hay ubicaciones)", None)
    
    def on_tipo_changed(self):
        """Actualiza campos visibles según tipo de movimiento"""
        tipo = self.tipo_combo.currentData()
        
        # Ocultar todos los campos opcionales
        self.form_layout.setRowVisible(self.origen_row, False)
        self.form_layout.setRowVisible(self.destino_row, False)
        
        # Configurar según tipo
        if tipo == TipoMovimiento.ENTRADA:
            # Solo destino
            self.form_layout.setRowVisible(self.destino_row, True)
            self.motivo_input.setPlaceholderText("Ej: Recepción de pedido")
            self.note_label.setText("* Entrada: Se sumará al stock del lote")
            self.save_btn.setText("Registrar Entrada")
            
        elif tipo == TipoMovimiento.SALIDA:
            # Solo origen
            self.form_layout.setRowVisible(self.origen_row, True)
            self.motivo_input.setPlaceholderText("Ej: Dispensación a paciente")
            self.note_label.setText("* Salida: Se restará del stock del lote")
            self.save_btn.setText("Registrar Salida")
            
        elif tipo == TipoMovimiento.TRANSFERENCIA:
            # Origen y destino
            self.form_layout.setRowVisible(self.origen_row, True)
            self.form_layout.setRowVisible(self.destino_row, True)
            self.motivo_input.setPlaceholderText("Ej: Reorganización de almacén")
            self.note_label.setText("* Transferencia: Cambio de ubicación sin alterar stock total")
            self.save_btn.setText("Registrar Transferencia")
            
        elif tipo == TipoMovimiento.AJUSTE:
            # Solo ubicación (uso destino para ajustes positivos)
            self.form_layout.setRowVisible(self.destino_row, True)
            self.motivo_input.setPlaceholderText("Motivo obligatorio para ajustes")
            self.note_label.setText("* Ajuste: Use valores positivos para agregar, negativos para reducir")
            self.save_btn.setText("Registrar Ajuste")
            # Para ajustes, permitir cantidad negativa
            self.cantidad_spin.setRange(-10000, 10000)
        else:
            self.cantidad_spin.setRange(1, 10000)
    
    def save_movimiento(self):
        """Guarda el movimiento"""
        tipo = self.tipo_combo.currentData()
        lote_id = self.lote_combo.currentData()
        cantidad = self.cantidad_spin.value()
        motivo = self.motivo_input.text().strip()
        observaciones = self.observaciones_input.toPlainText().strip()
        
        # Validaciones
        if not lote_id:
            QMessageBox.warning(self, "Error", "Debe seleccionar un lote")
            return
        
        if cantidad == 0:
            QMessageBox.warning(self, "Error", "La cantidad debe ser diferente de cero")
            return
        
        # Validaciones específicas por tipo
        if tipo == TipoMovimiento.AJUSTE and not motivo:
            QMessageBox.warning(self, "Error", "El motivo es obligatorio para ajustes")
            return
        
        try:
            success = False
            message = ""
            
            if tipo == TipoMovimiento.ENTRADA:
                destino_id = self.destino_combo.currentData()
                if not destino_id:
                    QMessageBox.warning(self, "Error", "Debe seleccionar ubicación de destino")
                    return
                success, message = MovimientoController.registrar_entrada(
                    lote_id, cantidad, destino_id, motivo, observaciones
                )
                
            elif tipo == TipoMovimiento.SALIDA:
                origen_id = self.origen_combo.currentData()
                if not origen_id:
                    QMessageBox.warning(self, "Error", "Debe seleccionar ubicación de origen")
                    return
                success, message = MovimientoController.registrar_salida(
                    lote_id, cantidad, origen_id, motivo, observaciones
                )
                
            elif tipo == TipoMovimiento.TRANSFERENCIA:
                origen_id = self.origen_combo.currentData()
                destino_id = self.destino_combo.currentData()
                if not origen_id or not destino_id:
                    QMessageBox.warning(self, "Error", "Debe seleccionar ubicaciones de origen y destino")
                    return
                if origen_id == destino_id:
                    QMessageBox.warning(self, "Error", "Origen y destino deben ser diferentes")
                    return
                success, message = MovimientoController.registrar_transferencia(
                    lote_id, cantidad, origen_id, destino_id, motivo, observaciones
                )
                
            elif tipo == TipoMovimiento.AJUSTE:
                ubicacion_id = self.destino_combo.currentData()
                if not ubicacion_id:
                    QMessageBox.warning(self, "Error", "Debe seleccionar una ubicación")
                    return
                success, message = MovimientoController.registrar_ajuste(
                    lote_id, cantidad, ubicacion_id, motivo, observaciones
                )
            
            if success:
                QMessageBox.information(self, "Éxito", message)
                self.accept()
            else:
                QMessageBox.warning(self, "Error", message)
                
        except PermissionError as e:
            QMessageBox.critical(self, "Error de Permisos", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al registrar movimiento: {str(e)}")
    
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
    
    def _textarea_style(self):
        """Estilo para TextEdit"""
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
