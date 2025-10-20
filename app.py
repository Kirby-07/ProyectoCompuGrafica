# app.py

import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QFileDialog
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtCore import Qt
from PySide6.QtUiTools import QUiLoader

# Importamos nuestro motor de procesamiento de imágenes
from image_processor.transformaciones import ImageProcessor

class EditorImagenesApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Cargar el archivo de diseño .ui que creamos
        loader = QUiLoader()
        try:
            self.ui = loader.load("ui/GUI.ui", self)
        except FileNotFoundError:
            print("Error: No se encontró el archivo 'ui/GUI.ui'.")
            print("Asegúrate de que el archivo de diseño esté en la carpeta 'ui'.")
            sys.exit(1)
            
        self.setWindowTitle("Editor de Imágenes - Proyecto Computación Gráfica")

        # --- Variables de Estado ---
        self.procesador_principal = None
        self.procesador_secundario = None
        self.ruta_imagen_principal = None
        self.ruta_imagen_secundaria = None

        # --- Conexiones de Señales a Slots ---
        self._conectar_controles()

    def _conectar_controles(self):
        """Método central para conectar todos los widgets de la UI a sus funciones."""
        print("Conectando controles de la interfaz...")
        
        # Grupo: Gestión de Archivos
        self.ui.btn_cargar_principal.clicked.connect(self.cargar_imagen_principal)
        self.ui.btn_guardar.clicked.connect(self.guardar_imagen)

        # Grupo: Filtros y Efectos
        self.ui.btn_negativo.clicked.connect(self.aplicar_negativo)
        self.ui.btn_grises.clicked.connect(self.aplicar_escala_de_grises)
        self.ui.btn_contraste_log.clicked.connect(self.aplicar_contraste_log)
        self.ui.btn_contraste_exp.clicked.connect(self.aplicar_contraste_exp)

        # Grupo: Ajustes de Precisión
        self.ui.slider_brillo.sliderReleased.connect(self.aplicar_brillo)
        self.ui.spin_rotacion.valueChanged.connect(self.aplicar_rotacion)
        self.ui.spin_binarizar.valueChanged.connect(self.aplicar_binarizacion)
        
        # Grupo: Fusión de Imágenes
        self.ui.btn_cargar_secundaria.clicked.connect(self.cargar_imagen_secundaria)
        self.ui.btn_fusionar.clicked.connect(self.aplicar_fusion)

    # --- Slots para Gestión de Archivos ---
    def cargar_imagen_principal(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Seleccionar Imagen Principal", "", "Imágenes (*.png *.jpg *.jpeg *.bmp)")
        if ruta:
            self.ruta_imagen_principal = ruta
            self.procesador_principal = ImageProcessor(self.ruta_imagen_principal)
            self.actualizar_display(self.procesador_principal)
            print(f"Imagen principal cargada: {self.ruta_imagen_principal}")

    def guardar_imagen(self):
        if not self.procesador_principal:
            print("No hay imagen para guardar.")
            return

        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar Imagen Como...", "", "PNG (*.png);;JPG (*.jpg);;BMP (*.bmp)")
        if ruta:
            self.procesador_principal.save_image(ruta)
            print(f"Imagen guardada en: {ruta}")

    # --- Slots para Filtros y Efectos ---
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

    # --- Slots para Ajustes de Precisión ---
    def _recargar_procesador_principal(self):
        """Función auxiliar para recargar la imagen original antes de aplicar un ajuste."""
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

    # --- Slots para Fusión de Imágenes ---
    def cargar_imagen_secundaria(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Seleccionar Imagen Secundaria", "", "Imágenes (*.png *.jpg *.jpeg *.bmp)")
        if ruta:
            self.ruta_imagen_secundaria = ruta
            self.procesador_secundario = ImageProcessor(self.ruta_imagen_secundaria)
            self.ui.lbl_info_secundaria.setText("Imagen cargada.")
            print(f"Imagen secundaria cargada: {self.ruta_imagen_secundaria}")

    def aplicar_fusion(self):
        if self.procesador_principal and self.procesador_secundario:
            # Creamos una copia del procesador principal para no modificarlo directamente
            resultado_fusion = ImageProcessor(self.ruta_imagen_principal)
            resultado_fusion.fusionar(self.ruta_imagen_secundaria, alpha=0.5)
            
            # El resultado se convierte en la nueva imagen principal
            self.procesador_principal = resultado_fusion
            self.actualizar_display(self.procesador_principal)
            print("Imágenes fusionadas.")
        else:
            print("Error: Se necesitan dos imágenes para fusionar.")
            # Opcional: Mostrar un mensaje de error en la UI

    # --- Función Auxiliar para Mostrar la Imagen en el Visor ---
    def actualizar_display(self, procesador):
        """Toma un objeto procesador y muestra su imagen en el visor."""
        if not procesador:
            self.ui.lbl_visor_imagen.setText("No hay imagen para mostrar.")
            return

        array_imagen = procesador.image_array
        alto, ancho, canales = array_imagen.shape
        bytes_por_linea = canales * ancho
        
        # Determinar el formato correcto de la imagen (RGB o RGBA)
        if canales == 3:
            formato = QImage.Format_RGB888
        elif canales == 4:
            formato = QImage.Format_RGBA8888
        else:
            print("Formato de imagen no soportado para visualización.")
            return

        q_img = QImage(array_imagen.data, ancho, alto, bytes_por_linea, formato)
        
        # Es importante clonar la QImage si el array de numpy puede ser modificado después,
        # para evitar problemas de memoria.
        q_img_clonada = q_img.copy()
        
        pixmap = QPixmap.fromImage(q_img_clonada)
        
        self.ui.lbl_visor_imagen.setPixmap(
            pixmap.scaled(
                self.ui.lbl_visor_imagen.size(), 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
        )

# --- Punto de Entrada de la Aplicación ---
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = EditorImagenesApp()
    window.ui.show()
    sys.exit(app.exec())