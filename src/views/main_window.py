"""
Main Window - Ventana principal de la aplicación

Contiene el menú lateral de navegación y el área de contenido
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from ..controllers.session_manager import session_manager
from ..controllers.auth_controller import AuthController
from .dashboard_widget import DashboardWidget
from .users_widget import UsersWidget
from .products_widget import ProductsWidget
from .ubications_widget import UbicationsWidget
from .lotes_widget import LotesWidget
from .movimientos_widget import MovimientosWidget
from .alertas_widget import AlertasWidget
from .scan_container_widget import ScanContainerWidget


class MainWindow(QMainWindow):
    """
    Ventana principal de Farmakit
    
    Incluye:
    - Barra superior con info del usuario
    - Menú lateral de navegación
    - Área de contenido central
    - Barra de estado
    """
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Farmakit - Sistema de Gestión Farmacéutica")
        self.setMinimumSize(1200, 700)
        
        self.setup_ui()
        self.center_on_screen()
    
    def center_on_screen(self):
        """Centra la ventana en la pantalla"""
        screen = self.screen().geometry()
        window = self.frameGeometry()
        center_point = screen.center()
        window.moveCenter(center_point)
        self.move(window.topLeft())
    
    def setup_ui(self):
        """Configura la interfaz"""
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal (vertical)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # ====================================================================
        # BARRA SUPERIOR
        # ====================================================================
        
        top_bar = self._create_top_bar()
        main_layout.addWidget(top_bar)
        
        # ====================================================================
        # ÁREA PRINCIPAL (menú + contenido)
        # ====================================================================
        
        content_layout = QHBoxLayout()
        content_layout.setSpacing(0)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        # Menú lateral
        sidebar = self._create_sidebar()
        content_layout.addWidget(sidebar)
        
        # Área de contenido
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("background: #f5f5f5;")
        
        # Añadir widgets de contenido
        self.dashboard_widget = DashboardWidget()
        self.content_stack.addWidget(self.dashboard_widget)  # 0
        
        # Widget de Gestión de Usuarios
        self.usuarios_widget = UsersWidget()
        self.content_stack.addWidget(self.usuarios_widget)  # 1
        
        # Widget de Gestión de Productos
        self.productos_widget = ProductsWidget()
        self.content_stack.addWidget(self.productos_widget)  # 2
        
        # Widget de Gestión de Lotes
        self.lotes_widget = LotesWidget()
        self.content_stack.addWidget(self.lotes_widget)  # 3
        
        # Widget de Gestión de Ubicaciones
        self.ubicaciones_widget = UbicationsWidget()
        self.content_stack.addWidget(self.ubicaciones_widget)  # 4
        
        # Widget de Gestión de Movimientos
        self.movimientos_widget = MovimientosWidget()
        self.content_stack.addWidget(self.movimientos_widget)  # 5
        
        # Widget de Gestión de Alertas
        self.alertas_widget = AlertasWidget()
        self.content_stack.addWidget(self.alertas_widget)  # 6
        
        # Widget de Escaneo (NUEVO)
        self.scanner_widget = ScanContainerWidget()
        self.content_stack.addWidget(self.scanner_widget)  # 7
        
        content_layout.addWidget(self.content_stack, 1)
        
        main_layout.addLayout(content_layout, 1)
        
        # ====================================================================
        # BARRA DE ESTADO
        # ====================================================================
        
        status_bar = self._create_status_bar()
        main_layout.addWidget(status_bar)
    
    def _create_top_bar(self):
        """Crea la barra superior"""
        bar = QFrame()
        bar.setStyleSheet("""
            QFrame {
                background-color: #34495e;
                border-bottom: 3px solid #3498db;
            }
        """)
        bar.setFixedHeight(60)
        
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 10, 20, 10)
        
        # Título
        title = QLabel("FARMAKIT")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("color: white;")
        layout.addWidget(title)
        
        layout.addStretch()
        
        # Info del usuario
        user = session_manager.get_current_user()
        user_info = QLabel(f"👤 {user['full_name']} ({user['role']})")
        user_info.setFont(QFont("Arial", 10))
        user_info.setStyleSheet("color: #ecf0f1;")
        layout.addWidget(user_info)
        
        # Botón cerrar sesión
        logout_btn = QPushButton("Cerrar Sesión")
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        logout_btn.setCursor(Qt.PointingHandCursor)
        logout_btn.clicked.connect(self._handle_logout)
        layout.addWidget(logout_btn)
        
        return bar
    
    def _create_sidebar(self):
        """Crea el menú lateral"""
        sidebar = QFrame()
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border-right: 2px solid #34495e;
            }
        """)
        sidebar.setFixedWidth(220)
        
        layout = QVBoxLayout(sidebar)
        layout.setSpacing(5)
        layout.setContentsMargins(10, 20, 10, 20)
        
        # Título del menú
        menu_title = QLabel("NAVEGACIÓN")
        menu_title.setFont(QFont("Arial", 10, QFont.Bold))
        menu_title.setStyleSheet("color: #95a5a6; padding: 10px;")
        layout.addWidget(menu_title)
        
        # Botones del menú
        self.menu_buttons = {}
        
        menu_items = [
            ("dashboard", "📊 Inicio", 0),
            ("escanear", "📷 Escanear", 7),  # NUEVO - Posición destacada
            ("usuarios", "👥 Usuarios", 1),
            ("productos", "📦 Productos", 2),
            ("lotes", "🏷️ Lotes", 3),
            ("ubicaciones", "📍 Ubicaciones", 4),
            ("movimientos", "📋 Movimientos", 5),
            ("alertas", "⚠️ Alertas", 6),
        ]
        
        for key, label, index in menu_items:
            btn = self._create_menu_button(label, index)
            self.menu_buttons[key] = btn
            layout.addWidget(btn)
            
            # Separador después del botón Escanear
            if key == "escanear":
                separator = QFrame()
                separator.setFrameShape(QFrame.HLine)
                separator.setStyleSheet("background-color: #34495e; margin: 10px 0;")
                separator.setFixedHeight(2)
                layout.addWidget(separator)
        
        # Marcar Dashboard como activo por defecto
        self.menu_buttons["dashboard"].setProperty("active", True)
        self.menu_buttons["dashboard"].style().unpolish(self.menu_buttons["dashboard"])
        self.menu_buttons["dashboard"].style().polish(self.menu_buttons["dashboard"])
        
        layout.addStretch()
        
        return sidebar
    
    def _create_menu_button(self, text: str, index: int):
        """Crea un botón del menú"""
        btn = QPushButton(text)
        btn.setFont(QFont("Arial", 11))
        
        # Estilo especial para el botón de escaneo
        if "📷" in text:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #27ae60;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    text-align: left;
                    padding: 12px 15px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #229954;
                }
                QPushButton[active="true"] {
                    background-color: #1e8449;
                    font-weight: bold;
                }
            """)
        else:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #ecf0f1;
                    border: none;
                    border-radius: 5px;
                    text-align: left;
                    padding: 12px 15px;
                }
                QPushButton:hover {
                    background-color: #34495e;
                }
                QPushButton[active="true"] {
                    background-color: #3498db;
                    font-weight: bold;
                }
            """)
        
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda: self._change_view(index, btn))
        
        return btn
    
    def _create_status_bar(self):
        """Crea la barra de estado"""
        bar = QFrame()
        bar.setStyleSheet("""
            QFrame {
                background-color: #ecf0f1;
                border-top: 1px solid #bdc3c7;
            }
        """)
        bar.setFixedHeight(30)
        
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 5, 20, 5)
        
        # Estado
        status = QLabel("✅ Conectado")
        status.setStyleSheet("color: #27ae60; font-size: 9pt;")
        layout.addWidget(status)
        
        layout.addStretch()
        
        # Info de BD
        db_info = QLabel("📁 Base de datos: OK")
        db_info.setStyleSheet("color: #7f8c8d; font-size: 9pt;")
        layout.addWidget(db_info)
        
        # Versión
        version = QLabel("Versión: 1.0.0-beta | FASE 4: Escaneo")
        version.setStyleSheet("color: #95a5a6; font-size: 9pt;")
        layout.addWidget(version)
        
        return bar
    
    def _change_view(self, index: int, clicked_btn: QPushButton):
        """Cambia la vista del área de contenido"""
        # Cambiar a la vista seleccionada
        self.content_stack.setCurrentIndex(index)
        
        # Actualizar botones activos
        for btn in self.menu_buttons.values():
            btn.setProperty("active", False)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        
        clicked_btn.setProperty("active", True)
        clicked_btn.style().unpolish(clicked_btn)
        clicked_btn.style().polish(clicked_btn)
        
        # Si es el dashboard, refrescar datos
        if index == 0:
            self.dashboard_widget.refresh()
    
    def _handle_logout(self):
        """Maneja el cierre de sesión"""
        success, message = AuthController.logout()
        print(message)
        self.close()
        
        # Mostrar ventana de login nuevamente
        from PySide6.QtWidgets import QApplication
        QApplication.quit()
