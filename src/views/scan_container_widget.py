"""
Scan Container Widget - Contenedor del sistema de escaneo

Gestiona el flujo entre escaneo y resultados
"""

from PySide6.QtWidgets import QWidget, QStackedWidget, QVBoxLayout
from PySide6.QtCore import Qt

from .scanner_widget import ScannerWidget
from .scan_result_widget import ScanResultWidget


class ScanContainerWidget(QWidget):
    """
    Contenedor del sistema de escaneo
    
    Gestiona la navegación entre escaneo y resultados
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Stack widget para cambiar entre pantallas
        self.stack = QStackedWidget()
        
        # Pantalla de escaneo
        self.scanner_widget = ScannerWidget()
        self.scanner_widget.code_detected.connect(self.on_code_detected)
        self.stack.addWidget(self.scanner_widget)  # Index 0
        
        # Pantalla de resultados
        self.result_widget = ScanResultWidget()
        self.result_widget.back_to_scanner.connect(self.show_scanner)
        self.stack.addWidget(self.result_widget)  # Index 1
        
        layout.addWidget(self.stack)
        
        # Mostrar escáner por defecto
        self.stack.setCurrentIndex(0)
    
    def on_code_detected(self, code_data: dict):
        """
        Maneja la detección de un código
        
        Args:
            code_data: {'type': str, 'data': str}
        """
        # Detener escaneo
        self.scanner_widget.stop_scanning()
        
        # Mostrar resultados
        self.result_widget.show_result(code_data)
        self.stack.setCurrentIndex(1)
    
    def show_scanner(self):
        """Muestra la pantalla de escaneo"""
        self.stack.setCurrentIndex(0)
