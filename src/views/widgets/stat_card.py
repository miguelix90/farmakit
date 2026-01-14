"""
Stat Card Widget - Tarjeta de estadística

Widget reutilizable para mostrar estadísticas en el dashboard
"""

from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class StatCard(QFrame):
    """
    Tarjeta de estadística
    
    Muestra un ícono, título y valor de una estadística
    """
    
    def __init__(self, icon: str, title: str, value: str, color: str = "#3498db", parent=None):
        """
        Inicializa la tarjeta
        
        Args:
            icon: Emoji o texto del ícono
            title: Título de la estadística
            value: Valor a mostrar
            color: Color del borde (hex)
            parent: Widget padre
        """
        super().__init__(parent)
        
        self.icon = icon
        self.title = title
        self.value = value
        self.color = color
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura la interfaz"""
        # Estilo SOLO para el QFrame
        self.setStyleSheet(f"""
            StatCard {{
                background-color: white;
                border: 2px solid {self.color};
                border-radius: 10px;
                padding: 15px;
            }}
            StatCard:hover {{
                border: 3px solid {self.color};
                background-color: #f8f9fa;
            }}
        """)
        
        self.setMinimumSize(150, 110)
        self.setMaximumSize(220, 140)
        
        # Layout
        layout = QVBoxLayout(self)
        layout.setSpacing(5)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Ícono
        icon_label = QLabel(self.icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 28))
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("background: transparent; border: none;")
        icon_label.setAttribute(Qt.WA_TranslucentBackground, True)
        layout.addWidget(icon_label)
        
        # Valor
        self.value_label = QLabel(str(self.value))
        self.value_label.setFont(QFont("Arial", 24, QFont.Bold))
        self.value_label.setAlignment(Qt.AlignCenter)
        self.value_label.setStyleSheet(f"color: {self.color}; background: transparent; border: none;")
        self.value_label.setAttribute(Qt.WA_TranslucentBackground, True)
        layout.addWidget(self.value_label)
        
        # Título
        title_label = QLabel(self.title)
        title_label.setFont(QFont("Arial", 9))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #7f8c8d; background: transparent; border: none;")
        title_label.setWordWrap(True)
        title_label.setAttribute(Qt.WA_TranslucentBackground, True)
        layout.addWidget(title_label)
    
    def update_value(self, new_value: str):
        """Actualiza el valor mostrado"""
        self.value = new_value
        self.value_label.setText(str(new_value))
