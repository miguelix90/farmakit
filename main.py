#!/usr/bin/env python3
"""
Farmakit - Sistema de Gestión de Almacén Farmacéutico
Punto de entrada principal de la aplicación

Autor: Ángel del Rey y Miguel A. Huete
Cliente: Hospital Ramon y Cajal
Fecha: Enero 2025
"""

import sys
from pathlib import Path

# Añadir el directorio src al path para imports
sys.path.insert(0, str(Path(__file__).parent / "src"))


def mostrar_menu_consola():
    """Muestra el menú de consola (modo desarrollo)"""
    print("=" * 70)
    print("FARMAKIT - Sistema de Gestión Farmacéutica")
    print("Hospital Ramon y Cajal")
    print("=" * 70)
    print()
    print("OPCIONES:")
    print()
    print("  1. Inicializar base de datos (primera vez)")
    print("  2. Ejecutar aplicación con interfaz gráfica")
    print("  3. Crear usuarios de prueba")
    print("  4. Crear datos de prueba completos (productos, lotes, movimientos)")
    print("  5. Verificar estado del sistema")
    print("  6. Salir")
    print()
    print("=" * 70)


def inicializar_bd():
    """Ejecuta el script de inicialización de la base de datos"""
    print("\nEjecutando inicialización de base de datos...\n")
    from src.database.init_db import inicializar_base_datos

    inicializar_base_datos()


def crear_usuarios_prueba():
    """Ejecuta el script para crear usuarios de prueba"""
    from src.database.connection import database_exists

    if not database_exists():
        print("\n❌ ERROR: La base de datos no existe.")
        print("💡 Ejecuta primero la opción 1 para inicializar la base de datos.")
        return

    print("\n" + "=" * 70)
    print("CREACIÓN DE USUARIOS DE PRUEBA")
    print("=" * 70)

    from src.database.connection import DatabaseSession
    from src.models import User
    from src.utils.constants import UserRole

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

    try:
        with DatabaseSession() as db:
            usuarios_creados = 0
            usuarios_existentes = 0

            for datos in usuarios_prueba:
                # Verificar si el usuario ya existe
                existe = (
                    db.query(User).filter(User.username == datos["username"]).first()
                )

                if existe:
                    print(f"⚠️  Usuario '{datos['username']}' ya existe - saltando")
                    usuarios_existentes += 1
                    continue

                # Crear usuario
                usuario = User(
                    username=datos["username"],
                    full_name=datos["full_name"],
                    role=datos["role"],
                    email=datos["email"],
                    is_active=True,
                )
                usuario.set_password(datos["password"])

                db.add(usuario)
                db.commit()

                print(f"✅ Usuario creado: {datos['username']} ({datos['role'].value})")
                usuarios_creados += 1

            print("\n" + "=" * 70)
            print(f"✅ Usuarios creados: {usuarios_creados}")
            print(f"⚠️  Usuarios existentes: {usuarios_existentes}")
            print("=" * 70)

            # Mostrar resumen de todos los usuarios
            print("\n📋 RESUMEN DE USUARIOS EN EL SISTEMA:")
            print("=" * 70)

            todos_usuarios = db.query(User).order_by(User.role, User.username).all()

            print(f"\n{'Username':<20} {'Nombre Completo':<30} {'Rol':<15} {'Activo'}")
            print("-" * 70)

            for user in todos_usuarios:
                activo = "✅" if user.is_active else "❌"
                print(
                    f"{user.username:<20} {user.full_name:<30} {user.role.value:<15} {activo}"
                )

            print("\n" + "=" * 70)
            print("CREDENCIALES PARA PRUEBAS:")
            print("=" * 70)
            print()
            print("ADMIN:")
            print("  - admin / admin123 (usuario original)")
            print("  - admin2 / admin123 (usuario de prueba)")
            print()
            print("FARMACIA:")
            print("  - farmacia1 / farm123")
            print("  - farmacia2 / farm123")
            print()
            print("INVESTIGADOR:")
            print("  - investigador1 / inv123")
            print()
            print("AUDITOR:")
            print("  - auditor1 / aud123")
            print()
            print("=" * 70)

    except Exception as e:
        print(f"\n❌ Error al crear usuarios: {str(e)}")
        import traceback

        traceback.print_exc()


def crear_datos_prueba():
    """Ejecuta el script para crear datos de prueba completos"""
    from src.database.create_test_data import crear_datos_prueba_completos
    
    crear_datos_prueba_completos()


