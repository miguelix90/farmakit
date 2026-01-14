"""
Alertas Widget - Vista de alertas en tiempo real

Muestra alertas calculadas dinámicamente sin base de datos
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QComboBox, QDialog, QFormLayout, QSpinBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QCursor, QColor

from ..controllers.alerta_controller import AlertaController
from ..controllers.session_manager import session_manager


class ConfiguracionDialog(QDialog):
    """Diálogo para configurar umbrales de alertas"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configuración de Alertas")
        self.setModal(True)
        self.setMinimumWidth(450)
        
        self.setup_ui()
        self.load_config()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Título
        title = QLabel("⚙️ Configuración de Alertas")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(title)
        
        # Formulario
        form = QFormLayout()
        form.setSpacing(15)
        
        # Días alerta alta
        self.dias_alta_spin = QSpinBox()
        self.dias_alta_spin.setRange(1, 365)
        self.dias_alta_spin.setSuffix(" días")
        self.dias_alta_spin.setStyleSheet("padding: 8px; font-size: 10pt;")
        form.addRow("🔴 Alerta ALTA (roja):", self.dias_alta_spin)
        
        # Días alerta media
        self.dias_media_spin = QSpinBox()
        self.dias_media_spin.setRange(1, 365)
        self.dias_media_spin.setSuffix(" días")
        self.dias_media_spin.setStyleSheet("padding: 8px; font-size: 10pt;")
        form.addRow("🟠 Alerta MEDIA (naranja):", self.dias_media_spin)
        
        # Stock mínimo default
        self.stock_min_spin = QSpinBox()
        self.stock_min_spin.setRange(0, 1000)
        self.stock_min_spin.setSuffix(" unidades")
        self.stock_min_spin.setStyleSheet("padding: 8px; font-size: 10pt;")
        form.addRow("🟡 Stock mínimo (default):", self.stock_min_spin)
        
        layout.addLayout(form)
        
        # Nota
        note = QLabel("💡 Los cambios se aplicarán inmediatamente")
        note.setStyleSheet("color: #7f8c8d; font-size: 9pt; font-style: italic;")
        layout.addWidget(note)
        
        # Botones
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #7f8c8d; }
        """)
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Guardar")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #2980b9; }
        """)
        save_btn.clicked.connect(self.save_config)
        buttons_layout.addWidget(save_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_config(self):
        """Carga configuración actual"""
        config = AlertaController.get_configuracion()
        self.dias_alta_spin.setValue(config.get('dias_alerta_alta', 30))
        self.dias_media_spin.setValue(config.get('dias_alerta_media', 90))
        self.stock_min_spin.setValue(config.get('stock_minimo_default', 10))
    
    def save_config(self):
        """Guarda configuración"""
        try:
            # Validar que alta < media
            if self.dias_alta_spin.value() >= self.dias_media_spin.value():
                QMessageBox.warning(
                    self,
                    "Error",
                    "Los días de alerta ALTA deben ser menores que los de alerta MEDIA"
                )
                return
            
            # Guardar cada configuración
            AlertaController.actualizar_configuracion('dias_alerta_alta', self.dias_alta_spin.value())
            AlertaController.actualizar_configuracion('dias_alerta_media', self.dias_media_spin.value())
            AlertaController.actualizar_configuracion('stock_minimo_default', self.stock_min_spin.value())
            
            QMessageBox.information(self, "Éxito", "Configuración guardada correctamente")
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar: {str(e)}")


class AlertasWidget(QWidget):
    """Widget de alertas en tiempo real"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.load_alertas()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("⚠️ Alertas Activas")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Toolbar
        toolbar_layout = QHBoxLayout()
        
        # Búsqueda
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Buscar por producto o lote...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #dcdcdc;
                border-radius: 5px;
                font-size: 10pt;
            }
            QLineEdit:focus { border: 2px solid #3498db; }
        """)
        self.search_input.setMaximumWidth(300)
        self.search_input.textChanged.connect(self.filter_alertas)
        toolbar_layout.addWidget(self.search_input)
        
        # Filtro por prioridad
        self.prioridad_filter = QComboBox()
        self.prioridad_filter.addItem("Todas las prioridades", None)
        self.prioridad_filter.addItem("🔴 Alta", "alta")
        self.prioridad_filter.addItem("🟠 Media", "media")
        self.prioridad_filter.addItem("🟡 Baja", "baja")
        self.prioridad_filter.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 2px solid #dcdcdc;
                border-radius: 5px;
                font-size: 10pt;
            }
        """)
        self.prioridad_filter.currentIndexChanged.connect(self.filter_alertas)
        toolbar_layout.addWidget(self.prioridad_filter)
        
        toolbar_layout.addStretch()
        
        # Botón configuración
        config_btn = QPushButton("⚙️ Configurar Umbrales")
        config_btn.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 11pt;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #8e44ad; }
        """)
        config_btn.setCursor(QCursor(Qt.PointingHandCursor))
        config_btn.clicked.connect(self.abrir_configuracion)
        toolbar_layout.addWidget(config_btn)
        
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
            QPushButton:hover { background-color: #2980b9; }
        """)
        refresh_btn.setCursor(QCursor(Qt.PointingHandCursor))
        refresh_btn.clicked.connect(self.load_alertas)
        toolbar_layout.addWidget(refresh_btn)
        
        layout.addLayout(toolbar_layout)
        
        # Tabla
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "Prioridad", "Tipo", "Producto", "Lote", "Detalle"
        ])
        
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #dcdcdc;
                border-radius: 5px;
                gridline-color: #ecf0f1;
            }
            QTableWidget::item { padding: 10px; }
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
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.Stretch)
        
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
        # Footer
        self.status_label = QLabel()
        self.status_label.setStyleSheet("color: #7f8c8d; font-size: 10pt;")
        layout.addWidget(self.status_label)
    
    def load_alertas(self):
        """Carga alertas en tiempo real"""
        try:
            alertas = AlertaController.calcular_alertas_tiempo_real()
            
            self.all_alertas = alertas
            self.display_alertas(alertas)
            
            # Estadísticas
            stats = AlertaController.get_estadisticas()
            self.status_label.setText(
                f"Total: {stats['total']} alertas | "
                f"🔴 {stats['alta']} altas | "
                f"🟠 {stats['media']} medias | "
                f"🟡 {stats['baja']} bajas"
            )
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cargar alertas: {str(e)}")
    
    def display_alertas(self, alertas):
        """Muestra alertas en la tabla"""
        self.table.setRowCount(0)
        
        for alerta in alertas:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # Prioridad
            prioridad = alerta['prioridad']
            if prioridad == 'alta':
                text = "🔴 Alta"
                color = QColor(231, 76, 60)
            elif prioridad == 'media':
                text = "🟠 Media"
                color = QColor(230, 126, 34)
            else:
                text = "🟡 Baja"
                color = QColor(241, 196, 15)
            
            prioridad_item = QTableWidgetItem(text)
            prioridad_item.setBackground(color)
            prioridad_item.setForeground(QColor(255, 255, 255))
            self.table.setItem(row, 0, prioridad_item)
            
            # Tipo
            tipo_text = "Caducidad" if alerta['tipo'] == 'caducidad' else "Stock Bajo"
            self.table.setItem(row, 1, QTableWidgetItem(tipo_text))
            
            # Producto
            self.table.setItem(row, 2, QTableWidgetItem(alerta['producto']))
            
            # Lote
            self.table.setItem(row, 3, QTableWidgetItem(alerta['numero_lote']))
            
            # Detalle
            self.table.setItem(row, 4, QTableWidgetItem(alerta['mensaje']))
    
    def filter_alertas(self):
        """Filtra alertas"""
        if not hasattr(self, 'all_alertas'):
            return
        
        search_text = self.search_input.text().lower()
        prioridad_filter = self.prioridad_filter.currentData()
        
        filtered = []
        for alerta in self.all_alertas:
            # Filtro por prioridad
            if prioridad_filter and alerta['prioridad'] != prioridad_filter:
                continue
            
            # Filtro por búsqueda
            if search_text:
                if not (
                    search_text in alerta['producto'].lower() or
                    search_text in alerta['numero_lote'].lower()
                ):
                    continue
            
            filtered.append(alerta)
        
        self.display_alertas(filtered)
    
    def abrir_configuracion(self):
        """Abre diálogo de configuración"""
        dialog = ConfiguracionDialog(self)
        if dialog.exec():
            self.load_alertas()  # Recargar con nueva configuración
