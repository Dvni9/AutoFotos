# AutoFotos

Utilidad CLI en Python para el procesamiento, renombrado y organización automatizada de lotes de fotografías.

> **Categoría:** Automatización de Imágenes · CLI  
> **Stack principal:** Python 3 · Batch (Windows)  
> **Autor:** Daniel San Miguel López  
> **Portfolio:** https://danielsanmiguel.vercel.app

---

## 1. Funcionalidades principales

1. **Procesamiento por lotes desde consola:**
   - Flujo guiado en `autofotos_cli.py` para tratar directorios completos de imágenes de forma repetible.
   - Lanzador directo `EJECUTAR_CLI.bat` para ejecución en un clic en Windows.

---

## 2. Arquitectura del repositorio

```text
AutoFotos/
├── .gitignore
├── EJECUTAR_CLI.bat
└── autofotos_cli.py
```

---

## 3. Puesta en marcha

```bash
# Clonar el repositorio
git clone https://github.com/Dvni9/AutoFotos.git
cd AutoFotos

# Ejecutar
EJECUTAR_CLI.bat
# o directamente:
python autofotos_cli.py
```

---

## 4. Tecnologías utilizadas

| Capa | Tecnología | Uso |
|---|---|---|
| Lenguaje | Python 3 | Motor CLI de procesamiento |
| Lanzador | Batch (.bat) | Ejecución rápida en Windows |
