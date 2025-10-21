from PIL import Image
import numpy as np
import matplotlib.pyplot as plt

class ImageProcessor:
    """
    Clase para cargar, procesar y guardar imágenes utilizando NumPy y Pillow.
    Las transformaciones modifican el estado interno de la imagen cargada.
    """
    
    def __init__(self, image_path):
        """
        Inicializa el objeto cargando una imagen desde la ruta especificada.
        """
        try:
            # Abre la imagen y la convierte a formato RGB para estandarizarla.
            original_image = Image.open(image_path).convert('RGB')
            # Convierte la imagen de Pillow a un array de NumPy para el procesamiento numérico.
            self.image_array = np.array(original_image, dtype=np.uint8)
        except FileNotFoundError:
            print(f"Error: No se pudo encontrar el archivo de imagen en la ruta: {image_path}")
            # Se crea un array negro vacío para evitar que el programa falle.
            self.image_array = np.zeros((100, 100, 3), dtype=np.uint8)
        except Exception as e:
            print(f"Error al cargar la imagen: {e}")
            self.image_array = np.zeros((100, 100, 3), dtype=np.uint8)

    # --- Métodos de Transformación de Color y Contraste ---
    
    def ajustar_brillo(self, factor):
        # Convierte temporalmente a int16 para evitar desbordamiento (overflow) al sumar.
        temp_array = self.image_array.astype(np.int16)
        temp_array += factor
        # Limita los valores al rango válido de 0 a 255 antes de reconvertir.
        self.image_array = np.clip(temp_array, 0, 255).astype(np.uint8)

    def ajustar_brillo_canal(self, canal, factor):
        # Aplica el ajuste de brillo únicamente al canal de color especificado (0=R, 1=G, 2=B).
        temp_array = self.image_array.astype(np.int16)
        temp_array[:, :, canal] += factor
        self.image_array = np.clip(temp_array, 0, 255).astype(np.uint8)

    def contraste_logaritmico(self):
        # Aplica una transformación logarítmica para expandir los valores de los píxeles oscuros.
        c = 255 / np.log(1 + np.max(self.image_array))
        log_array = c * (np.log(1 + self.image_array.astype(np.float64)))
        self.image_array = log_array.astype(np.uint8)

    def contraste_exponencial(self, gamma=1.5):
        # Aplica una corrección gamma para ajustar el contraste general de la imagen.
        norm_array = self.image_array / 255.0
        gamma_array = np.power(norm_array, gamma)
        self.image_array = (gamma_array * 255).astype(np.uint8)

    def convertir_a_negativo(self):
        # Invierte los valores de los píxeles para obtener el negativo de la imagen.
        self.image_array = 255 - self.image_array

    def convertir_a_grises(self):
        # Convierte la imagen a escala de grises utilizando la fórmula de luminancia estándar.
        r, g, b = self.image_array[:,:,0], self.image_array[:,:,1], self.image_array[:,:,2]
        gris = 0.299 * r + 0.587 * g + 0.114 * b
        # Apila el canal de grises tres veces para crear una imagen RGB válida (donde R=G=B).
        rgb_gris = np.stack((gris,)*3, axis=-1)
        self.image_array = rgb_gris.astype(np.uint8)

    def binarizar(self, umbral):
        # Convierte a escala de grises como paso previo.
        r, g, b = self.image_array[:,:,0], self.image_array[:,:,1], self.image_array[:,:,2]
        gris = (0.299*r + 0.587*g + 0.114*b).astype(np.uint8)
        # Pone los píxeles en blanco o negro según si superan o no el umbral.
        binario_array = np.where(gris > umbral, 255, 0).astype(np.uint8)
        self.image_array = np.stack((binario_array,)*3, axis=-1)

    # --- Métodos de Transformación Geométrica y Composición ---
    
    def recortar(self, x1, y1, x2, y2):
        # Recorta la imagen utilizando slicing de NumPy. Formato: [y1:y2, x1:x2].
        self.image_array = self.image_array[y1:y2, x1:x2]

    def rotar(self, angulo):
        # Convierte el array de vuelta a una imagen de Pillow para usar su función de rotación.
        imagen_temporal = Image.fromarray(self.image_array)
        # expand=True evita que la imagen rotada se corte.
        imagen_rotada = imagen_temporal.rotate(angulo, expand=True, resample=Image.BICUBIC)
        
        # La rotación puede añadir un canal alfa (transparencia); nos aseguramos de volver a RGB.
        if imagen_rotada.mode == 'RGBA':
            self.image_array = np.array(imagen_rotada.convert('RGB'))
        else:
            self.image_array = np.array(imagen_rotada)

    def fusionar(self, otra_imagen_path, alpha=0.5):
        otra_imagen = Image.open(otra_imagen_path).convert('RGB')
        # Redimensiona la segunda imagen para que coincida con el tamaño de la imagen actual.
        otra_imagen = otra_imagen.resize((self.image_array.shape[1], self.image_array.shape[0]))
        otro_array = np.array(otra_imagen, dtype=np.uint8)
        # Aplica una fusión lineal (alpha blending) entre las dos imágenes.
        fusion_array = self.image_array * (1 - alpha) + otro_array * alpha
        self.image_array = fusion_array.astype(np.uint8)

    def _ecualizar_histograma(self):
        """
        Método privado para aplicar ecualización de histograma a la imagen actual.
        No se expone directamente, sino que se usa como paso previo a otras funciones.
        """
        # La ecualización se hace por canal de color en imágenes RGB.
        canales_ecualizados = []
        for i in range(3):
            canal = self.image_array[:, :, i]
            # Calcula el histograma del canal.
            hist, bins = np.histogram(canal.flatten(), 256, [0, 256])
            # Calcula la función de distribución acumulada (CDF).
            cdf = hist.cumsum()
            # Enmascara los valores de cdf que son cero para evitar divisiones por cero.
            cdf_m = np.ma.masked_equal(cdf, 0)
            # Aplica la fórmula de ecualización.
            cdf_m = (cdf_m - cdf_m.min()) * 255 / (cdf_m.max() - cdf_m.min())
            # Rellena los valores enmascarados (que eran cero) con cero.
            cdf_final = np.ma.filled(cdf_m, 0).astype('uint8')
            # Aplica el mapeo a los píxeles del canal.
            canales_ecualizados.append(cdf_final[canal])
        
        # Une los canales ecualizados de vuelta en una sola imagen.
        self.image_array = np.stack(canales_ecualizados, axis=-1)

    def fusionar_ecualizadas(self, otra_imagen_path, alpha=0.5):
        """
        Aplica ecualización de histograma a la imagen actual y a una segunda imagen
        antes de fusionarlas.
        """
        # Primero, ecualiza la imagen actual.
        self._ecualizar_histograma()
        
        # Crea un segundo procesador para la otra imagen y la ecualiza también.
        procesador_otro = ImageProcessor(otra_imagen_path)
        procesador_otro._ecualizar_histograma()
        
        # Redimensiona la segunda imagen (ya ecualizada) para que coincida.
        imagen_ecualizada_otro = Image.fromarray(procesador_otro.image_array)
        imagen_ecualizada_otro = imagen_ecualizada_otro.resize((self.image_array.shape[1], self.image_array.shape[0]))
        
        otro_array_ecualizado = np.array(imagen_ecualizada_otro)
        
        # Aplica la fusión lineal sobre las imágenes ya ecualizadas.
        fusion_array = self.image_array * (1 - alpha) + otro_array_ecualizado * alpha
        self.image_array = fusion_array.astype(np.uint8)

    # --- Métodos de Análisis y Canales ---
    
    def mostrar_histograma(self):
        # Calcula la versión en escala de grises para generar el histograma de luminancia.
        r, g, b = self.image_array[:,:,0], self.image_array[:,:,1], self.image_array[:,:,2]
        gris = (0.299*r + 0.587*g + 0.114*b).astype(np.uint8)
        # Genera y muestra el histograma utilizando Matplotlib.
        plt.hist(gris.ravel(), bins=256, range=[0, 256])
        plt.title('Histograma de Intensidad')
        plt.xlabel('Nivel de Píxel')
        plt.ylabel('Frecuencia')
        plt.show()

    def extraer_canal(self, canal):
        # Crea una imagen nueva que contiene únicamente la información de un canal de color.
        canal_array = np.zeros_like(self.image_array)
        canal_array[:, :, canal] = self.image_array[:, :, canal]
        self.image_array = canal_array

    def convertir_a_cmyk(self):
        """
        Convierte la imagen de RGB a CMYK y devuelve las cuatro capas (C, M, Y, K)
        como arrays de NumPy separados.
        """
        # Normaliza el array RGB al rango [0, 1] para los cálculos.
        rgb_norm = self.image_array.astype(np.float64) / 255.0
        r, g, b = rgb_norm[:,:,0], rgb_norm[:,:,1], rgb_norm[:,:,2]
        
        # Calcula la capa K (Negro). Es el complemento del valor más alto en cada píxel.
        k = 1 - np.maximum(np.maximum(r, g), b)
        
        # Evita la división por cero si k es 1 (negro puro).
        # np.divide maneja esto de forma segura.
        c = np.divide(1 - r - k, 1 - k, out=np.zeros_like(r), where=(1 - k) != 0)
        m = np.divide(1 - g - k, 1 - k, out=np.zeros_like(g), where=(1 - k) != 0)
        y = np.divide(1 - b - k, 1 - k, out=np.zeros_like(b), where=(1 - k) != 0)
        
        # Convierte las capas a un formato de imagen visualizable (0-255).
        # Las capas C, M, Y se visualizan como sus negativos en escala de grises.
        c_img = (c * 255).astype(np.uint8)
        m_img = (m * 255).astype(np.uint8)
        y_img = (y * 255).astype(np.uint8)
        k_img = (k * 255).astype(np.uint8)
        
        # Devuelve las cuatro capas como una tupla de arrays.
        return (c_img, m_img, y_img, k_img)
        
    # --- Guardado ---
    
    def save_image(self, output_path):
        # Convierte el array de NumPy procesado de vuelta a una imagen de Pillow.
        processed_image = Image.fromarray(self.image_array)
        # Guarda la imagen en la ruta de salida especificada.
        processed_image.save(output_path)