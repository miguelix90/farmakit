# Atajos Útiles de VS Code para Farmakit

## ⌨️ Atajos esenciales de VS Code

### Navegación
| Atajo | Acción |
|-------|--------|
| `Ctrl + P` | Búsqueda rápida de archivos |
| `Ctrl + Shift + P` | Paleta de comandos |
| `Ctrl + B` | Mostrar/ocultar barra lateral |
| `Ctrl + J` | Mostrar/ocultar panel (terminal, problemas, etc.) |
| `Ctrl + Shift + E` | Explorador de archivos |
| `Ctrl + Shift + F` | Búsqueda en archivos |
| `Ctrl + Shift + G` | Control de código fuente (Git) |
| `Ctrl + Shift + D` | Panel de depuración |
| `Ctrl + Shift + X` | Extensiones |

### Editor
| Atajo | Acción |
|-------|--------|
| `Ctrl + S` | Guardar archivo |
| `Ctrl + Shift + S` | Guardar todo |
| `Ctrl + W` | Cerrar pestaña |
| `Ctrl + K, Ctrl + W` | Cerrar todas las pestañas |
| `Ctrl + Tab` | Cambiar entre pestañas abiertas |
| `Ctrl + \` | Dividir editor |
| `Alt + ↑/↓` | Mover línea arriba/abajo |
| `Shift + Alt + ↑/↓` | Duplicar línea arriba/abajo |
| `Ctrl + Shift + K` | Eliminar línea |
| `Ctrl + /` | Comentar/descomentar línea |
| `Ctrl + Shift + A` | Comentar/descomentar bloque |
| `Ctrl + D` | Seleccionar siguiente ocurrencia |
| `Ctrl + F2` | Seleccionar todas las ocurrencias |

### Terminal
| Atajo | Acción |
|-------|--------|
| ``Ctrl + Shift + ñ`` | Abrir terminal |
| `Ctrl + Shift + 5` | Dividir terminal |
| `Ctrl + Shift + C` | Copiar selección en terminal |
| `Ctrl + Shift + V` | Pegar en terminal |

### Python específico
| Atajo | Acción |
|-------|--------|
| `F5` | Iniciar depuración |
| `Ctrl + F5` | Ejecutar sin depurar |
| `F9` | Agregar/quitar punto de interrupción |
| `F10` | Paso por encima (Step Over) |
| `F11` | Paso a paso (Step Into) |
| `Shift + F11` | Salir (Step Out) |
| `Shift + F5` | Detener depuración |

### Formateo y refactorización
| Atajo | Acción |
|-------|--------|
| `Shift + Alt + F` | Formatear documento |
| `F2` | Renombrar símbolo |
| `F12` | Ir a definición |
| `Ctrl + Click` | Ir a definición |
| `Alt + F12` | Peek definición |
| `Shift + F12` | Buscar todas las referencias |

---

## 🎯 Comandos útiles para Farmakit

### Desde la paleta de comandos (`Ctrl + Shift + P`)

```
Python: Select Interpreter         → Seleccionar entorno virtual
Python: Run Python File in Terminal → Ejecutar archivo actual
Python: Start REPL                 → Abrir consola Python
Git: Commit                        → Hacer commit
Git: Push                          → Push a repositorio
Terminal: Run Task                 → Ejecutar tareas predefinidas
```

---

## 🔧 Tareas predefinidas (Terminal → Run Task)

Las siguientes tareas están configuradas en `.vscode/tasks.json`:

1. **Run Farmakit** - Ejecuta la aplicación principal
2. **Run Tests** - Ejecuta todos los tests con pytest
3. **Initialize Database** - Inicializa la base de datos
4. **Install Dependencies** - Instala dependencias desde requirements.txt
5. **Upgrade pip** - Actualiza pip a la última versión

Para ejecutar una tarea:
1. `Ctrl + Shift + P`
2. Escribe: `Tasks: Run Task`
3. Selecciona la tarea

---

## 🐛 Depuración

### Configuraciones disponibles (F5)

1. **Farmakit - Main** - Depurar aplicación principal
2. **Farmakit - Current File** - Depurar archivo actual
3. **Farmakit - Tests** - Depurar tests
4. **Farmakit - Database Init** - Depurar inicialización de BD

### Atajos durante depuración

| Atajo | Acción |
|-------|--------|
| `F5` | Continuar |
| `F10` | Paso por encima |
| `F11` | Entrar en función |
| `Shift + F11` | Salir de función |
| `Ctrl + Shift + F5` | Reiniciar |
| `Shift + F5` | Detener |
| `F9` | Punto de interrupción |

---

## 📝 Snippets útiles de Python

### En un archivo .py, escribe:

- `class` → Crear clase
- `def` → Crear función
- `ifmain` → Crear bloque if __name__ == "__main__"
- `try` → Bloque try-except
- `with` → Bloque with
- `for` → Bucle for
- `while` → Bucle while

---

## 🎨 Personalización

### Cambiar tema de color
`Ctrl + K, Ctrl + T` → Seleccionar tema

### Cambiar tamaño de fuente
`Ctrl + +` → Aumentar
`Ctrl + -` → Disminuir
`Ctrl + 0` → Restablecer

---

## 💡 Trucos productivos

### Multi-cursor
- `Alt + Click` → Añadir cursor
- `Ctrl + Alt + ↑/↓` → Añadir cursor arriba/abajo
- `Ctrl + D` → Seleccionar siguiente ocurrencia (multi-cursor automático)

### Selección de columna
- `Shift + Alt + Mouse Drag` → Selección rectangular

### Búsqueda y reemplazo
- `Ctrl + F` → Buscar
- `Ctrl + H` → Buscar y reemplazar
- `Ctrl + Shift + F` → Buscar en archivos
- `Ctrl + Shift + H` → Reemplazar en archivos

### Zen Mode (modo concentración)
- `Ctrl + K, Z` → Activar/desactivar modo Zen
- `Esc Esc` → Salir del modo Zen

---

## 🔍 Intellisense y autocompletado

### Activar sugerencias
- `Ctrl + Space` → Forzar autocompletado
- `Ctrl + Shift + Space` → Ayuda de parámetros
- `.` → Autocompletar miembros de objeto

### Navegación de código
- `Ctrl + Shift + O` → Ir a símbolo en archivo
- `Ctrl + T` → Ir a símbolo en workspace
- `Alt + ←/→` → Navegar hacia atrás/adelante

---

## 📊 Panel de problemas

- `Ctrl + Shift + M` → Mostrar panel de problemas
- Ver errores, warnings y sugerencias de linting

---

## 🧪 Testing

### Ejecutar tests
1. Click en el icono de testing en la barra lateral (`Ctrl + Shift + E`)
2. Ver todos los tests disponibles
3. Click derecho en un test → Run Test / Debug Test

---

## 🎯 Atajos específicos para este proyecto

### Flujo de trabajo típico:

1. **Abrir terminal**: ``Ctrl + Shift + ñ``
2. **Activar venv**: `venv\Scripts\activate`
3. **Ejecutar app**: `F5` o `Ctrl + F5`
4. **Ver problemas**: `Ctrl + Shift + M`
5. **Formatear código**: `Shift + Alt + F`
6. **Hacer commit**: `Ctrl + Shift + G` → escribir mensaje → `Ctrl + Enter`

---

## 📚 Recursos adicionales

- [VS Code Tips and Tricks](https://code.visualstudio.com/docs/getstarted/tips-and-tricks)
- [Python in VS Code](https://code.visualstudio.com/docs/languages/python)
- [Debugging in VS Code](https://code.visualstudio.com/docs/editor/debugging)

---

**💡 Tip**: Imprime esta guía o tenla a mano mientras aprendes los atajos. En poco tiempo los memorizarás y serás mucho más productivo!
