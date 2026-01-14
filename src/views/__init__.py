"""
Views - Componentes visuales de Farmakit
"""

from .base_window import BaseWindow
from .login_window import LoginWindow
from .main_window import MainWindow
from .dashboard_widget import DashboardWidget
from .users_widget import UsersWidget
from .user_form_dialog import UserFormDialog
from .change_password_dialog import ChangePasswordDialog
from .products_widget import ProductsWidget
from .product_form_dialog import ProductFormDialog
from .ubications_widget import UbicationsWidget
from .ubicacion_form_dialog import UbicacionFormDialog
from .lotes_widget import LotesWidget
from .lote_form_dialog import LoteFormDialog
from .movimientos_widget import MovimientosWidget
from .movimiento_form_dialog import MovimientoFormDialog
from .alertas_widget import AlertasWidget
from .scanner_widget import ScannerWidget
from .scan_result_widget import ScanResultWidget
from .scan_container_widget import ScanContainerWidget

__all__ = [
    "BaseWindow",
    "LoginWindow",
    "MainWindow",
    "DashboardWidget",
    "UsersWidget",
    "UserFormDialog",
    "ChangePasswordDialog",
    "ProductsWidget",
    "ProductFormDialog",
    "UbicationsWidget",
    "UbicacionFormDialog",
    "LotesWidget",
    "LoteFormDialog",
    "MovimientosWidget",
    "MovimientoFormDialog",
    "AlertasWidget",
    "ScannerWidget",
    "ScanResultWidget",
    "ScanContainerWidget",
]
