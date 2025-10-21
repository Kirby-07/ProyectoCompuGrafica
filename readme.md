# Proyecto de Computación Gráfica: Editor de Imágenes en Python

Este es un editor de imágenes de escritorio desarrollado como proyecto para la materia de Computación Gráfica. La aplicación permite cargar imágenes, aplicar una variedad de transformaciones y filtros en tiempo real, y guardar el resultado.

---

## ✨ Características Implementadas

La aplicación soporta las 15 transformaciones requeridas en la guía del proyecto:

- [x] **Ajustes de Color:** Brillo Global y por Canal (RGB).
- [x] **Ajustes de Contraste:** Logarítmico y Exponencial (Gamma).
- [x] **Filtros:** Foto Negativa, Conversión a Escala de Grises y Binarización con Umbral.
- [x] **Transformaciones Geométricas:** Recorte, Zoom (Recorte) y Rotación con ángulo libre.
- [x] **Análisis de Imagen:** Visualización del Histograma de luminancia.
- [x] **Composición de Imágenes:** Fusión de dos imágenes (con y sin ecualización previa).
- [x] **Manejo de Canales:** Extracción de capas RGB y CMYK.

---

## 🛠️ Tecnologías Utilizadas

*   **Lenguaje:** Python 3
*   **Interfaz Gráfica:** PySide6 (Qt for Python)
*   **Procesamiento de Imágenes:** NumPy y Pillow
*   **Visualización de Datos:** Matplotlib (para el histograma)

---

## 🚀 Guía de Instalación y Ejecución (Entorno Windows)

Este proyecto está diseñado para ser ejecutado en un entorno de Windows con Python. Sigue estos pasos para configurarlo.

### 1. Prerrequisitos

Asegúrate de tener instalado lo siguiente:

*   **Python 3.9 o superior:** Descárgalo desde [python.org](https://www.python.org/downloads/windows/). **Importante:** Durante la instalación, asegúrate de marcar la casilla que dice **"Add Python to PATH"**.
*   **Git:** Descárgalo desde [git-scm.com](https://git-scm.com/download/win).

### 2. Configuración del Proyecto

1.  **Abre una terminal:** Puedes usar PowerShell o el Símbolo del sistema (CMD).

2.  **Clona el repositorio:** Navega a la carpeta donde quieras guardar el proyecto (ej. `Documentos`) y clona el repositorio desde GitHub.
    ```bash
    cd C:\Users\TuUsuario\Documents
    git clone https://github.com/Kirby-07/ProyectoCompuGrafica.git
    cd tu-repositorio 
    ```
    *(Reemplaza la URL con la de tu repositorio)*

3.  **Crea y activa un entorno virtual:** Esta es una práctica recomendada para aislar las dependencias del proyecto.
    ```bash
    # Crear el entorno virtual (se creará una carpeta llamada .venv)
    python -m venv .venv

    # Activar el entorno virtual
    .\.venv\Scripts\activate
    ```
    Verás que el prompt de tu terminal ahora comienza con `(.venv)`. Esto indica que el entorno está activo.

4.  **Instala las dependencias:** Usa el gestor de paquetes `pip` para instalar todas las librerías necesarias, leyendo el archivo `requirements.txt`.
    ```bash
    # Usamos el método robusto para evitar problemas con el PATH
    python -m pip install -r requirements.txt
    ```
    Este comando instalará `PySide6`, `numpy`, `Pillow` y `matplotlib`.

### 3. Ejecución de la Aplicación

Con el entorno virtual aún activado (`(.venv)` visible en la terminal), ejecuta el script principal de la aplicación:
```bash
python app.py
```
La ventana del editor de imágenes debería aparecer en tu pantalla.

---

## 📖 Guía de Uso

1.  **Cargar Imagen:** Usa el botón **"Cargar Imagen Principal"** para abrir un archivo de imagen desde tu computador.
2.  **Aplicar Filtros:** Utiliza los botones en las secciones "Filtros y Efectos" y "Ajustes de Precisión" para modificar la imagen. Los efectos se aplicarán sobre la imagen visible.
3.  **Fusionar:** Para usar la fusión, primero carga una imagen principal y luego una secundaria usando el botón **"Cargar Imagen Secundaria"**. Después, presiona **"Fusionar con Principal"**.
4.  **Guardar Resultado:** Haz clic en **"Guardar Imagen..."** para abrir un diálogo y guardar tu imagen procesada en formato PNG, JPG o BMP.