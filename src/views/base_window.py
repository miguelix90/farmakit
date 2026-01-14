"""
Base Window - Clase base para todas las ventanas de la aplicación

Proporciona funcionalidad común a todas las ventanas
"""

from PySide6.QtWidgets import QWidget, QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from pathlib import Path


class BaseWindow(QWidget):
    """
    Clase base para todas las ventanas de Farmakit
    
    Proporciona:
    - Configuración común de ventanas
    - Métodos de utilidad para mensajes
    - Gestión de iconos
    - Estilos base
    """
    
    def __init__(self, parent=None):
        """
        Inicializa la ventana base
        
        Args:
            parent: Widget padre (opcional)
        """
        super().__init__(parent)
        self._setup_window()
    
    def _setup_window(self):
        """Configuración inicial de la ventana"""
        # Aplicar estilos si existe archivo QSS
        self._apply_stylesheet()
        
        # Configurar icono de la aplicación
        self._set_window_icon()
    
    def _apply_stylesheet(self):
        """Aplica hoja de estilos desde archivo QSS"""
        # DESACTIVADO: Los estilos se aplican inline en Python
        # para evitar conflictos con selectores CSS de Qt
        pass
    
    def _set_window_icon(self):
        """Establece el icono de la ventana"""
        try:
            project_root = Path(__file__).parent.parent.parent
            icon_file = project_root / "resources" / "icons" / "app_icon.ico"
            
            if icon_file.exists():
                self.setWindowIcon(QIcon(str(icon_file)))
        except Exception as e:
            print(f"⚠️  No se pudo cargar el icono: {e}")
    
    # ========================================================================
    # MÉTODOS DE MENSAJES
    # ========================================================================
    
    def show_info(self, title: str, message: str):
        """
        Muestra un mensaje informativo
        
        Args:
            title: Título del mensaje
            message: Contenido del mensaje
        """
        QMessageBox.information(self, title, message)
    
    def show_warning(self, title: str, message: str):
        """
        Muestra un mensaje de advertencia
        
        Args:
            title: Título del mensaje
            message: Contenido del mensaje
        """
        QMessageBox.warning(self, title, message)
    
    def show_error(self, title: str, message: str):
        """
        Muestra un mensaje de error
        
        Args:
            title: Título del mensaje
            message: Contenido del mensaje
        """
        QMessageBox.critical(self, title, message)
    
    def show_question(self, title: str, message: str) -> bool:
        """
        Muestra un mensaje de pregunta (Sí/No)
        
        Args:
            title: Título del mensaje
            message: Contenido del mensaje
            
        Returns:
            True si el usuario selecciona Sí
        """
        reply = QMessageBox.question(
            self,
            title,
            message,
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        return reply == QMessageBox.Yes
    
    def show_success(self, message: str):
        """
        Muestra un mensaje de éxito
        
        Args:
            message: Contenido del mensaje
        """
        self.show_info("Éxito", message)
    
    # ========================================================================
    # MÉTODOS DE UTILIDAD
    # ========================================================================
    
    def center_on_screen(self):
        """Centra la ventana en la pantalla"""
        screen = self.screen().geometry()
        window = self.frameGeometry()
        center_point = screen.center()
        window.moveCenter(center_point)
        self.move(window.topLeft())
    
    def set_fixed_size_window(self, width: int, height: int):
        """
        Establece un tamaño fijo para la ventana
        
        Args:
            width: Ancho en píxeles
            height: Alto en píxeles
        """
        self.setFixedSize(width, height)
    
    def set_minimum_size_window(self, width: int, height: int):
        """
        Establece un tamaño mínimo para la ventana
        
        Args:
            width: Ancho mínimo en píxeles
            height: Alto mínimo en píxeles
        """
        self.setMinimumSize(width, height)
    
    # ========================================================================
    # MÉTODOS PARA SOBRESCRIBIR
    # ========================================================================
    
    def setup_ui(self):
        """
        Configura la interfaz de usuario
        
        Este método debe ser sobrescrito por las clases hijas
        """
        raise NotImplementedError("Las clases hijas deben implementar setup_ui()")
    
    def connect_signals(self):
        """
        Conecta señales y slots
        
        Este método debe ser sobrescrito por las clases hijas si es necesario
        """
        pass
    
    def closeEvent(self, event):
        """
        Maneja el evento de cierre de la ventana
        
        Args:
            event: Evento de cierre
        """
        # Puede ser sobrescrito por clases hijas para confirmación de cierre
        event.accept()
