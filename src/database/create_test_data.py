"""
Script para crear datos de prueba completos

Crea datos de ejemplo en todas las tablas para testing:
- Productos farmacéuticos
- Lotes con diferentes estados
- Movimientos de stock
- Datos realistas para probar alertas
"""

import sys
from pathlib import Path
from datetime import date, timedelta

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.database.connection import DatabaseSession, database_exists
from src.models import User, Ubicacion, Producto, Lote, Movimiento
from src.utils.constants import UserRole, TipoMovimiento, EstadoLote


def crear_productos_prueba(db):
    """Crea productos farmacéuticos de prueba"""
    print("\n💊 Creando productos de prueba...")
    
    productos = [
        {
            "codigo_nacional": "123456",
            "ean": "8470001234567",
            "nombre": "Paracetamol 500mg",
            "laboratorio": "Laboratorios Genéricos",
            "forma_farmaceutica": "Comprimidos",
            "codigo_atc": "N02BE01",
            "dosis": "500mg",
            "unidades_envase": 20,
            "stock_minimo": 50,
            "requiere_refrigeracion": False
        },
        {
            "codigo_nacional": "234567",
            "ean": "8470002345678",
            "nombre": "Ibuprofeno 600mg",
            "laboratorio": "Farmacias Españolas",
            "forma_farmaceutica": "Comprimidos recubiertos",
            "codigo_atc": "M01AE01",
            "dosis": "600mg",
            "unidades_envase": 40,
            "stock_minimo": 30,
            "requiere_refrigeracion": False
        },
        {
            "codigo_nacional": "345678",
            "ean": "8470003456789",
            "nombre": "Amoxicilina 500mg",
            "laboratorio": "Antibióticos SA",
            "forma_farmaceutica": "Cápsulas",
            "codigo_atc": "J01CA04",
            "dosis": "500mg",
            "unidades_envase": 21,
            "stock_minimo": 20,
            "requiere_refrigeracion": False
        },
        {
            "codigo_nacional": "456789",
            "ean": "8470004567890",
            "nombre": "Omeprazol 20mg",
            "laboratorio": "Protectores Gástricos",
            "forma_farmaceutica": "Cápsulas gastrorresistentes",
            "codigo_atc": "A02BC01",
            "dosis": "20mg",
            "unidades_envase": 28,
            "stock_minimo": 40,
            "requiere_refrigeracion": False
        },
        {
            "codigo_nacional": "567890",
            "ean": "8470005678901",
            "nombre": "Insulina Glargina 100 U/ml",
            "laboratorio": "Diabetes Control",
            "forma_farmaceutica": "Solución inyectable",
            "codigo_atc": "A10AE04",
            "dosis": "100 U/ml",
            "unidades_envase": 5,
            "stock_minimo": 10,
            "requiere_refrigeracion": True
        },
        {
            "codigo_nacional": "678901",
            "ean": "8470006789012",
            "nombre": "Atorvastatina 20mg",
            "laboratorio": "Cardiovascular Pharma",
            "forma_farmaceutica": "Comprimidos",
            "codigo_atc": "C10AA05",
            "dosis": "20mg",
            "unidades_envase": 28,
            "stock_minimo": 25,
            "requiere_refrigeracion": False
        },
        {
            "codigo_nacional": "789012",
            "ean": "8470007890123",
            "nombre": "Metformina 850mg",
            "laboratorio": "Diabetes Control",
            "forma_farmaceutica": "Comprimidos recubiertos",
            "codigo_atc": "A10BA02",
            "dosis": "850mg",
            "unidades_envase": 60,
            "stock_minimo": 35,
            "requiere_refrigeracion": False
        },
        {
            "codigo_nacional": "890123",
            "ean": "8470008901234",
            "nombre": "Salbutamol 100mcg",
            "laboratorio": "Respiratorio Pharma",
            "forma_farmaceutica": "Inhalador",
            "codigo_atc": "R03AC02",
            "dosis": "100mcg/inhalación",
            "unidades_envase": 200,
            "stock_minimo": 15,
            "requiere_refrigeracion": False
        }
    ]
    
    productos_creados = []
    for datos in productos:
        # Verificar si ya existe
        existe = db.query(Producto).filter(Producto.ean == datos["ean"]).first()
        if existe:
            print(f"   ⚠️  {datos['nombre']} ya existe")
            productos_creados.append(existe)
            continue
        
        producto = Producto(**datos)
        db.add(producto)
        db.flush()
        print(f"   ✅ {datos['nombre']} - Stock mín: {datos['stock_minimo']}")
        productos_creados.append(producto)
    
    db.commit()
    print(f"\n   📊 Total productos: {len(productos_creados)}")
    return productos_creados


