"""
Validadores para Farmakit

Funciones de validación para datos de entrada
"""

import re
from datetime import datetime, date
from typing import Optional, Tuple
from .constants import EAN13_LENGTH, MIN_LOTE_LENGTH, MAX_LOTE_LENGTH, MIN_PASSWORD_LENGTH


# ============================================================================
# VALIDACIÓN DE CÓDIGOS DE BARRAS
# ============================================================================

def validar_ean13(codigo: str) -> Tuple[bool, str]:
    """
    Valida un código EAN13
    
    Args:
        codigo: Código EAN13 a validar
        
    Returns:
        Tupla (es_valido, mensaje)
    """
    if not codigo:
        return False, "El código EAN13 no puede estar vacío"
    
    # Eliminar espacios
    codigo = codigo.strip()
    
    # Verificar longitud
    if len(codigo) != EAN13_LENGTH:
        return False, f"El código EAN13 debe tener {EAN13_LENGTH} dígitos"
    
    # Verificar que sean solo números
    if not codigo.isdigit():
        return False, "El código EAN13 debe contener solo números"
    
    # Validar dígito de control (algoritmo EAN13)
    try:
        suma_impares = sum(int(codigo[i]) for i in range(0, 12, 2))
        suma_pares = sum(int(codigo[i]) for i in range(1, 12, 2))
        total = suma_impares + (suma_pares * 3)
        digito_control = (10 - (total % 10)) % 10
        
        if int(codigo[-1]) != digito_control:
            return False, "El dígito de control del EAN13 no es válido"
            
    except Exception as e:
        return False, f"Error al validar EAN13: {str(e)}"
    
    return True, "Código EAN13 válido"


def limpiar_ean13(codigo: str) -> str:
    """
    Limpia un código EAN13 eliminando espacios y guiones
    
    Args:
        codigo: Código a limpiar
        
    Returns:
        Código limpio
    """
    if not codigo:
        return ""
    return codigo.replace(" ", "").replace("-", "").strip()


# ============================================================================
# VALIDACIÓN DE LOTES
# ============================================================================

def validar_numero_lote(lote: str) -> Tuple[bool, str]:
    """
    Valida un número de lote
    
    Args:
        lote: Número de lote a validar
        
    Returns:
        Tupla (es_valido, mensaje)
    """
    if not lote:
        return False, "El número de lote no puede estar vacío"
    
    lote = lote.strip()
    
    if len(lote) < MIN_LOTE_LENGTH:
        return False, f"El número de lote debe tener al menos {MIN_LOTE_LENGTH} caracteres"
    
    if len(lote) > MAX_LOTE_LENGTH:
        return False, f"El número de lote no puede tener más de {MAX_LOTE_LENGTH} caracteres"
    
    # Permitir letras, números, guiones y espacios
    if not re.match(r'^[A-Za-z0-9\s\-]+$', lote):
        return False, "El número de lote solo puede contener letras, números, espacios y guiones"
    
    return True, "Número de lote válido"


# ============================================================================
# VALIDACIÓN DE FECHAS
# ============================================================================

def validar_fecha_caducidad(fecha: date) -> Tuple[bool, str]:
    """
    Valida una fecha de caducidad
    
    Args:
        fecha: Fecha a validar
        
    Returns:
        Tupla (es_valido, mensaje)
    """
    if not fecha:
        return False, "La fecha de caducidad no puede estar vacía"
    
    hoy = date.today()
    
    # No permitir fechas en el pasado
    if fecha < hoy:
        return False, "La fecha de caducidad no puede ser anterior a hoy"
    
    # Advertir si la fecha es muy lejana (más de 10 años)
    from datetime import timedelta
    fecha_limite = hoy + timedelta(days=365 * 10)
    if fecha > fecha_limite:
        return True, "Advertencia: La fecha de caducidad es mayor a 10 años"
    
    return True, "Fecha de caducidad válida"


def fecha_esta_caducada(fecha: date) -> bool:
    """
    Verifica si una fecha ya ha caducado
    
    Args:
        fecha: Fecha a verificar
        
    Returns:
        True si está caducada
    """
    return fecha < date.today()


def dias_hasta_caducidad(fecha: date) -> int:
    """
    Calcula los días que faltan hasta la caducidad
    
    Args:
        fecha: Fecha de caducidad
        
    Returns:
        Número de días (negativo si ya caducó)
    """
    delta = fecha - date.today()
    return delta.days


# ============================================================================
# VALIDACIÓN DE CANTIDADES
# ============================================================================

