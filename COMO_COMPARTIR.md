# 📦 Guía para Compartir el Proyecto Farmakit

## Opción 1: Compartir como ZIP (Recomendada)

### Pasos para crear el paquete:

1. **Eliminar archivos innecesarios:**
   - Borra la carpeta `venv/` (si existe)
   - Borra la carpeta `data/` (si existe)
   - Borra todos los `__pycache__/`

2. **Comprimir el proyecto:**
   - Windows: Clic derecho → Enviar a → Carpeta comprimida
   - Linux/macOS: `zip -r Farmakit.zip Farmakit/ -x "*/venv/*" "*/data/*" "*/__pycache__/*"`

3. **El ZIP debe contener:**
   ```
   Farmakit/
   ├── main.py
   ├── requirements.txt
   ├── README.md
   ├── install.bat          # Para Windows
   ├── install.sh           # Para Linux/macOS
   ├── .gitignore
   └── src/
       ├── controllers/
       ├── database/
       ├── models/
       ├── utils/
       └── views/
   ```

4. **Compartir:**
   - Envía `Farmakit.zip` por:
     - Email (si < 25MB)
     - WeTransfer / Google Drive / Dropbox
     - USB

### Tamaño aproximado: 
- **Sin venv ni data:** ~500 KB - 2 MB
- **Con dependencias (venv):** ~200-300 MB (NO recomendado)

---

## Opción 2: Compartir por GitHub (Privado)

### Si prefieres usar Git:

1. **Crear repositorio en GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit - Farmakit v1.0"
   git branch -M main
   git remote add origin https://github.com/tu-usuario/farmakit.git
   git push -u origin main
   ```

2. **Hacer el repositorio privado**
   - En GitHub → Settings → Change visibility → Private

3. **Invitar a tu amigo:**
   - Settings → Manage access → Invite collaborator
   - Tu amigo podrá clonar con:
     ```bash
     git clone https://github.com/tu-usuario/farmakit.git
     ```

---

## Opción 3: OneDrive / Google Drive

1. **Subir la carpeta completa** (sin venv ni data)
2. **Compartir el enlace** con permiso de "Ver"
3. Tu amigo descarga y sigue el README

---

## 📝 Instrucciones para tu amigo:

### Después de descargar:

**Windows:**
```bash
1. Descomprimir Farmakit.zip
2. Doble clic en install.bat
3. Seguir las instrucciones en pantalla
```

**Linux/macOS:**
```bash
1. Descomprimir Farmakit.zip
2. cd Farmakit
3. chmod +x install.sh
4. ./install.sh
5. Seguir las instrucciones
```

**Manual (todas las plataformas):**
```bash
1. Descomprimir Farmakit.zip
2. cd Farmakit
3. python -m venv venv
4. venv\Scripts\activate      # Windows
   source venv/bin/activate   # Linux/macOS
5. pip install -r requirements.txt
6. python main.py
7. Opción 1 → Inicializar BD
8. Opción 4 → Datos de prueba (opcional)
9. Opción 2 → Ejecutar app
```

---

## ⚠️ Qué NO incluir al compartir:

❌ **venv/** - Se crea localmente
❌ **data/farmakit.db** - Se crea automáticamente
❌ **__pycache__/** - Se genera automáticamente
❌ **.vscode/** o **.idea/** - Configuración personal del IDE

---

## ✅ Checklist antes de compartir:

- [ ] README.md actualizado con instrucciones
- [ ] requirements.txt con todas las dependencias
- [ ] .gitignore para excluir archivos innecesarios
- [ ] Scripts de instalación (install.bat / install.sh)
- [ ] Carpeta venv/ eliminada
- [ ] Carpeta data/ eliminada
- [ ] Carpetas __pycache__/ eliminadas
- [ ] Proyecto probado en un entorno limpio

---

## 🎯 Recomendación Final:

**Para solo enseñar el proyecto:**
→ **Opción 1 (ZIP)** es la más simple y directa

**Para colaboración futura:**
→ **Opción 2 (GitHub)** permite control de versiones

---

## 📧 Mensaje para tu amigo:

```
Hola! Te envío Farmakit, un sistema de gestión farmacéutica.

Para instalarlo:
1. Descomprime el ZIP
2. Ejecuta install.bat (Windows) o install.sh (Linux/Mac)
3. Sigue las instrucciones

Credenciales:
- Usuario: admin
- Contraseña: admin123

Si tienes problemas, revisa el README.md

¡Espero que te guste!
```
