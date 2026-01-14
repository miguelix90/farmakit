# Configuración del Entorno de Desarrollo - Farmakit

## 🎯 Estado actual

✅ Estructura del proyecto creada  
✅ Archivos de configuración de VS Code creados  
⏳ Pendiente: Crear entorno virtual e instalar dependencias  

---

## 📋 Pasos para configurar el entorno

### 1️⃣ Abrir el proyecto en VS Code

1. Abre Visual Studio Code
2. Ve a: **File → Open Folder...**
3. Selecciona la carpeta: `D:\DOCUMENTOS\EN_DESARROLLO\ANGEL\Farmakit`

---

### 2️⃣ Crear el entorno virtual

Abre la terminal en VS Code (**Terminal → New Terminal** o `Ctrl + Shift + ñ`) y ejecuta:

```cmd
python -m venv venv
```

Esto creará la carpeta `venv` con el entorno virtual de Python.

---

### 3️⃣ Activar el entorno virtual

**En Windows (CMD):**
```cmd
venv\Scripts\activate
```

**En Windows (PowerShell):**
```powershell
venv\Scripts\Activate.ps1
```

Si tienes problemas con PowerShell, ejecuta primero:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Deberías ver `(venv)` al inicio de la línea de la terminal.

---

### 4️⃣ Actualizar pip (opcional pero recomendado)

```cmd
python -m pip install --upgrade pip
```

---

### 5️⃣ Instalar las dependencias

```cmd
pip install -r requirements.txt
```

Este proceso puede tardar unos minutos. Instalará:
- PySide6 (interfaz gráfica)
- SQLAlchemy (base de datos)
- OpenCV + pyzbar (escaneo de códigos)
- ReportLab (reportes PDF)
- Y todas las demás dependencias

---

### 6️⃣ Verificar la instalación

Ejecuta el archivo principal para verificar que todo está correcto:

```cmd
python main.py
```

Deberías ver un mensaje de confirmación de que la estructura está creada correctamente.

---

### 7️⃣ Seleccionar el intérprete de Python en VS Code

1. Presiona `Ctrl + Shift + P`
2. Escribe: **Python: Select Interpreter**
3. Selecciona el intérprete que está en: `.\venv\Scripts\python.exe`

VS Code automáticamente detectará el entorno virtual y lo usará.

---

## 🔧 Archivos de configuración creados

### `.vscode/settings.json`
Configuración del proyecto:
- Intérprete Python: `venv`
- Formato automático al guardar
- Linting con flake8
- Autocompletado mejorado
- Exclusión de archivos innecesarios

### `.vscode/launch.json`
Configuraciones de depuración:
- **Farmakit - Main**: Ejecutar aplicación principal
- **Farmakit - Current File**: Ejecutar archivo actual
- **Farmakit - Tests**: Ejecutar tests con pytest
- **Farmakit - Database Init**: Inicializar base de datos

### `.vscode/tasks.json`
Tareas automatizadas:
- Run Farmakit
- Run Tests
- Initialize Database
- Install Dependencies
- Upgrade pip

### `.vscode/extensions.json`
Extensiones recomendadas de VS Code

### `pytest.ini`
Configuración de pytest para tests

---

## 🚀 Comandos útiles

### Activar entorno virtual
```cmd
venv\Scripts\activate
```

### Desactivar entorno virtual
```cmd
deactivate
```

### Ejecutar aplicación
```cmd
python main.py
```

### Ejecutar tests
```cmd
pytest
```

### Instalar nueva dependencia
```cmd
pip install nombre-paquete
pip freeze > requirements.txt  # Actualizar requirements.txt
```

### Ver paquetes instalados
```cmd
pip list
```

---

## 🐛 Solución de problemas

### Problema: "python no se reconoce como comando"
**Solución**: Asegúrate de que Python está en el PATH del sistema.

### Problema: Error al activar el entorno en PowerShell
**Solución**: Ejecuta:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Problema: VS Code no detecta el entorno virtual
**Solución**: 
1. Reinicia VS Code
2. Presiona `Ctrl + Shift + P`
3. **Python: Select Interpreter**
4. Selecciona `.\venv\Scripts\python.exe`

### Problema: Errores al instalar pyzbar
**Solución**: pyzbar requiere librerías C. En Windows:
1. Descarga desde: https://sourceforge.net/projects/zbar/files/zbar/0.10/
2. O instala con: `pip install pyzbar-binary`

---

## ✅ Verificación final

Ejecuta estos comandos para verificar que todo está OK:

```cmd
# Verificar Python
python --version

# Verificar pip
pip --version

# Verificar que el entorno está activado
where python
# Debería mostrar: D:\DOCUMENTOS\EN_DESARROLLO\ANGEL\Farmakit\venv\Scripts\python.exe

# Listar paquetes instalados
pip list
```

---

## 📚 Próximos pasos

Una vez completada la configuración del entorno:

1. ✅ Entorno virtual creado
2. ✅ Dependencias instaladas
3. ✅ VS Code configurado
4. 🔄 **Siguiente: FASE 1 - Desarrollo de Base de Datos y Modelos**

---

## 💡 Consejos

- **Siempre activa el entorno virtual** antes de trabajar en el proyecto
- **Guarda frecuentemente** (VS Code tiene autoguardado configurado)
- **Usa la depuración** (F5) en lugar de prints cuando tengas problemas
- **Ejecuta tests** regularmente con `pytest`
- **Consulta el PLAN_DESARROLLO.md** para ver el roadmap completo

---

**¿Listo para continuar? Ejecuta los pasos 1-7 y confirma cuando esté todo instalado** 🚀
