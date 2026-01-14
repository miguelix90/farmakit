"""
Login Window - Ventana de inicio de sesión

Permite a los usuarios autenticarse en el sistema
"""

from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QCheckBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QKeyEvent

from ..controllers.auth_controller import AuthController


class LoginWindow(QWidget):
    """Ventana de Login"""
    
    login_successful = Signal(object)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle("Farmakit - Inicio de Sesión")
        self.setFixedSize(450, 640)
        self.setStyleSheet("background-color: #f5f5f5;")
        
        self.setup_ui()
        self.connect_signals()
        self.center_on_screen()
        self._load_last_user()
    
    def center_on_screen(self):
        screen = self.screen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def setup_ui(self):
        """Configura UI usando posicionamiento absoluto"""
        
        # TÍTULO
        title = QLabel("FARMAKIT", self)
        title.setFont(QFont("Arial", 28, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; background: transparent;")
        title.setAlignment(Qt.AlignCenter)
        title.setGeometry(0, 40, 450, 40)
        
        # SUBTÍTULO
        subtitle = QLabel("Sistema de Gestión Farmacéutica", self)
        subtitle.setFont(QFont("Arial", 10))
        subtitle.setStyleSheet("color: #7f8c8d; background: transparent;")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setGeometry(0, 85, 450, 20)
        
        # HOSPITAL
        hospital = QLabel("Hospital Ramon y Cajal", self)
        hospital.setFont(QFont("Arial", 9))
        hospital.setStyleSheet("color: #95a5a6; background: transparent; font-style: italic;")
        hospital.setAlignment(Qt.AlignCenter)
        hospital.setGeometry(0, 110, 450, 20)
        
        # FRAME BLANCO (detrás de todo)
        frame_x = 50
        frame_y = 160
        frame_width = 350
        frame_height = 420
        
        frame_bg = QLabel(self)
        frame_bg.setStyleSheet("""
            background-color: white;
            border: 1px solid #dcdcdc;
            border-radius: 10px;
        """)
        frame_bg.setGeometry(frame_x, frame_y, frame_width, frame_height)
        frame_bg.lower()  # Enviar al fondo
        
        # Posición inicial dentro del frame
        y = frame_y + 30
        
        # Label Usuario
        user_label = QLabel("Usuario:", self)
        user_label.setFont(QFont("Arial", 11, QFont.Bold))
        user_label.setStyleSheet("color: #2c3e50; background: transparent;")
        user_label.setGeometry(frame_x + 35, y, 280, 25)
        y += 30
        
        # Campo Usuario
        self.username_input = QLineEdit(self)
        self.username_input.setPlaceholderText("Ingrese su nombre de usuario")
        self.username_input.setFont(QFont("Arial", 11))
        self.username_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 2px solid #dcdcdc;
                border-radius: 5px;
                padding: 10px;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        self.username_input.setGeometry(frame_x + 35, y, 280, 45)
        y += 65
        
        # Label Contraseña
        pass_label = QLabel("Contraseña:", self)
        pass_label.setFont(QFont("Arial", 11, QFont.Bold))
        pass_label.setStyleSheet("color: #2c3e50; background: transparent;")
        pass_label.setGeometry(frame_x + 35, y, 280, 25)
        y += 30
        
        # Campo Contraseña
        self.password_input = QLineEdit(self)
        self.password_input.setPlaceholderText("Ingrese su contraseña")
        self.password_input.setFont(QFont("Arial", 11))
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 2px solid #dcdcdc;
                border-radius: 5px;
                padding: 10px;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        self.password_input.setGeometry(frame_x + 35, y, 280, 45)
        y += 65
        
        # Checkbox
        self.remember_checkbox = QCheckBox("Recordar usuario", self)
        self.remember_checkbox.setFont(QFont("Arial", 10))
        self.remember_checkbox.setStyleSheet("""
            QCheckBox {
                color: #7f8c8d;
                background: transparent;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border: 2px solid #bdc3c7;
                border-radius: 4px;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                background-color: #3498db;
                border: 2px solid #3498db;
            }
        """)
        self.remember_checkbox.setGeometry(frame_x + 35, y, 280, 30)
        y += 45
        
        # Botón Login
        self.login_button = QPushButton("Iniciar Sesión", self)
        self.login_button.setFont(QFont("Arial", 12, QFont.Bold))
        self.login_button.setCursor(Qt.PointingHandCursor)
        self.login_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.login_button.setGeometry(frame_x + 35, y, 280, 50)
        y += 60
        
        # Label Error
        self.error_label = QLabel("", self)
        self.error_label.setFont(QFont("Arial", 9))
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.setWordWrap(True)
        self.error_label.setStyleSheet("""
            QLabel {
                color: #e74c3c;
                background-color: #fadbd8;
                border: 1px solid #e74c3c;
                border-radius: 5px;
                padding: 8px;
            }
        """)
        self.error_label.setGeometry(frame_x + 35, y, 280, 45)
        self.error_label.setVisible(False)
        
        # Versión
        version = QLabel("Versión 1.0.0-beta", self)
        version.setFont(QFont("Arial", 8))
        version.setStyleSheet("color: #95a5a6; background: transparent;")
        version.setAlignment(Qt.AlignCenter)
        version.setGeometry(0, 600, 450, 20)
    
    def connect_signals(self):
        self.login_button.clicked.connect(self._handle_login)
        self.username_input.returnPressed.connect(self._handle_login)
        self.password_input.returnPressed.connect(self._handle_login)
    
    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)
    
    def _handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        self.error_label.setVisible(False)
        
        if not username:
            self._show_error("Por favor, ingrese su nombre de usuario")
            self.username_input.setFocus()
            return
        
        if not password:
            self._show_error("Por favor, ingrese su contraseña")
            self.password_input.setFocus()
            return
        
        self.login_button.setEnabled(False)
        self.login_button.setText("Iniciando sesión...")
        
        success, message, user = AuthController.login(username, password)
        
        self.login_button.setEnabled(True)
        self.login_button.setText("Iniciar Sesión")
        
        if success:
            if self.remember_checkbox.isChecked():
                self._save_last_user(username)
            else:
                self._clear_last_user()
            
            self.login_successful.emit(user)
            self.close()
        else:
            self._show_error(message)
            self.password_input.clear()
            self.password_input.setFocus()
    
    def _show_error(self, message: str):
        self.error_label.setText(f"❌ {message}")
        self.error_label.setVisible(True)
    
    def _load_last_user(self):
        try:
            from pathlib import Path
            project_root = Path(__file__).parent.parent.parent
            config_file = project_root / "data" / ".last_user"
            
            if config_file.exists():
                with open(config_file, "r") as f:
                    last_user = f.read().strip()
                    if last_user:
                        self.username_input.setText(last_user)
                        self.remember_checkbox.setChecked(True)
                        self.password_input.setFocus()
        except Exception:
            pass
    
    def _save_last_user(self, username: str):
        try:
            from pathlib import Path
            project_root = Path(__file__).parent.parent.parent
            config_file = project_root / "data" / ".last_user"
            
            with open(config_file, "w") as f:
                f.write(username)
        except Exception:
            pass
    
    def _clear_last_user(self):
        try:
            from pathlib import Path
            project_root = Path(__file__).parent.parent.parent
            config_file = project_root / "data" / ".last_user"
            
            if config_file.exists():
                config_file.unlink()
        except Exception:
            pass
