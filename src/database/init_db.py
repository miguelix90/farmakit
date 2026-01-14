"""
Script de inicialización de la base de datos

Crea las tablas y carga datos iniciales:
- Usuario administrador por defecto
- Estructura del almacén (habitaciones, repisas, baldas)
- Configuración de alertas por defecto
"""

import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.database.connection import (
    create_tables,
    database_exists,
    get_database_path,
    DatabaseSession
)
# Importar TODOS los modelos para que SQLAlchemy los registre
from src.models import (
    User, 
    Ubicacion, 
    Producto, 
    Lote, 
    Movimiento, 
    Alerta,
    ConfiguracionAlertas
)
from src.utils.constants import (
    UserRole,
    TipoUbicacion,
    ALMACEN_CONFIG,
    PREFIX_HABITACION,
    PREFIX_REPISA,
    PREFIX_BALDA,
    UBICACION_SEPARATOR
)


def crear_usuario_admin(db):
    """
    Crea el usuario administrador por defecto
    
    Credenciales:
    - Username: admin
    - Password: admin123
    - Role: Admin
    """
    print("\n📝 Creando usuario administrador...")
    
    # Verificar si ya existe
    existing_admin = db.query(User).filter(User.username == "admin").first()
    if existing_admin:
        print("   ⚠️  El usuario 'admin' ya existe, saltando...")
        return existing_admin
    
    # Crear usuario admin
    admin = User(
        username="admin",
        full_name="Administrador del Sistema",
        role=UserRole.ADMIN,
        email="admin@farmakit.local",
        is_active=True
    )
    admin.set_password("admin123")
    
    db.add(admin)
    db.commit()
    db.refresh(admin)
    
    print(f"   ✅ Usuario administrador creado:")
    print(f"      - Username: admin")
    print(f"      - Password: admin123")
    print(f"      - Role: {admin.role.value}")
    print(f"      ⚠️  IMPORTANTE: Cambiar la contraseña en el primer login")
    
    return admin


def crear_configuracion_alertas(db):
    """
    Crea la configuración por defecto de alertas
    """
    print("\n⚙️ Creando configuración de alertas...")
    
    # Verificar si ya existe
    existe = db.query(ConfiguracionAlertas).first()
    if existe:
        print("   ⚠️  La configuración de alertas ya existe, saltando...")
        return
    
    # Obtener valores por defecto
    defaults = ConfiguracionAlertas.get_defaults()
    
    for clave, valor, descripcion in defaults:
        config = ConfiguracionAlertas(
            clave=clave,
            valor=valor,
            descripcion=descripcion
        )
        db.add(config)
        print(f"   ✅ {descripcion}: {valor}")
    
    db.commit()
    print("   ✅ Configuración de alertas creada")


