"""
Users Widget - Gestión de usuarios

Vista principal para gestión de usuarios con tabla y acciones CRUD
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QMenu
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QCursor

from ..controllers.user_controller import UserController
from ..controllers.session_manager import session_manager
from .user_form_dialog import UserFormDialog
from .change_password_dialog import ChangePasswordDialog


class UsersWidget(QWidget):
    """
    Widget de gestión de usuarios
    
    Permite listar, crear, editar y eliminar usuarios
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.load_users()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # ====================================================================
        # HEADER
        # ====================================================================
        
        header_layout = QHBoxLayout()
        
        title = QLabel("👥 Gestión de Usuarios")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # ====================================================================
        # TOOLBAR
        # ====================================================================
        
        toolbar_layout = QHBoxLayout()
        
        # Búsqueda
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Buscar por nombre o usuario...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #dcdcdc;
                border-radius: 5px;
                font-size: 10pt;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        self.search_input.setMaximumWidth(300)
        self.search_input.textChanged.connect(self.filter_users)
        toolbar_layout.addWidget(self.search_input)
        
        toolbar_layout.addStretch()
        
        # Botón nuevo usuario
        new_user_btn = QPushButton("➕ Nuevo Usuario")
        new_user_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 11pt;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        new_user_btn.setCursor(QCursor(Qt.PointingHandCursor))
        new_user_btn.clicked.connect(self.create_user)
        
        # Deshabilitar si no es admin
        if not session_manager.is_admin():
            new_user_btn.setEnabled(False)
            new_user_btn.setToolTip("Solo administradores pueden crear usuarios")
        
        toolbar_layout.addWidget(new_user_btn)
        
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
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        refresh_btn.setCursor(QCursor(Qt.PointingHandCursor))
        refresh_btn.clicked.connect(self.load_users)
        toolbar_layout.addWidget(refresh_btn)
        
        layout.addLayout(toolbar_layout)
        
        # ====================================================================
        # TABLA
        # ====================================================================
        
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Username", "Nombre Completo", "Email", "Rol", "Estado", "Acciones"
        ])
        
        # Configurar tabla
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #dcdcdc;
                border-radius: 5px;
                gridline-color: #ecf0f1;
            }
            QTableWidget::item {
                padding: 10px;
            }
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
        
        # Ajustar columnas
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
        # ====================================================================
        # FOOTER
        # ====================================================================
        
        self.status_label = QLabel()
        self.status_label.setStyleSheet("color: #7f8c8d; font-size: 10pt;")
        layout.addWidget(self.status_label)
    
    def load_users(self):
        """Carga los usuarios en la tabla"""
        try:
            users = UserController.get_all_users()
            
            self.table.setRowCount(0)
            
            for user in users:
                row = self.table.rowCount()
                self.table.insertRow(row)
                
                # Username
                self.table.setItem(row, 0, QTableWidgetItem(user['username']))
                
                # Nombre completo
                self.table.setItem(row, 1, QTableWidgetItem(user['full_name']))
                
                # Email
                email = user['email'] or "-"
                self.table.setItem(row, 2, QTableWidgetItem(email))
                
                # Rol
                self.table.setItem(row, 3, QTableWidgetItem(user['role']))
                
                # Estado
                estado = "✅ Activo" if user['is_active'] else "❌ Inactivo"
                estado_item = QTableWidgetItem(estado)
                if user['is_active']:
                    estado_item.setForeground(Qt.darkGreen)
                else:
                    estado_item.setForeground(Qt.red)
                self.table.setItem(row, 4, estado_item)
                
                # Botón de acciones
                actions_btn = QPushButton("⚙️ Acciones")
                actions_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #95a5a6;
                        color: white;
                        border: none;
                        border-radius: 3px;
                        padding: 5px 10px;
                    }
                    QPushButton:hover {
                        background-color: #7f8c8d;
                    }
                """)
                actions_btn.setCursor(QCursor(Qt.PointingHandCursor))
                actions_btn.clicked.connect(lambda checked, u=user: self.show_actions_menu(u))
                self.table.setCellWidget(row, 5, actions_btn)
            
            # Actualizar estadísticas
            total = len(users)
            activos = sum(1 for u in users if u['is_active'])
            self.status_label.setText(f"Total: {total} usuarios | Activos: {activos}")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cargar usuarios: {str(e)}")
    
    def filter_users(self, search_text):
        """Filtra usuarios por texto de búsqueda"""
        for row in range(self.table.rowCount()):
            username = self.table.item(row, 0).text().lower()
            fullname = self.table.item(row, 1).text().lower()
            search = search_text.lower()
            
            # Mostrar/ocultar fila según coincida
            if search in username or search in fullname:
                self.table.setRowHidden(row, False)
            else:
                self.table.setRowHidden(row, True)
    
    def show_actions_menu(self, user):
        """Muestra menú de acciones para un usuario"""
        menu = QMenu(self)
        
        # Editar
        edit_action = menu.addAction("✏️ Editar")
        edit_action.triggered.connect(lambda: self.edit_user(user))
        
        # Cambiar contraseña
        password_action = menu.addAction("🔑 Cambiar Contraseña")
        password_action.triggered.connect(lambda: self.change_user_password(user))
        
        menu.addSeparator()
        
        # Toggle estado
        if user['is_active']:
            toggle_action = menu.addAction("❌ Desactivar")
        else:
            toggle_action = menu.addAction("✅ Activar")
        toggle_action.triggered.connect(lambda: self.toggle_user_status(user))
        
        # Eliminar
        menu.addSeparator()
        delete_action = menu.addAction("🗑️ Eliminar")
        delete_action.triggered.connect(lambda: self.delete_user(user))
        
        # Deshabilitar acciones si no es admin
        if not session_manager.is_admin():
            edit_action.setEnabled(False)
            password_action.setEnabled(False)
            toggle_action.setEnabled(False)
            delete_action.setEnabled(False)
        
        # Mostrar menú
        menu.exec(QCursor.pos())
    
    def create_user(self):
        """Abre diálogo para crear usuario"""
        dialog = UserFormDialog(parent=self)
        if dialog.exec():
            self.load_users()
    
    def edit_user(self, user):
        """Abre diálogo para editar usuario"""
        dialog = UserFormDialog(user_data=user, parent=self)
        if dialog.exec():
            self.load_users()
    
    def change_user_password(self, user):
        """Abre diálogo para cambiar contraseña"""
        dialog = ChangePasswordDialog(user_data=user, parent=self)
        if dialog.exec():
            # No es necesario recargar usuarios (solo cambió la contraseña)
            pass
    
    def toggle_user_status(self, user):
        """Activa/desactiva un usuario"""
        try:
            action = "desactivar" if user['is_active'] else "activar"
            reply = QMessageBox.question(
                self,
                "Confirmar",
                f"¿Desea {action} al usuario '{user['username']}'?",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                success, message = UserController.toggle_user_status(user['id'])
                
                if success:
                    QMessageBox.information(self, "Éxito", message)
                    self.load_users()
                else:
                    QMessageBox.warning(self, "Error", message)
                    
        except PermissionError as e:
            QMessageBox.critical(self, "Error de Permisos", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cambiar estado: {str(e)}")
    
    def delete_user(self, user):
        """Elimina un usuario"""
        try:
            reply = QMessageBox.question(
                self,
                "Confirmar Eliminación",
                f"¿Está seguro de eliminar al usuario '{user['username']}'?\n\n"
                "Esta acción no se puede deshacer.",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                success, message = UserController.delete_user(user['id'])
                
                if success:
                    QMessageBox.information(self, "Éxito", "Usuario eliminado correctamente")
                    self.load_users()
                else:
                    QMessageBox.warning(self, "Error", message)
                    
        except PermissionError as e:
            QMessageBox.critical(self, "Error de Permisos", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al eliminar usuario: {str(e)}")
