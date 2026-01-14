# 🤝 Guía de Contribución a Farmakit

¡Gracias por tu interés en contribuir a Farmakit! Este documento te guiará en el proceso.

---

## 📋 Código de Conducta

Este proyecto sigue el [Contributor Covenant Code of Conduct](https://www.contributor-covenant.org/). Al participar, te comprometes a mantener un ambiente respetuoso y constructivo.

---

## 🚀 Cómo Contribuir

### **1. Fork y Clone**

```bash
# Fork el repositorio en GitHub
# Luego clona tu fork
git clone https://github.com/TU_USUARIO/Farmakit.git
cd Farmakit
```

### **2. Configurar Entorno**

```bash
# Crear entorno virtual
python -m venv venv

# Activar
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Instalar dependencias
pip install -r requirements.txt

# Instalar dependencias de desarrollo
pip install pytest flake8 black
```

### **3. Crear Rama**

```bash
# Crear rama descriptiva
git checkout -b feature/nombre-descriptivo
# o
git checkout -b bugfix/descripcion-del-bug
```

### **4. Hacer Cambios**

- Escribe código claro y documentado
- Sigue el estilo PEP 8
- Añade tests para nuevas funcionalidades
- Actualiza documentación si es necesario

### **5. Tests**

```bash
# Ejecutar todos los tests
pytest

# Con cobertura
pytest --cov=src
```

### **6. Linting**

```bash
# Formatear código
black src/

# Verificar estilo
flake8 src/
```

### **7. Commit**

```bash
# Mensajes de commit claros
git commit -m "feat: añadir exportación a Excel"
git commit -m "fix: corregir error en cálculo de stock"
git commit -m "docs: actualizar README con ejemplos"
```

**Formato de commits:**
- `feat:` Nueva funcionalidad
- `fix:` Corrección de bug
- `docs:` Cambios en documentación
- `style:` Formato, sin cambios de código
- `refactor:` Refactorización de código
- `test:` Añadir tests
- `chore:` Mantenimiento

### **8. Push y Pull Request**

```bash
# Push a tu fork
git push origin feature/nombre-descriptivo

# Crear Pull Request en GitHub
```

---

## 🐛 Reportar Bugs

### **Antes de Reportar**
1. Busca si ya existe un issue similar
2. Verifica que estás usando la última versión
3. Intenta reproducir el bug

### **Crear Issue**
Incluye:
- **Descripción**: Qué pasó y qué esperabas
- **Pasos para reproducir**: 1, 2, 3...
- **Entorno**: OS, Python version, etc.
- **Screenshots**: Si es posible
- **Logs**: Mensajes de error

---

## 💡 Sugerir Funcionalidades

1. Abre un issue con etiqueta `enhancement`
2. Describe claramente la funcionalidad
3. Explica por qué sería útil
4. Proporciona ejemplos de uso

---

## 📝 Estilo de Código

### **Python**
- Seguir PEP 8
- Docstrings en funciones públicas
- Type hints cuando sea posible
- Máximo 88 caracteres por línea (Black)

### **Ejemplo**

```python
def calcular_stock_total(producto_id: int) -> int:
    """
    Calcula el stock total de un producto.
    
    Args:
        producto_id: ID del producto
        
    Returns:
        Stock total en unidades
        
    Raises:
        ValueError: Si el producto no existe
    """
    # Implementación
    pass
```

---

## 🧪 Tests

### **Escribir Tests**

```python
def test_validar_ean13_valido():
    """Test de validación de EAN13 correcto"""
    assert validar_ean13("8470001234567") == True

def test_validar_ean13_invalido():
    """Test de validación de EAN13 incorrecto"""
    assert validar_ean13("1234567890123") == False
```

### **Ejecutar Tests**

```bash
# Todos los tests
pytest

# Un archivo específico
pytest tests/test_scanner.py

# Un test específico
pytest tests/test_scanner.py::test_validar_ean13_valido

# Con verbose
pytest -v

# Con cobertura
pytest --cov=src --cov-report=html
```

---

## 📚 Documentación

### **README**
- Mantener actualizado
- Incluir ejemplos claros
- Screenshots actualizados

### **Docstrings**
- Todas las funciones públicas
- Formato Google Style

### **Wiki**
- Tutoriales detallados
- Casos de uso
- FAQs

---

## 🔄 Proceso de Review

1. Pull Request creado
2. CI checks automáticos
3. Code review por mantenedores
4. Cambios solicitados (si aplica)
5. Aprobación y merge

**¿Cuánto tarda?**
- Normalmente 2-7 días
- Urgentes: 1-2 días

---

## ✅ Checklist antes de PR

- [ ] Tests pasan (`pytest`)
- [ ] Linting OK (`flake8 src/`)
- [ ] Código formateado (`black src/`)
- [ ] Documentación actualizada
- [ ] Commits descriptivos
- [ ] Rama actualizada con `main`

---

## 🎯 Áreas de Contribución

### **Prioritarias**
- 📊 Reportes y exportaciones (Fase 5)
- 🔔 Sistema de notificaciones
- 📝 Mejora de documentación
- 🧪 Más tests

### **Bienvenidas**
- 🌍 Traducciones (i18n)
- 🎨 Mejoras de UI/UX
- 🐛 Corrección de bugs
- ⚡ Optimizaciones

### **Avanzadas**
- 🔗 Integración OpenEMR
- 📱 Versión móvil
- ☁️ Cloud deployment

---

## 📞 Contacto

- **Issues**: [GitHub Issues](https://github.com/TU_USUARIO/Farmakit/issues)
- **Discussions**: [GitHub Discussions](https://github.com/TU_USUARIO/Farmakit/discussions)
- **Email**: tu.email@ejemplo.com

---

¡Gracias por contribuir a Farmakit! 🙏
