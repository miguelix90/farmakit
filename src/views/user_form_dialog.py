"""
User Form Dialog - Diálogo para crear/editar usuarios

Permite crear nuevos usuarios o editar existentes
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QComboBox, QPushButton, QMessageBox, QFormLayout
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from ..controllers.user_controller import UserController
from ..utils.constants import UserRole


class UserFormDialog(QDialog):
    """
    Diálogo para crear/editar usuarios
    """
    
    def __init__(self, user_data=None, parent=None):
        """
        Inicializa el diálogo
        
        Args:
            user_data: Diccionario con datos del usuario (None para nuevo)
            parent: Widget padre
        """
        super().__init__(parent)
        
        self.user_data = user_data
        self.is_edit_mode = user_data is not None
        
        self.setWindowTitle("Editar Usuario" if self.is_edit_mode else "Nuevo Usuario")
        self.setModal(True)
        self.setMinimumWidth(450)
        
        self.setup_ui()
        
        if self.is_edit_mode:
            self.load_user_data()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Título
        title = QLabel("Editar Usuario" if self.is_edit_mode else "Nuevo Usuario")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("color: #2c3e50;")
        layout.addWidget(title)
        
        # Formulario
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        # Username
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Nombre de usuario")
        self.username_input.setStyleSheet(self._input_style())
        if self.is_edit_mode:
            self.username_input.setEnabled(False)  # No editable en modo edición
        form_layout.addRow("Usuario:", self.username_input)
        
        # Nombre completo
        self.fullname_input = QLineEdit()
        self.fullname_input.setPlaceholderText("Nombre completo")
        self.fullname_input.setStyleSheet(self._input_style())
        form_layout.addRow("Nombre:", self.fullname_input)
        
        # Email
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("correo@hospital.es")
        self.email_input.setStyleSheet(self._input_style())
        form_layout.addRow("Email:", self.email_input)
        
        # Rol
        self.role_combo = QComboBox()
        self.role_combo.addItem("Admin", UserRole.ADMIN)
        self.role_combo.addItem("Farmacia", UserRole.FARMACIA)
        self.role_combo.addItem("Investigador", UserRole.INVESTIGADOR)
        self.role_combo.addItem("Auditor", UserRole.AUDITOR)
        self.role_combo.setStyleSheet(self._combo_style())
        form_layout.addRow("Rol:", self.role_combo)
        
        # Contraseña (solo en modo crear)
        if not self.is_edit_mode:
            self.password_input = QLineEdit()
            self.password_input.setPlaceholderText("Mínimo 6 caracteres")
            self.password_input.setEchoMode(QLineEdit.Password)
            self.password_input.setStyleSheet(self._input_style())
            form_layout.addRow("Contraseña:", self.password_input)
            
            self.confirm_password_input = QLineEdit()
            self.confirm_password_input.setPlaceholderText("Repetir contraseña")
            self.confirm_password_input.setEchoMode(QLineEdit.Password)
            self.confirm_password_input.setStyleSheet(self._input_style())
            form_layout.addRow("Confirmar:", self.confirm_password_input)
        
        layout.addLayout(form_layout)
        
        # Botones
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.setStyleSheet(self._button_style("#95a5a6", "#7f8c8d"))
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Guardar" if self.is_edit_mode else "Crear")
        save_btn.setStyleSheet(self._button_style("#3498db", "#2980b9"))
        save_btn.clicked.connect(self.save_user)
        buttons_layout.addWidget(save_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_user_data(self):
        """Carga los datos del usuario en el formulario"""
        if not self.user_data:
            return
        
        self.username_input.setText(self.user_data['username'])
        self.fullname_input.setText(self.user_data['full_name'])
        self.email_input.setText(self.user_data['email'] or "")
        
        # Seleccionar rol
        # role_value viene como string desde get_all_users()
        role_value = self.user_data['role']
        for i in range(self.role_combo.count()):
            combo_data = self.role_combo.itemData(i)
            # Obtener el valor del enum
            combo_value = combo_data.value if hasattr(combo_data, 'value') else combo_data
            if combo_value == role_value:
                self.role_combo.setCurrentIndex(i)
                break
    
    def save_user(self):
        """Guarda el usuario (crear o editar)"""
        # Validar campos
        username = self.username_input.text().strip()
        fullname = self.fullname_input.text().strip()
        email = self.email_input.text().strip()
        role = self.role_combo.currentData()
        
        if not username:
            QMessageBox.warning(self, "Error", "El nombre de usuario es obligatorio")
            return
        
        if not fullname:
            QMessageBox.warning(self, "Error", "El nombre completo es obligatorio")
            return
        
        # Validar contraseña en modo crear
        if not self.is_edit_mode:
            password = self.password_input.text()
            confirm = self.confirm_password_input.text()
            
            if not password:
                QMessageBox.warning(self, "Error", "La contraseña es obligatoria")
                return
            
            if password != confirm:
                QMessageBox.warning(self, "Error", "Las contraseñas no coinciden")
                return
            
            if len(password) < 6:
                QMessageBox.warning(self, "Error", "La contraseña debe tener al menos 6 caracteres")
                return
        
        try:
            if self.is_edit_mode:
                # Editar usuario existente
                success, message = UserController.update_user(
                    user_id=self.user_data['id'],
                    full_name=fullname,
                    email=email if email else None,
                    role=role
                )
            else:
                # Crear nuevo usuario
                success, message, user = UserController.create_user(
                    username=username,
                    password=password,
                    full_name=fullname,
                    role=role,
                    email=email if email else None
                )
            
            if success:
                QMessageBox.information(
                    self,
                    "Éxito",
                    f"Usuario {'actualizado' if self.is_edit_mode else 'creado'} correctamente"
                )
                self.accept()
            else:
                QMessageBox.warning(self, "Error", message)
                
        except PermissionError as e:
            QMessageBox.critical(self, "Error de Permisos", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar usuario: {str(e)}")
    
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
                border: 2px solid #3498db;
            }
        """
    
    def _combo_style(self):
        """Estilo para combobox"""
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