def verificar_sistema():
    """Verifica el estado del sistema"""
    print("\n" + "=" * 70)
    print("VERIFICACIÓN DEL SISTEMA")
    print("=" * 70)

    from src.database.connection import (
        database_exists,
        get_database_path,
        get_database_size,
        DatabaseSession,
    )
    from src.models import User, Ubicacion, Producto, Lote

    # Verificar base de datos
    print("\n📁 Base de datos:")
    db_path = get_database_path()
    db_exists = database_exists()

    print(f"   Ruta: {db_path}")
    print(f"   Existe: {'✅ Sí' if db_exists else '❌ No'}")

    if db_exists:
        size_kb = get_database_size() / 1024
        print(f"   Tamaño: {size_kb:.2f} KB")

        # Verificar contenido
        print("\n📊 Contenido de la base de datos:")
        try:
            with DatabaseSession() as db:
                num_users = db.query(User).count()
                num_ubicaciones = db.query(Ubicacion).count()
                num_productos = db.query(Producto).count()
                num_lotes = db.query(Lote).count()

                print(f"   Usuarios: {num_users}")
                print(f"   Ubicaciones: {num_ubicaciones}")
                print(f"   Productos: {num_productos}")
                print(f"   Lotes: {num_lotes}")

                # Mostrar usuario admin si existe
                admin = db.query(User).filter(User.username == "admin").first()
                if admin:
                    print(f"\n👤 Usuario admin:")
                    print(f"   Username: {admin.username}")
                    print(f"   Nombre: {admin.full_name}")
                    print(f"   Role: {admin.role.value}")
                    print(f"   Activo: {'✅ Sí' if admin.is_active else '❌ No'}")
        except Exception as e:
            print(f"   ❌ Error al leer la base de datos: {str(e)}")
    else:
        print("\n   ⚠️  La base de datos no existe.")
        print("   💡 Ejecuta la opción 1 para inicializarla")

    # Verificar módulos instalados
    print("\n📦 Dependencias:")
    dependencias = [
        ("PySide6", "PySide6"),
        ("SQLAlchemy", "sqlalchemy"),
        ("bcrypt", "bcrypt"),
        ("OpenCV", "cv2"),
        ("pyzbar", "pyzbar"),
    ]

    for nombre, modulo in dependencias:
        try:
            __import__(modulo)
            print(f"   ✅ {nombre}")
        except ImportError:
            print(f"   ❌ {nombre} (no instalado)")

    print("\n" + "=" * 70)


def ejecutar_aplicacion_gui():
    """Ejecuta la aplicación con interfaz gráfica"""
    from PySide6.QtWidgets import QApplication
    from src.views.login_window import LoginWindow
    from src.views.main_window import MainWindow

    # Verificar que la BD existe
    from src.database.connection import database_exists

    if not database_exists():
        print("\n❌ ERROR: La base de datos no existe.")
        print("💡 Ejecuta primero la opción 1 para inicializar la base de datos.")
        input("\nPresiona ENTER para continuar...")
        return

    # Crear aplicación
    app = QApplication(sys.argv)
    app.setApplicationName("Farmakit")
    app.setOrganizationName("Hospital Ramon y Cajal")

    # Mostrar ventana de login
    login_window = LoginWindow()

    # Variable para mantener referencia a la ventana principal
    main_window = None

    def on_login_successful(user):
        """Callback cuando el login es exitoso"""
        nonlocal main_window
        # user es un diccionario con los datos del usuario
        print(f"\n✅ Login exitoso: {user['full_name']} ({user['role']})")

        # Crear y mostrar ventana principal
        main_window = MainWindow()
        main_window.show()

    # Conectar señal de login exitoso
    login_window.login_successful.connect(on_login_successful)

    # Mostrar ventana de login
    login_window.show()

    # Ejecutar aplicación
    sys.exit(app.exec())


def modo_consola():
    """Modo consola (desarrollo y testing)"""
    while True:
        mostrar_menu_consola()
        opcion = input("Selecciona una opción [1-6]: ").strip()

        if opcion == "1":
            inicializar_bd()
            input("\n\nPresiona ENTER para continuar...")

        elif opcion == "2":
            ejecutar_aplicacion_gui()
            return  # Salir del bucle cuando se cierre la GUI

        elif opcion == "3":
            crear_usuarios_prueba()
            input("\n\nPresiona ENTER para continuar...")

        elif opcion == "4":
            crear_datos_prueba()
            input("\n\nPresiona ENTER para continuar...")

        elif opcion == "5":
            verificar_sistema()
            input("\n\nPresiona ENTER para continuar...")

        elif opcion == "6":
            print("\n👋 ¡Hasta pronto!\n")
            sys.exit(0)

        else:
            print("\n❌ Opción no válida. Por favor, selecciona 1, 2, 3, 4, 5 o 6.\n")
            input("Presiona ENTER para continuar...")


def main():
    """Función principal de la aplicación"""
    # Si se pasa argumento --gui, ejecutar directamente la GUI
    if len(sys.argv) > 1 and sys.argv[1] == "--gui":
        ejecutar_aplicacion_gui()
    else:
        # Modo consola por defecto
        modo_consola()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Aplicación interrumpida por el usuario. ¡Hasta pronto!\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Error fatal: {str(e)}\n")
        import traceback

        traceback.print_exc()
        sys.exit(1)
