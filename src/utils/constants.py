"""
Constantes y Enumeraciones del sistema Farmakit

Este módulo define todos los valores constantes y enumeraciones
utilizados en la aplicación para mantener consistencia.
"""

from enum import Enum


# ============================================================================
# ROLES DE USUARIO
# ============================================================================

class UserRole(str, Enum):
    """
    Roles de usuario en el sistema
    
    - ADMIN: Acceso completo al sistema
    - FARMACIA: Gestión de productos, lotes y movimientos
    - INVESTIGADOR: Consulta de stock y reservas
    - AUDITOR: Solo lectura, acceso a reportes
    """
    ADMIN = "Admin"
    FARMACIA = "Farmacia"
    INVESTIGADOR = "Investigador"
    AUDITOR = "Auditor"


# ============================================================================
# TIPOS DE UBICACIÓN
# ============================================================================

class TipoUbicacion(str, Enum):
    """
    Tipos de ubicación en el almacén (jerárquico)
    
    - HABITACION: Nivel superior (ej: H1, H2)
    - REPISA: Nivel medio (ej: R1, R2, R3, R4)
    - BALDA: Nivel inferior (ej: B1, B2, B3, B4, B5)
    """
    HABITACION = "Habitacion"
    REPISA = "Repisa"
    BALDA = "Balda"


# ============================================================================
# ESTADOS DE LOTE
# ============================================================================

class EstadoLote(str, Enum):
    """
    Estados posibles de un lote de medicamento
    
    - DISPONIBLE: Lote activo y disponible para uso
    - BLOQUEADO: Lote bloqueado manualmente (no usar)
    - PROXIMO_A_CADUCAR: Lote próximo a caducar (<=90 días)
    - CADUCADO: Lote caducado automáticamente
    - AGOTADO: Lote sin stock (cantidad = 0)
    """
    DISPONIBLE = "Disponible"
    BLOQUEADO = "Bloqueado"
    PROXIMO_A_CADUCAR = "ProximoACaducar"
    CADUCADO = "Caducado"
    AGOTADO = "Agotado"


# ============================================================================
# TIPOS DE MOVIMIENTO
# ============================================================================

class TipoMovimiento(str, Enum):
    """
    Tipos de movimiento de stock (para auditoría)
    
    - ENTRADA: Entrada de nuevo stock al almacén
    - SALIDA: Salida de stock del almacén
    - AJUSTE: Ajuste de inventario (corrección)
    - TRANSFERENCIA: Movimiento entre ubicaciones
    """
    ENTRADA = "Entrada"
    SALIDA = "Salida"
    AJUSTE = "Ajuste"
    TRANSFERENCIA = "Transferencia"


# ============================================================================
# TIPOS DE ALERTA
# ============================================================================

class TipoAlerta(str, Enum):
    """
    Tipos de alerta del sistema
    
    - CADUCIDAD_90: Alerta 90 días antes de caducidad
    - CADUCIDAD_30: Alerta 30 días antes de caducidad
    - STOCK_BAJO: Alerta de stock bajo (opcional)
    """
    CADUCIDAD_90 = "Caducidad_90"
    CADUCIDAD_30 = "Caducidad_30"
    STOCK_BAJO = "Stock_Bajo"


# ============================================================================
# ESTADOS DE ALERTA
# ============================================================================

class EstadoAlerta(str, Enum):
    """
    Estados de una alerta
    
    - PENDIENTE: Alerta generada, no vista
    - VISTA: Alerta vista por usuario
    - RESUELTA: Alerta resuelta (stock usado/eliminado)
    """
    PENDIENTE = "Pendiente"
    VISTA = "Vista"
    RESUELTA = "Resuelta"


# ============================================================================
# CONFIGURACIÓN DE ALMACÉN
# ============================================================================

# Estructura inicial del almacén
ALMACEN_CONFIG = {
    "num_habitaciones": 2,
    "repisas_por_habitacion": 4,
    "baldas_por_repisa": 5,
    "capacidad_default_balda": 100  # Unidades
}

# Días antes de caducidad para generar alertas
DIAS_ALERTA_CADUCIDAD = {
    "alerta_90": 90,
    "alerta_30": 30
}

# ============================================================================
# VALIDACIÓN
# ============================================================================

# Longitud de código de barras EAN13
EAN13_LENGTH = 13

# Longitud mínima de lote
MIN_LOTE_LENGTH = 3

# Longitud máxima de lote
MAX_LOTE_LENGTH = 50

# Longitud mínima de contraseña
MIN_PASSWORD_LENGTH = 6

# ============================================================================
# CÓDIGOS DE UBICACIÓN
# ============================================================================

# Prefijos para códigos de ubicación
PREFIX_HABITACION = "H"
PREFIX_REPISA = "R"
PREFIX_BALDA = "B"

# Separador de códigos de ubicación
UBICACION_SEPARATOR = "-"


# ============================================================================
# FUNCIONES DE UTILIDAD
# ============================================================================

def get_user_roles():
    """Obtiene lista de roles de usuario"""
    return [role.value for role in UserRole]


def get_tipos_ubicacion():
    """Obtiene lista de tipos de ubicación"""
    return [tipo.value for tipo in TipoUbicacion]


def get_estados_lote():
    """Obtiene lista de estados de lote"""
    return [estado.value for estado in EstadoLote]


def get_tipos_movimiento():
    """Obtiene lista de tipos de movimiento"""
    return [tipo.value for tipo in TipoMovimiento]


def get_tipos_alerta():
    """Obtiene lista de tipos de alerta"""
    return [tipo.value for tipo in TipoAlerta]


def get_estados_alerta():
    """Obtiene lista de estados de alerta"""
    return [estado.value for estado in EstadoAlerta]