def crear_lotes_prueba(db, productos):
    """Crea lotes con diferentes estados de caducidad"""
    print("\n🏷️  Creando lotes de prueba...")
    
    # Obtener baldas disponibles
    baldas = db.query(Ubicacion).filter(
        Ubicacion.tipo == "Balda"
    ).limit(10).all()
    
    if not baldas:
        print("   ❌ No hay baldas disponibles")
        return []
    
    hoy = date.today()
    lotes_creados = []
    
    # Configuración de lotes: (producto_index, dias_caducidad, cantidad, numero_lote)
    configuracion_lotes = [
        # Lotes CADUCADOS (para probar alertas críticas)
        (0, -5, 30, "LOT-CAD-001"),
        (1, -10, 25, "LOT-CAD-002"),
        
        # Lotes PRÓXIMOS A CADUCAR - ALTA (<=30 días)
        (0, 15, 100, "LOT-ALTA-001"),
        (1, 20, 80, "LOT-ALTA-002"),
        (2, 25, 60, "LOT-ALTA-003"),
        (3, 30, 90, "LOT-ALTA-004"),
        
        # Lotes PRÓXIMOS A CADUCAR - MEDIA (31-90 días)
        (0, 45, 150, "LOT-MEDIA-001"),
        (1, 60, 120, "LOT-MEDIA-002"),
        (2, 75, 100, "LOT-MEDIA-003"),
        (3, 90, 110, "LOT-MEDIA-004"),
        (4, 85, 8, "LOT-MEDIA-005"),  # Insulina - bajo stock
        
        # Lotes OK (>90 días)
        (0, 120, 200, "LOT-OK-001"),
        (1, 150, 180, "LOT-OK-002"),
        (2, 180, 150, "LOT-OK-003"),
        (3, 200, 170, "LOT-OK-004"),
        (4, 180, 12, "LOT-OK-005"),
        (5, 160, 5, "LOT-OK-006"),  # Stock BAJO
        (6, 140, 8, "LOT-OK-007"),  # Stock BAJO
        (7, 120, 3, "LOT-OK-008"),  # Stock MUY BAJO
    ]
    
    for i, (prod_idx, dias, cantidad, numero) in enumerate(configuracion_lotes):
        if prod_idx >= len(productos):
            continue
        
        producto = productos[prod_idx]
        balda = baldas[i % len(baldas)]
        fecha_caducidad = hoy + timedelta(days=dias)
        
        # Verificar si ya existe
        existe = db.query(Lote).filter(Lote.numero_lote == numero).first()
        if existe:
            print(f"   ⚠️  Lote {numero} ya existe")
            lotes_creados.append(existe)
            continue
        
        # Determinar estado
        if dias < 0:
            estado = EstadoLote.CADUCADO
        elif dias <= 30:
            estado = EstadoLote.PROXIMO_A_CADUCAR
        else:
            estado = EstadoLote.DISPONIBLE
        
        lote = Lote(
            producto_id=producto.id,
            ubicacion_id=balda.id,
            numero_lote=numero,
            fecha_caducidad=fecha_caducidad,
            cantidad_inicial=cantidad,
            cantidad_actual=cantidad,
            estado=estado
        )
        
        db.add(lote)
        db.flush()
        
        # Mostrar con colores según estado
        if dias < 0:
            icono = "🔴"
        elif dias <= 30:
            icono = "🟠"
        elif dias <= 90:
            icono = "🟡"
        else:
            icono = "✅"
        
        print(f"   {icono} {numero} - {producto.nombre[:30]} - {cantidad} unid - Caduca: {dias:+4d} días")
        lotes_creados.append(lote)
    
    db.commit()
    print(f"\n   📊 Total lotes: {len(lotes_creados)}")
    return lotes_creados


