# HUD de actitud (OpenCV)

Este pequeño proyecto muestra un HUD de actitud (línea de horizonte, símbolo de avión y telemetría simulada) usando la cámara y OpenCV.

> Requisito importante: este proyecto requiere Python 3.13 para su ejecución (se ha probado con 3.13.x).

## Requisitos
- Python 3.13
- Webcam o cámara disponible en el sistema (o una cámara virtual)
- Paquetes listados en `requirements.txt` (actualmente: `opencv-python==4.12.0`, `numpy==2.2.6`).

## Instalación (Windows — PowerShell)

1. Verifica la versión de Python (debe ser 3.13.x):

```powershell
python --version
# o, si tienes el lanzador de Windows:
py -3.13 --version
```

2. Crea y activa un entorno virtual (recomendado):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Actualiza pip e instala dependencias:

```powershell
python -m pip install --upgrade pip
python -m pip install -r .\requirements.txt
```

> Nota: si vas a ejecutar en un servidor sin interfaz gráfica (headless), considera usar `opencv-python-headless` en lugar de `opencv-python`. Por ejemplo:
>
> ```powershell
> python -m pip install opencv-python-headless==4.12.0
> ```
>
> Ten en cuenta que en modo headless las ventanas de OpenCV (`cv2.imshow`) no funcionarán.

## Ejecutar

En el entorno activado ejecuta:

```powershell
python .\main.py
```

La ventana de la cámara se abrirá. Presiona `q` sobre la ventana para salir.

## Configuración rápida

- Cambiar índice de la cámara: edita la variable `CAM_INDEX` en `main.py` (por defecto 0).
- Si la imagen aparece espejada, ajusta `FLIP_HORIZONTAL = True/False` en `main.py`.
- Otras constantes útiles están en la cabecera de `main.py` (colores, escalas, etc.).

## Verificación rápida

Si tienes problemas con versiones o imports, prueba:

```powershell
python -c "import sys, cv2, numpy; print('python', sys.version.split()[0]); print('cv2', cv2.__version__); print('numpy', numpy.__version__)"
```

Esto imprimirá las versiones usadas por el intérprete.

## Problemas comunes y soluciones

- Error al abrir la cámara: asegúrate de que otra aplicación no esté usando la cámara y prueba con otro `CAM_INDEX`.
- ImportError de `cv2` o `numpy`: reinstala con `python -m pip install -r .\requirements.txt` o instala paquetes individualmente.
- En plataformas sin GUI, reemplaza `opencv-python` por `opencv-python-headless` (pierdes funcionalidad de ventana).