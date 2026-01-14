#!/usr/bin/env python3
"""
Script para preparar el proyecto Farmakit para compartir

Elimina archivos innecesarios y crea un ZIP limpio
"""

import os
import shutil
from pathlib import Path
import zipfile


def limpiar_proyecto():
    """Elimina archivos y carpetas innecesarias"""
    print("🧹 Limpiando proyecto...")
    
    carpetas_eliminar = [
        "venv",
        "env",
        ".venv",
        "data",
        "__pycache__",
        ".pytest_cache",
        "dist",
        "build",
        "*.egg-info"
    ]
    
    archivos_eliminar = [
        "*.pyc",
        "*.pyo",
        "*.log",
        ".DS_Store",
        "Thumbs.db",
        "desktop.ini"
    ]
    
    root = Path(".")
    eliminados = 0
    
    # Eliminar carpetas
    for carpeta in carpetas_eliminar:
        for path in root.rglob(carpeta):
            if path.is_dir():
                try:
                    shutil.rmtree(path)
                    print(f"   ✅ Eliminado: {path}")
                    eliminados += 1
                except Exception as e:
                    print(f"   ⚠️  No se pudo eliminar {path}: {e}")
    
    # Eliminar archivos
    for patron in archivos_eliminar:
        for path in root.rglob(patron):
            if path.is_file():
                try:
                    path.unlink()
                    print(f"   ✅ Eliminado: {path}")
                    eliminados += 1
                except Exception as e:
                    print(f"   ⚠️  No se pudo eliminar {path}: {e}")
    
    print(f"\n📊 Total elementos eliminados: {eliminados}")


def crear_zip():
    """Crea un archivo ZIP con el proyecto limpio"""
    print("\n📦 Creando archivo ZIP...")
    
    proyecto = Path(".").absolute().name
    nombre_zip = f"{proyecto}_compartir.zip"
    
    # Archivos/carpetas a excluir del ZIP
    excluir = {
        'venv', 'env', '.venv', 'data', '__pycache__',
        '.git', '.idea', '.vscode', '*.pyc', '*.log',
        nombre_zip  # No incluir el ZIP en sí mismo
    }
    
    try:
        with zipfile.ZipFile(nombre_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
            archivos_agregados = 0
            
            for root, dirs, files in os.walk("."):
                # Filtrar carpetas a excluir
                dirs[:] = [d for d in dirs if d not in excluir and not d.startswith('.')]
                
                for file in files:
                    # Saltar archivos a excluir
                    if any(file.endswith(ext) for ext in ['.pyc', '.pyo', '.log']):
                        continue
                    if file in excluir or file == nombre_zip:
                        continue
                    
                    filepath = Path(root) / file
                    arcname = filepath.relative_to(".")
                    
                    zipf.write(filepath, arcname)
                    archivos_agregados += 1
            
            print(f"   ✅ Archivos agregados: {archivos_agregados}")
            print(f"   ✅ ZIP creado: {nombre_zip}")
            
            # Mostrar tamaño
            size_mb = Path(nombre_zip).stat().st_size / (1024 * 1024)
            print(f"   📏 Tamaño: {size_mb:.2f} MB")
        
        return True
    
    except Exception as e:
        print(f"   ❌ Error al crear ZIP: {e}")
        return False


def main():
    """Función principal"""
    print("=" * 70)
    print("FARMAKIT - Preparación para Compartir")
    print("=" * 70)
    print()
    
    # Confirmar
    respuesta = input("¿Desea limpiar el proyecto y crear un ZIP? (s/N): ").strip().lower()
    if respuesta != 's':
        print("Operación cancelada")
        return
    
    print()
    
    # Limpiar
    limpiar_proyecto()
    
    # Crear ZIP
    if crear_zip():
        print()
        print("=" * 70)
        print("✅ ¡LISTO PARA COMPARTIR!")
        print("=" * 70)
        print()
        print("📧 Ahora puedes enviar el archivo ZIP a tu amigo")
        print("💡 Revisa COMO_COMPARTIR.md para más opciones")
    else:
        print()
        print("❌ Hubo un error al crear el ZIP")
        print("💡 Intenta crear el ZIP manualmente")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Operación cancelada")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