def crear_movimientos_prueba(db, lotes):
    """Crea movimientos de ejemplo"""
    print("\n📋 Creando movimientos de prueba...")
    
    # Obtener usuario admin
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin:
        print("   ❌ Usuario admin no encontrado")
        return []
    
    # Obtener baldas
    baldas = db.query(Ubicacion).filter(Ubicacion.tipo == "Balda").all()
    if len(baldas) < 2:
        print("   ❌ No hay suficientes baldas")
        return []
    
    movimientos = []
    
    # Crear algunos movimientos de ejemplo
    if len(lotes) >= 3:
        # Movimiento de entrada
        mov1 = Movimiento(
            lote_id=lotes[0].id,
            user_id=admin.id,
            tipo_movimiento=TipoMovimiento.ENTRADA,
            cantidad=50,
            ubicacion_destino_id=baldas[0].id,
            motivo="Recepción de pedido mensual",
            observaciones="Pedido verificado y conforme"
        )
        db.add(mov1)
        movimientos.append(mov1)
        print(f"   ✅ Entrada: 50 unidades de {lotes[0].numero_lote}")
        
        # Movimiento de salida
        mov2 = Movimiento(
            lote_id=lotes[1].id,
            user_id=admin.id,
            tipo_movimiento=TipoMovimiento.SALIDA,
            cantidad=20,
            ubicacion_origen_id=baldas[1].id,
            motivo="Dispensación a paciente",
            observaciones="Paciente: Juan Pérez - Receta 12345"
        )
        db.add(mov2)
        movimientos.append(mov2)
        print(f"   ✅ Salida: 20 unidades de {lotes[1].numero_lote}")
        
        # Movimiento de transferencia
        if len(baldas) >= 3:
            mov3 = Movimiento(
                lote_id=lotes[2].id,
                user_id=admin.id,
                tipo_movimiento=TipoMovimiento.TRANSFERENCIA,
                cantidad=30,
                ubicacion_origen_id=baldas[1].id,
                ubicacion_destino_id=baldas[2].id,
                motivo="Reorganización de almacén",
                observaciones="Optimización de espacios"
            )
            db.add(mov3)
            movimientos.append(mov3)
            print(f"   ✅ Transferencia: 30 unidades de {lotes[2].numero_lote}")
        
        # Movimiento de ajuste
        mov4 = Movimiento(
            lote_id=lotes[0].id,
            user_id=admin.id,
            tipo_movimiento=TipoMovimiento.AJUSTE,
            cantidad=5,
            ubicacion_destino_id=baldas[0].id,
            motivo="Corrección de inventario",
            observaciones="Diferencia detectada en conteo físico"
        )
        db.add(mov4)
        movimientos.append(mov4)
        print(f"   ✅ Ajuste: +5 unidades de {lotes[0].numero_lote}")
    
    db.commit()
    print(f"\n   📊 Total movimientos: {len(movimientos)}")
    return movimientos


