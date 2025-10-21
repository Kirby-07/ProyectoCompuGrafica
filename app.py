import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QFileDialog, QLabel
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtCore import Qt
from PySide6.QtUiTools import QUiLoader

# Se importa la clase que contiene toda la lógica de procesamiento de imágenes.
from image_processor.transformaciones import ImageProcessor

class EditorImagenesApp(QMainWindow):
    """
    Clase principal de la aplicación. Gestiona la ventana, carga la interfaz
    y conecta las acciones del usuario (eventos) con la lógica de procesamiento.
    """
    def __init__(self):
        super().__init__()
        
        # Carga el archivo de diseño .ui, que define la apariencia de la ventana.
        # Esto separa el diseño visual del código lógico.
        loader = QUiLoader()
        try:
            self.ui = loader.load("ui/GUI.ui", self)
        except FileNotFoundError:
            print("Error: No se encontró el archivo 'ui/GUI.ui'.")
            print("Asegúrate de que el archivo de diseño esté en la carpeta 'ui'.")
            sys.exit(1)
            
        self.setWindowTitle("Editor de Imágenes - Proyecto Computación Gráfica")

        # Variables de estado que guardan las imágenes cargadas y sus rutas.
        self.procesador_principal = None
        self.procesador_secundario = None
        self.ruta_imagen_principal = None
        self.ruta_imagen_secundaria = None
        self.ventanas_cmyk = []

        # Centraliza la conexión de todos los botones y sliders a sus funciones.
        self._conectar_controles()

    def _conectar_controles(self):
        """Conecta las señales (ej. 'clicked') de los widgets a sus slots (funciones)."""
        print("Conectando controles de la interfaz...")
        
        # Conexiones para cargar y guardar archivos.
        self.ui.btn_cargar_principal.clicked.connect(self.cargar_imagen_principal)
        self.ui.btn_guardar.clicked.connect(self.guardar_imagen)

        # Conexiones para filtros de un solo clic.
        self.ui.btn_negativo.clicked.connect(self.aplicar_negativo)
        self.ui.btn_grises.clicked.connect(self.aplicar_escala_de_grises)
        self.ui.btn_contraste_log.clicked.connect(self.aplicar_contraste_log)
        self.ui.btn_contraste_exp.clicked.connect(self.aplicar_contraste_exp)
        self.ui.btn_extraer_cmyk.clicked.connect(self.aplicar_extraccion_cmyk)

        # Conexiones para controles que requieren un valor (sliders, spinners).
        self.ui.slider_brillo.sliderReleased.connect(self.aplicar_brillo)
        self.ui.spin_rotacion.valueChanged.connect(self.aplicar_rotacion)
        self.ui.spin_binarizar.valueChanged.connect(self.aplicar_binarizacion)
        
        # Conexiones para la funcionalidad de fusionar dos imágenes.
        self.ui.btn_cargar_secundaria.clicked.connect(self.cargar_imagen_secundaria)
        self.ui.btn_fusionar.clicked.connect(self.aplicar_fusion)

    # --- Funciones (Slots) para Gestión de Archivos ---

    def cargar_imagen_principal(self):
        # Abre un diálogo para que el usuario seleccione un archivo de imagen.
        ruta, _ = QFileDialog.getOpenFileName(self, "Seleccionar Imagen Principal", "", "Imágenes (*.png *.jpg *.jpeg *.bmp)")
        if ruta:
            self.ruta_imagen_principal = ruta
            # Crea una instancia del procesador con la imagen seleccionada.
            self.procesador_principal = ImageProcessor(self.ruta_imagen_principal)
            self.actualizar_display(self.procesador_principal)
            print(f"Imagen principal cargada: {self.ruta_imagen_principal}")

    def guardar_imagen(self):
        if not self.procesador_principal:
            print("No hay imagen para guardar.")
            return
        # Abre un diálogo para que el usuario elija dónde guardar la imagen.
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar Imagen Como...", "", "PNG (*.png);;JPG (*.jpg);;BMP (*.bmp)")
        if ruta:
            self.procesador_principal.save_image(ruta)
            print(f"Imagen guardada en: {ruta}")

    # --- Funciones (Slots) para Filtros y Efectos ---

    def aplicar_negativo(self):
        if self.procesador_principal:
            self.procesador_principal.convertir_a_negativo()
            self.actualizar_display(self.procesador_principal)
            print("Filtro 'Negativo' aplicado.")

    def aplicar_escala_de_grises(self):
        if self.procesador_principal:
            self.procesador_principal.convertir_a_grises()
            self.actualizar_display(self.procesador_principal)
            print("Filtro 'Escala de Grises' aplicado.")
    
    def aplicar_contraste_log(self):
        if self.procesador_principal:
            self.procesador_principal.contraste_logaritmico()
            self.actualizar_display(self.procesador_principal)
            print("Filtro 'Contraste Logarítmico' aplicado.")

    def aplicar_contraste_exp(self):
        if self.procesador_principal:
            self.procesador_principal.contraste_exponencial()
            self.actualizar_display(self.procesador_principal)
            print("Filtro 'Contraste Exponencial' aplicado.")
            
    def aplicar_extraccion_cmyk(self):
        if not self.procesador_principal:
            print("Cargue una imagen principal primero.")
            return

        print("Extrayendo capas CMYK...")
        # Limpiamos las ventanas anteriores si existieran.
        self.ventanas_cmyk.clear()
        
        # Nuestro método del motor devuelve una tupla con 4 arrays de imagen.
        c, m, y, k = self.procesador_principal.convertir_a_cmyk()
        
        capas = {
            "Capa Cian (C)": c,
            "Capa Magenta (M)": m,
            "Capa Amarillo (Y)": y,
            "Capa Negro (K)": k
        }
        
        for titulo, array_capa in capas.items():
            # Las capas CMYK son de un solo canal (escala de grises).
            alto, ancho = array_capa.shape
            bytes_por_linea = ancho
            # Usamos QImage.Format_Grayscale8 para imágenes de un solo canal.
            q_img = QImage(array_capa.data, ancho, alto, bytes_por_linea, QImage.Format_Grayscale8)
            
            # --- Creamos una nueva ventana para cada capa ---
            # Usamos QLabel para mostrar la imagen, igual que en la ventana principal.
            label_imagen = QLabel()
            label_imagen.setPixmap(QPixmap.fromImage(q_img))
            label_imagen.setAlignment(Qt.AlignCenter)
            
            # Creamos una nueva ventana y le ponemos el label dentro.
            nueva_ventana = QMainWindow()
            nueva_ventana.setCentralWidget(label_imagen)
            nueva_ventana.setWindowTitle(titulo)
            nueva_ventana.resize(400, 400)
            
            # Le decimos a la ventana que se destruya a sí misma cuando se cierre.
            # Esto libera la memoria y permite que la aplicación principal se cierre correctamente.
            nueva_ventana.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            
            nueva_ventana.show()
            
            # Añadimos la ventana a nuestra lista para que no desaparezca mientras esté visible.
            # Cuando el usuario la cierre, se eliminará sola de la memoria.
            self.ventanas_cmyk.append(nueva_ventana)
    # --- Funciones (Slots) para Ajustes de Precisión ---

    def _recargar_procesador_principal(self):
        """Restaura la imagen a su estado original antes de aplicar un ajuste.
        Esto es crucial para que los sliders no apliquen efectos de forma acumulativa."""
        if self.ruta_imagen_principal:
            self.procesador_principal = ImageProcessor(self.ruta_imagen_principal)
            return True
        return False

    def aplicar_brillo(self):
        if self._recargar_procesador_principal():
            valor = self.ui.slider_brillo.value()
            self.procesador_principal.ajustar_brillo(valor)
            self.actualizar_display(self.procesador_principal)
            print(f"Ajuste de brillo: {valor}")

    def aplicar_rotacion(self):
        if self._recargar_procesador_principal():
            valor = self.ui.spin_rotacion.value()
            self.procesador_principal.rotar(valor)
            self.actualizar_display(self.procesador_principal)
            print(f"Ajuste de rotación: {valor}°")
            
    def aplicar_binarizacion(self):
        if self._recargar_procesador_principal():
            valor = self.ui.spin_binarizar.value()
            self.procesador_principal.binarizar(valor)
            self.actualizar_display(self.procesador_principal)
            print(f"Binarización con umbral: {valor}")

    # --- Funciones (Slots) para Fusión de Imágenes ---

    def cargar_imagen_secundaria(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Seleccionar Imagen Secundaria", "", "Imágenes (*.png *.jpg *.jpeg *.bmp)")
        if ruta:
            self.ruta_imagen_secundaria = ruta
            self.procesador_secundario = ImageProcessor(self.ruta_imagen_secundaria)
            self.ui.lbl_info_secundaria.setText("Imagen cargada.")
            print(f"Imagen secundaria cargada: {self.ruta_imagen_secundaria}")

    def aplicar_fusion(self):
        if self.procesador_principal and self.procesador_secundario:
            # Creamos una copia del procesador principal para trabajar sobre ella.
            resultado_fusion = ImageProcessor(self.ruta_imagen_principal)
            
            # --- LÓGICA MODIFICADA ---
            # Verificamos si la casilla de ecualización está marcada.
            if self.ui.check_ecualizar_fusion.isChecked():
                print("Aplicando fusión con ecualización previa...")
                # Llamamos al nuevo método de la librería.
                resultado_fusion.fusionar_ecualizadas(self.ruta_imagen_secundaria, alpha=0.5)
            else:
                print("Aplicando fusión normal...")
                # Llamamos al método de fusión original.
                resultado_fusion.fusionar(self.ruta_imagen_secundaria, alpha=0.5)
            
            # El resultado de cualquiera de las dos operaciones se convierte en la nueva imagen principal.
            self.procesador_principal = resultado_fusion
            self.actualizar_display(self.procesador_principal)
        else:
            print("Error: Se necesitan dos imágenes para fusionar.")
            

    # --- Función Auxiliar para Mostrar la Imagen ---

    def actualizar_display(self, procesador):
        """Convierte el array de NumPy del procesador a un QPixmap y lo muestra en la interfaz."""
        if not procesador:
            self.ui.lbl_visor_imagen.setText("No hay imagen para mostrar.")
            return

        array_imagen = procesador.image_array
        alto, ancho, canales = array_imagen.shape
        bytes_por_linea = canales * ancho
        
        # Define el formato de color correcto para QImage.
        if canales == 3:
            formato = QImage.Format_RGB888
        elif canales == 4:
            formato = QImage.Format_RGBA8888
        else:
            print("Formato de imagen no soportado para visualización.")
            return

        # Crea un objeto QImage a partir del buffer de datos del array de NumPy.
        q_img = QImage(array_imagen.data, ancho, alto, bytes_por_linea, formato)
        q_img_clonada = q_img.copy() # Copia para evitar problemas de gestión de memoria.
        
        # Convierte el QImage a QPixmap, que es el formato que usa QLabel para mostrar imágenes.
        pixmap = QPixmap.fromImage(q_img_clonada)
        
        # Escala la imagen para que se ajuste al tamaño del visor manteniendo la proporción.
        self.ui.lbl_visor_imagen.setPixmap(
            pixmap.scaled(
                self.ui.lbl_visor_imagen.size(), 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
        )

# --- Punto de Entrada de la Aplicación ---
# Este bloque solo se ejecuta si el script se corre directamente.
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    window = EditorImagenesApp()
    window.ui.show()
    sys.exit(app.exec())