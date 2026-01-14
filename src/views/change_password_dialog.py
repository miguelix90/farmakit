"""
Change Password Dialog - Diálogo para cambiar contraseña

Permite a los administradores cambiar la contraseña de cualquier usuario
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QFormLayout
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from ..controllers.user_controller import UserController


class ChangePasswordDialog(QDialog):
    """
    Diálogo para cambiar contraseña de usuario
    """
    
    def __init__(self, user_data, parent=None):
        """
        Inicializa el diálogo
        
        Args:
            user_data: Diccionario con datos del usuario
            parent: Widget padre
        """
        super().__init__(parent)
        
        self.user_data = user_data
        
        self.setWindowTitle("Cambiar Contraseña")
        self.setModal(True)
        self.setMinimumWidth(400)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Título
        title = QLabel("Cambiar Contraseña")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("color: #2c3e50;")
        layout.addWidget(title)
        
        # Info del usuario
        user_info = QLabel(f"Usuario: {self.user_data['username']}\nNombre: {self.user_data['full_name']}")
        user_info.setStyleSheet("color: #7f8c8d; font-size: 10pt; padding: 10px; background: #ecf0f1; border-radius: 5px;")
        layout.addWidget(user_info)
        
        # Formulario
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        # Nueva contraseña
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Mínimo 6 caracteres")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setStyleSheet(self._input_style())
        form_layout.addRow("Nueva contraseña:", self.password_input)
        
        # Confirmar contraseña
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Repetir contraseña")
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.setStyleSheet(self._input_style())
        form_layout.addRow("Confirmar:", self.confirm_password_input)
        
        layout.addLayout(form_layout)
        
        # Nota de seguridad
        note = QLabel("⚠️ La contraseña debe tener al menos 6 caracteres")
        note.setStyleSheet("color: #e67e22; font-size: 9pt; font-style: italic;")
        layout.addWidget(note)
        
        # Botones
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.setStyleSheet(self._button_style("#95a5a6", "#7f8c8d"))
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Cambiar Contraseña")
        save_btn.setStyleSheet(self._button_style("#e74c3c", "#c0392b"))
        save_btn.clicked.connect(self.change_password)
        buttons_layout.addWidget(save_btn)
        
        layout.addLayout(buttons_layout)
    
    def change_password(self):
        """Cambia la contraseña del usuario"""
        password = self.password_input.text()
        confirm = self.confirm_password_input.text()
        
        # Validaciones
        if not password:
            QMessageBox.warning(self, "Error", "La contraseña es obligatoria")
            return
        
        if password != confirm:
            QMessageBox.warning(self, "Error", "Las contraseñas no coinciden")
            return
        
        if len(password) < 6:
            QMessageBox.warning(self, "Error", "La contraseña debe tener al menos 6 caracteres")
            return
        
        # Confirmar acción
        reply = QMessageBox.question(
            self,
            "Confirmar",
            f"¿Está seguro de cambiar la contraseña del usuario '{self.user_data['username']}'?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        try:
            # Cambiar contraseña
            success, message = UserController.change_password(
                user_id=self.user_data['id'],
                new_password=password
            )
            
            if success:
                QMessageBox.information(
                    self,
                    "Éxito",
                    "Contraseña actualizada correctamente"
                )
                self.accept()
            else:
                QMessageBox.warning(self, "Error", message)
                
        except PermissionError as e:
            QMessageBox.critical(self, "Error de Permisos", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cambiar contraseña: {str(e)}")
    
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
                border: 2px solid #e74c3c;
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