def crear_usuarios_prueba_completos(db):
    """Crea usuarios de prueba de todos los roles"""
    print("\n👥 Creando usuarios de prueba...")
    
    usuarios_prueba = [
        {
            "username": "admin2",
            "password": "admin123",
            "full_name": "María González Admin",
            "role": UserRole.ADMIN,
            "email": "maria.admin@hospital.es",
        },
        {
            "username": "farmacia1",
            "password": "farm123",
            "full_name": "Juan Pérez Farmacia",
            "role": UserRole.FARMACIA,
            "email": "juan.farmacia@hospital.es",
        },
        {
            "username": "farmacia2",
            "password": "farm123",
            "full_name": "Ana Martínez Farmacia",
            "role": UserRole.FARMACIA,
            "email": "ana.farmacia@hospital.es",
        },
        {
            "username": "investigador1",
            "password": "inv123",
            "full_name": "Carlos López Investigador",
            "role": UserRole.INVESTIGADOR,
            "email": "carlos.investigador@hospital.es",
        },
        {
            "username": "auditor1",
            "password": "aud123",
            "full_name": "Laura Sánchez Auditor",
            "role": UserRole.AUDITOR,
            "email": "laura.auditor@hospital.es",
        },
    ]
    
    usuarios_creados = 0
    for datos in usuarios_prueba:
        existe = db.query(User).filter(User.username == datos["username"]).first()
        if existe:
            print(f"   ⚠️  {datos['username']} ya existe")
            continue
        
        usuario = User(
            username=datos["username"],
            full_name=datos["full_name"],
            role=datos["role"],
            email=datos["email"],
            is_active=True,
        )
        usuario.set_password(datos["password"])
        db.add(usuario)
        print(f"   ✅ {datos['username']} ({datos['role'].value})")
        usuarios_creados += 1
    
    db.commit()
    print(f"\n   📊 Usuarios nuevos: {usuarios_creados}")


def crear_datos_prueba_completos():
    """Crea todos los datos de prueba"""
    print("=" * 70)
    print("CREACIÓN DE DATOS DE PRUEBA COMPLETOS")
    print("=" * 70)
    
    # Verificar que la BD existe
    if not database_exists():
        print("\n❌ ERROR: La base de datos no existe.")
        print("💡 Ejecuta primero la opción 1 para inicializar la base de datos.")
        return
    
    try:
        with DatabaseSession() as db:
            # Crear usuarios
            crear_usuarios_prueba_completos(db)
            
            # Crear productos
            productos = crear_productos_prueba(db)
            
            if not productos:
                print("\n❌ No se pudieron crear productos")
                return
            
            # Crear lotes
            lotes = crear_lotes_prueba(db, productos)
            
            if not lotes:
                print("\n❌ No se pudieron crear lotes")
                return
            
            # Crear movimientos
            movimientos = crear_movimientos_prueba(db, lotes)
        
        print("\n" + "=" * 70)
        print("✅ DATOS DE PRUEBA CREADOS CON ÉXITO")
        print("=" * 70)
        print("\n📊 Resumen:")
        print(f"   - Productos: {len(productos)}")
        print(f"   - Lotes: {len(lotes)}")
        print(f"   - Movimientos: {len(movimientos)}")
        print("\n🎯 Datos creados para probar:")
        print("   🔴 Lotes caducados (alertas críticas)")
        print("   🟠 Lotes próximos a caducar en ≤30 días (alta)")
        print("   🟡 Lotes próximos a caducar en 31-90 días (media)")
        print("   📉 Productos con stock bajo")
        print("   ✅ Lotes normales (>90 días)")
        print("\n🔐 Usuarios de prueba:")
        print("   - admin / admin123")
        print("   - admin2 / admin123")
        print("   - farmacia1 / farm123")
        print("   - farmacia2 / farm123")
        print("   - investigador1 / inv123")
        print("   - auditor1 / aud123")
        print("\n" + "=" * 70)
        
    except Exception as e:
        print(f"\n❌ Error al crear datos de prueba: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        crear_datos_prueba_completos()
    except KeyboardInterrupt:
        print("\n\n👋 Operación cancelada por el usuario")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