def crear_estructura_almacen(db):
    """
    Crea la estructura jerárquica del almacén:
    - Habitaciones
    - Repisas (por habitación)
    - Baldas (por repisa)
    
    Configuración desde constants.py:
    - 2 habitaciones
    - 4 repisas por habitación
    - 5 baldas por repisa
    - Capacidad: 100 unidades por balda
    """
    print("\n🏢 Creando estructura del almacén...")
    
    num_habitaciones = ALMACEN_CONFIG["num_habitaciones"]
    repisas_por_habitacion = ALMACEN_CONFIG["repisas_por_habitacion"]
    baldas_por_repisa = ALMACEN_CONFIG["baldas_por_repisa"]
    capacidad_balda = ALMACEN_CONFIG["capacidad_default_balda"]
    
    print(f"   📊 Configuración:")
    print(f"      - Habitaciones: {num_habitaciones}")
    print(f"      - Repisas por habitación: {repisas_por_habitacion}")
    print(f"      - Baldas por repisa: {baldas_por_repisa}")
    print(f"      - Capacidad por balda: {capacidad_balda} unidades")
    print(f"      - Total baldas: {num_habitaciones * repisas_por_habitacion * baldas_por_repisa}")
    
    total_creadas = 0
    
    # Crear habitaciones
    for h in range(1, num_habitaciones + 1):
        codigo_hab = f"{PREFIX_HABITACION}{h}"
        nombre_hab = f"Habitación {h}"
        
        # Verificar si ya existe
        habitacion = db.query(Ubicacion).filter(Ubicacion.codigo == codigo_hab).first()
        if habitacion:
            print(f"   ⚠️  {codigo_hab} ya existe, saltando...")
            continue
        
        habitacion = Ubicacion(
            tipo=TipoUbicacion.HABITACION,
            codigo=codigo_hab,
            nombre=nombre_hab,
            parent_id=None,
            capacidad_max=None  # Las habitaciones no tienen límite
        )
        db.add(habitacion)
        db.flush()  # Para obtener el ID
        total_creadas += 1
        
        print(f"\n   📦 {codigo_hab}: {nombre_hab}")
        
        # Crear repisas para esta habitación
        for r in range(1, repisas_por_habitacion + 1):
            codigo_rep = f"{codigo_hab}{UBICACION_SEPARATOR}{PREFIX_REPISA}{r}"
            nombre_rep = f"Repisa {r}"
            
            repisa = Ubicacion(
                tipo=TipoUbicacion.REPISA,
                codigo=codigo_rep,
                nombre=nombre_rep,
                parent_id=habitacion.id,
                capacidad_max=None  # Las repisas no tienen límite
            )
            db.add(repisa)
            db.flush()
            total_creadas += 1
            
            print(f"      ├─ {codigo_rep}: {nombre_rep}")
            
            # Crear baldas para esta repisa
            for b in range(1, baldas_por_repisa + 1):
                codigo_bal = f"{codigo_rep}{UBICACION_SEPARATOR}{PREFIX_BALDA}{b}"
                nombre_bal = f"Balda {b}"
                
                balda = Ubicacion(
                    tipo=TipoUbicacion.BALDA,
                    codigo=codigo_bal,
                    nombre=nombre_bal,
                    parent_id=repisa.id,
                    capacidad_max=capacidad_balda
                )
                db.add(balda)
                total_creadas += 1
                
                # Mostrar solo algunas baldas para no saturar la consola
                if b <= 2 or b == baldas_por_repisa:
                    if b == baldas_por_repisa and baldas_por_repisa > 2:
                        print(f"         │  ...")
                    print(f"         ├─ {codigo_bal}: {nombre_bal} (Cap: {capacidad_balda})")
    
    db.commit()
    
    print(f"\n   ✅ Estructura del almacén creada:")
    print(f"      - Total ubicaciones creadas: {total_creadas}")
    print(f"      - Habitaciones: {num_habitaciones}")
    print(f"      - Repisas: {num_habitaciones * repisas_por_habitacion}")
    print(f"      - Baldas: {num_habitaciones * repisas_por_habitacion * baldas_por_repisa}")


def inicializar_base_datos():
    """
    Función principal de inicialización
    
    Proceso:
    1. Verifica si la BD ya existe
    2. Crea las tablas
    3. Crea usuario admin
    4. Crea configuración de alertas
    5. Crea estructura del almacén
    """
    print("=" * 70)
    print("FARMAKIT - INICIALIZACIÓN DE BASE DE DATOS")
    print("=" * 70)
    
    db_path = get_database_path()
    db_exists = database_exists()
    
    if db_exists:
        print(f"\n⚠️  La base de datos ya existe en: {db_path}")
        respuesta = input("¿Desea reiniciarla? (se perderán todos los datos) [s/N]: ")
        if respuesta.lower() != 's':
            print("❌ Operación cancelada")
            return
        print("\n🔄 Reiniciando base de datos...")
    else:
        print(f"\n📁 Creando nueva base de datos en: {db_path}")
    
    # Crear tablas
    print("\n🗄️  Creando tablas...")
    create_tables()
    print("   ✅ Tablas creadas:")
    print("      - users")
    print("      - ubicaciones")
    print("      - productos")
    print("      - lotes")
    print("      - movimientos")
    print("      - alertas")
    print("      - configuracion_alertas")
    
    # Crear datos iniciales
    with DatabaseSession() as db:
        crear_usuario_admin(db)
        crear_configuracion_alertas(db)
        crear_estructura_almacen(db)
    
    print("\n" + "=" * 70)
    print("✅ INICIALIZACIÓN COMPLETADA CON ÉXITO")
    print("=" * 70)
    print(f"\n📍 Base de datos: {db_path}")
    print(f"📊 Tamaño: {get_database_path().stat().st_size / 1024:.2f} KB")
    print("\n🔐 Credenciales de acceso:")
    print("   Usuario: admin")
    print("   Contraseña: admin123")
    print("\n⚠️  IMPORTANTE: Cambiar la contraseña en el primer login")
    print("\n🚀 La aplicación está lista para usarse")
    print("=" * 70)


if __name__ == "__main__":
    try:
        inicializar_base_datos()
    except Exception as e:
        print(f"\n❌ ERROR durante la inicialización:")
        print(f"   {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
