# Dockerfile Definitivo
FROM python:3.9-slim-bullseye
WORKDIR /app

# Bloque de instalación de dependencias COMPLETO Y FINAL
RUN apt-get update && apt-get install -y \
    # Dependencias de Qt6 y X11 (las que ya tenías)
    libgl1-mesa-glx \
    libegl1 \
    libxkbcommon-x11-0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-render-util0 \
    libxcb-xinerama0 \
    libxcb-xfixes0 \
    # Dependencias de Fuentes y Sistema (cruciales)
    libfontconfig1 \
    libdbus-1-3 \
    # LA LIBRERÍA QUE FALTA AHORA y sus compañeras
    libglib2.0-0 \
    libxcb-cursor0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

CMD ["python", "app.py"]