"""
Configuración de conexión a base de datos SQLite

Gestiona la conexión y sesiones de SQLAlchemy
"""

import os
from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.engine import Engine
from typing import Generator

from .base import Base


# ============================================================================
# CONFIGURACIÓN DE LA BASE DE DATOS
# ============================================================================

# Ruta del proyecto
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Ruta de la carpeta de datos
DATA_DIR = PROJECT_ROOT / "data"

# Asegurar que existe la carpeta data
DATA_DIR.mkdir(exist_ok=True)

# Ruta de la base de datos SQLite
DATABASE_PATH = DATA_DIR / "farmakit.db"

# URL de conexión SQLite
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"


# ============================================================================
# CONFIGURACIÓN DEL ENGINE
# ============================================================================

# Crear engine de SQLAlchemy
engine = create_engine(
    DATABASE_URL,
    echo=False,  # Cambiar a True para ver SQL en consola (debug)
    connect_args={"check_same_thread": False},  # Necesario para SQLite
    pool_pre_ping=True,  # Verificar conexión antes de usar
)


# Habilitar claves foráneas en SQLite
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    """
    Activa las claves foráneas en SQLite
    (por defecto están desactivadas)
    """
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


# ============================================================================
# CONFIGURACIÓN DE SESIONES
# ============================================================================

# Crear factory de sesiones
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# ============================================================================
# FUNCIONES DE UTILIDAD
# ============================================================================

def get_db() -> Generator[Session, None, None]:
    """
    Generador de sesiones de base de datos
    
    Uso:
        db = next(get_db())
        try:
            # Usar db
            db.commit()
        except:
            db.rollback()
            raise
        finally:
            db.close()
    
    Yields:
        Sesión de SQLAlchemy
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """
    Crea todas las tablas en la base de datos
    basándose en los modelos definidos
    """
    Base.metadata.create_all(bind=engine)
    print(f"✅ Tablas creadas correctamente en: {DATABASE_PATH}")


def drop_tables():
    """
    Elimina todas las tablas de la base de datos
    ⚠️ USAR CON PRECAUCIÓN - Elimina todos los datos
    """
    Base.metadata.drop_all(bind=engine)
    print(f"⚠️  Todas las tablas eliminadas de: {DATABASE_PATH}")


def reset_database():
    """
    Reinicia completamente la base de datos
    Elimina todas las tablas y las vuelve a crear
    ⚠️ USAR CON PRECAUCIÓN - Elimina todos los datos
    """
    print("⚠️  Reiniciando base de datos...")
    drop_tables()
    create_tables()
    print("✅ Base de datos reiniciada correctamente")


def database_exists() -> bool:
    """
    Verifica si la base de datos existe
    
    Returns:
        True si existe el archivo de base de datos
    """
    return DATABASE_PATH.exists()


def get_database_path() -> Path:
    """
    Obtiene la ruta de la base de datos
    
    Returns:
        Path de la base de datos
    """
    return DATABASE_PATH


def get_database_size() -> int:
    """
    Obtiene el tamaño de la base de datos en bytes
    
    Returns:
        Tamaño en bytes (0 si no existe)
    """
    if database_exists():
        return DATABASE_PATH.stat().st_size
    return 0


# ============================================================================
# CONTEXT MANAGER PARA SESIONES
# ============================================================================

class DatabaseSession:
    """
    Context manager para gestión de sesiones
    
    Uso:
        with DatabaseSession() as db:
            user = db.query(User).first()
            # Automáticamente hace commit al salir
    """
    
    def __init__(self):
        self.db = SessionLocal()
    
    def __enter__(self) -> Session:
        return self.db
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            # Si hubo una excepción, hacer rollback
            self.db.rollback()
        else:
            # Si todo fue bien, hacer commit
            self.db.commit()
        self.db.close()
