# image_processor/transformaciones.py

from PIL import Image
import numpy as np
import matplotlib.pyplot as plt

class ImageProcessor:
    
    # --- MÉTODO CONSTRUCTOR AÑADIDO ---
    def __init__(self, image_path):
        """
        Este es el constructor. Se ejecuta al crear un objeto ImageProcessor.
        Su trabajo es cargar la imagen y prepararla para el procesamiento.
        """
        try:
            # Abrimos la imagen usando Pillow y nos aseguramos que esté en formato RGB
            original_image = Image.open(image_path).convert('RGB')
            # Creamos el array de NumPy que usarán todos los demás métodos
            self.image_array = np.array(original_image, dtype=np.uint8)
        except FileNotFoundError:
            print(f"Error: No se pudo encontrar el archivo de imagen en la ruta: {image_path}")
            # Creamos un array vacío para evitar que la aplicación crashee
            self.image_array = np.zeros((100, 100, 3), dtype=np.uint8)
        except Exception as e:
            print(f"Error al cargar la imagen: {e}")
            self.image_array = np.zeros((100, 100, 3), dtype=np.uint8)

    # --- TUS MÉTODOS DE TRANSFORMACIÓN (CON EL NOMBRE DE LA VARIABLE CORREGIDO) ---
    
    def ajustar_brillo(self, factor):
        temp_array = self.image_array.astype(np.int16)
        temp_array += factor
        self.image_array = np.clip(temp_array, 0, 255).astype(np.uint8)

    def ajustar_brillo_canal(self, canal, factor):
        temp_array = self.image_array.astype(np.int16)
        temp_array[:, :, canal] += factor
        self.image_array = np.clip(temp_array, 0, 255).astype(np.uint8)

    def contraste_logaritmico(self):
        c = 255 / np.log(1 + np.max(self.image_array))
        log_array = c * (np.log(1 + self.image_array.astype(np.float64)))
        self.image_array = log_array.astype(np.uint8)

    def contraste_exponencial(self, gamma=1.5):
        norm_array = self.image_array / 255.0
        gamma_array = np.power(norm_array, gamma)
        self.image_array = (gamma_array * 255).astype(np.uint8)

    def recortar(self, x1, y1, x2, y2):
        self.image_array = self.image_array[y1:y2, x1:x2]

    def rotar(self, angulo):
        imagen_temporal = Image.fromarray(self.image_array)
        imagen_rotada = imagen_temporal.rotate(angulo, expand=True, resample=Image.BICUBIC)
        # Manejar imágenes con canal alfa (transparencia) que puede añadir la rotación
        if imagen_rotada.mode == 'RGBA':
            self.image_array = np.array(imagen_rotada.convert('RGB'))
        else:
            self.image_array = np.array(imagen_rotada)

    def mostrar_histograma(self):
        r, g, b = self.image_array[:,:,0], self.image_array[:,:,1], self.image_array[:,:,2]
        gris = (0.299*r + 0.587*g + 0.114*b).astype(np.uint8)
        plt.hist(gris.ravel(), bins=256, range=[0, 256])
        plt.title('Histograma de Intensidad')
        plt.xlabel('Nivel de Píxel')
        plt.ylabel('Frecuencia')
        plt.show()

    def fusionar(self, otra_imagen_path, alpha=0.5):
        otra_imagen = Image.open(otra_imagen_path).convert('RGB')
        otra_imagen = otra_imagen.resize((self.image_array.shape[1], self.image_array.shape[0]))
        otro_array = np.array(otra_imagen, dtype=np.uint8)
        fusion_array = self.image_array * (1 - alpha) + otro_array * alpha
        self.image_array = fusion_array.astype(np.uint8)

    def extraer_canal(self, canal):
        canal_array = np.zeros_like(self.image_array)
        canal_array[:, :, canal] = self.image_array[:, :, canal]
        self.image_array = canal_array

    def convertir_a_negativo(self):
        self.image_array = 255 - self.image_array

    def convertir_a_grises(self):
        r, g, b = self.image_array[:,:,0], self.image_array[:,:,1], self.image_array[:,:,2]
        gris = 0.299 * r + 0.587 * g + 0.114 * b
        rgb_gris = np.stack((gris,)*3, axis=-1)
        self.image_array = rgb_gris.astype(np.uint8)

    def binarizar(self, umbral):
        r, g, b = self.image_array[:,:,0], self.image_array[:,:,1], self.image_array[:,:,2]
        gris = (0.299*r + 0.587*g + 0.114*b).astype(np.uint8)
        binario_array = np.where(gris > umbral, 255, 0).astype(np.uint8)
        self.image_array = np.stack((binario_array,)*3, axis=-1)
        
    def save_image(self, output_path):
        """
        Guarda el estado actual del image_array a un archivo.
        """
        processed_image = Image.fromarray(self.image_array)
        processed_image.save(output_path)