def validar_cantidad(cantidad: int, minimo: int = 0) -> Tuple[bool, str]:
    """
    Valida una cantidad
    
    Args:
        cantidad: Cantidad a validar
        minimo: Valor mínimo permitido
        
    Returns:
        Tupla (es_valido, mensaje)
    """
    if cantidad is None:
        return False, "La cantidad no puede estar vacía"
    
    if not isinstance(cantidad, int):
        return False, "La cantidad debe ser un número entero"
    
    if cantidad < minimo:
        return False, f"La cantidad debe ser mayor o igual a {minimo}"
    
    return True, "Cantidad válida"


# ============================================================================
# VALIDACIÓN DE USUARIOS
# ============================================================================

def validar_username(username: str) -> Tuple[bool, str]:
    """
    Valida un nombre de usuario
    
    Args:
        username: Username a validar
        
    Returns:
        Tupla (es_valido, mensaje)
    """
    if not username:
        return False, "El nombre de usuario no puede estar vacío"
    
    username = username.strip()
    
    if len(username) < 3:
        return False, "El nombre de usuario debe tener al menos 3 caracteres"
    
    if len(username) > 50:
        return False, "El nombre de usuario no puede tener más de 50 caracteres"
    
    # Solo letras, números y guión bajo
    if not re.match(r'^[A-Za-z0-9_]+$', username):
        return False, "El nombre de usuario solo puede contener letras, números y guión bajo"
    
    return True, "Nombre de usuario válido"


def validar_password(password: str) -> Tuple[bool, str]:
    """
    Valida una contraseña
    
    Args:
        password: Contraseña a validar
        
    Returns:
        Tupla (es_valido, mensaje)
    """
    if not password:
        return False, "La contraseña no puede estar vacía"
    
    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"La contraseña debe tener al menos {MIN_PASSWORD_LENGTH} caracteres"
    
    return True, "Contraseña válida"


def validar_email(email: str) -> Tuple[bool, str]:
    """
    Valida un email
    
    Args:
        email: Email a validar
        
    Returns:
        Tupla (es_valido, mensaje)
    """
    if not email:
        return True, "Email opcional"  # Email es opcional
    
    email = email.strip()
    
    # Patrón básico de email
    patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(patron, email):
        return False, "El formato del email no es válido"
    
    return True, "Email válido"


# ============================================================================
# VALIDACIÓN DE CÓDIGOS DE UBICACIÓN
# ============================================================================

def validar_codigo_ubicacion(codigo: str, tipo_esperado: Optional[str] = None) -> Tuple[bool, str]:
    """
    Valida un código de ubicación (ej: H1, H1-R2, H1-R2-B3)
    
    Args:
        codigo: Código a validar
        tipo_esperado: Tipo esperado (Habitacion, Repisa, Balda)
        
    Returns:
        Tupla (es_valido, mensaje)
    """
    if not codigo:
        return False, "El código de ubicación no puede estar vacío"
    
    codigo = codigo.strip().upper()
    
    # Patrones válidos
    patron_habitacion = r'^H\d+$'
    patron_repisa = r'^H\d+-R\d+$'
    patron_balda = r'^H\d+-R\d+-B\d+$'
    
    if re.match(patron_habitacion, codigo):
        tipo = "Habitacion"
    elif re.match(patron_repisa, codigo):
        tipo = "Repisa"
    elif re.match(patron_balda, codigo):
        tipo = "Balda"
    else:
        return False, "El formato del código de ubicación no es válido"
    
    # Verificar tipo esperado si se especificó
    if tipo_esperado and tipo != tipo_esperado:
        return False, f"Se esperaba un código de tipo {tipo_esperado}"
    
    return True, f"Código de ubicación válido (tipo: {tipo})"


# ============================================================================
# VALIDACIÓN DE TEXTO
# ============================================================================

def validar_texto_requerido(texto: str, nombre_campo: str, min_length: int = 1, max_length: int = 255) -> Tuple[bool, str]:
    """
    Valida un campo de texto requerido
    
    Args:
        texto: Texto a validar
        nombre_campo: Nombre del campo (para mensajes)
        min_length: Longitud mínima
        max_length: Longitud máxima
        
    Returns:
        Tupla (es_valido, mensaje)
    """
    if not texto:
        return False, f"El campo '{nombre_campo}' no puede estar vacío"
    
    texto = texto.strip()
    
    if len(texto) < min_length:
        return False, f"El campo '{nombre_campo}' debe tener al menos {min_length} caracteres"
    
    if len(texto) > max_length:
        return False, f"El campo '{nombre_campo}' no puede tener más de {max_length} caracteres"
    
    return True, "Texto válido"
