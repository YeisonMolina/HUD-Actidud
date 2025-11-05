import cv2
import numpy as np
from datetime import datetime
import math
import time

# ---------- CONFIG ----------
CAM_INDEX = 0               # índice de cámara
FLIP_HORIZONTAL = True      # True si la cámara frontal está espejada
SMALL_TEXT_SCALE = 0.55
TEXT_COLOR = (128, 128, 128)
TEXT_THICK = 1
HORIZON_COLOR = (39, 218, 245) # línea del horizonte
AIRCRAFT_COLOR = (255, 255, 255)
# escala para convertir grados de pitch -> pixeles verticales (ajusta según resolución)
PITCH_PIXELS_PER_DEGREE = 3.0

# ---------- SIMULADOR IMU / SERVOS ----------
# Esta función devuelve (roll, pitch, yaw) en grados y (pan, tilt) en grados.
# Reemplaza por lectura real de tu IMU/servos.
def simulate_imu_and_servos(t):
    # oscilaciones diferentes para ver el efecto
    roll  = 12.0 * math.sin(0.7 * t)       # inclinación lateral (ala a ala)
    pitch = 12.0  * math.sin(0.5 * t + 0.3) # cabeceo (nariz arriba/abajo)
    yaw   = 25.0 * math.sin(0.2 * t + 1.0) # guiñada (rotación alrededor vertical)
    # servos pan/tilt simulados (pan = yaw relativo, tilt = pitch relativo)
    pan  = yaw
    tilt = pitch
    return roll, pitch, yaw, pan, tilt

# ---------- DIBUJOS UTILITARIOS ----------
def draw_horizon(img, center, roll_deg, pitch_deg, line_color=(255,0,0), thickness=2):
    """
    Dibuja una línea de horizonte inclinada por roll y desplazada por pitch.
    center: (x,y) centro de la imagen
    roll_deg: rotación (grados) positiva = hacia la derecha (convención)
    pitch_deg: positivo = nariz arriba (mueve horizon hacia abajo)
    """
    h, w = img.shape[:2]
    cx, cy = center

    # desplazamiento vertical por pitch
    dy = int(-pitch_deg * PITCH_PIXELS_PER_DEGREE)  # signo para que pitch+ suba nariz -> horizon baja
    cy_shifted = cy + dy

    # longitud de la línea (suficientemente larga para atravesar la imagen)
    L = int(max(w, h) * 1.5)
    # ángulo en rad
    theta = math.radians(roll_deg)

    # extremos antes de rotar alrededor del centro (alineados horizontalmente)
    x1, y1 = cx - L, cy_shifted
    x2, y2 = cx + L, cy_shifted

    # rotar cada punto alrededor de (cx, cy_shifted) por theta
    def rotate_point(x, y, cx, cy, ang):
        xr = cx + math.cos(ang) * (x - cx) - math.sin(ang) * (y - cy)
        yr = cy + math.sin(ang) * (x - cx) + math.cos(ang) * (y - cy)
        return int(xr), int(yr)

    p1 = rotate_point(x1, y1, cx, cy_shifted, theta)
    p2 = rotate_point(x2, y2, cx, cy_shifted, theta)
    cv2.line(img, p1, p2, line_color, thickness, cv2.LINE_AA)

    # opcional: dibujar marcas de ±15° pitch en el centro
    for deg in  range(-15, 16, 5):
        dy_mark = int(-deg * PITCH_PIXELS_PER_DEGREE)
        y_mark = cy + dy_mark
        # línea pequeña horizontal centrada
        xA = int(cx - 40)
        xB = int(cx - 10)
        # rotar la marca también por roll alrededor del centro de horizon (aprox)
        m1 = rotate_point(xA, y_mark, cx, cy_shifted, theta)
        m2 = rotate_point(xB, y_mark, cx, cy_shifted, theta)
        cv2.line(img, m1, m2, (200,200,200), 1, cv2.LINE_AA)
        cv2.putText(img, f"{deg:+} deg", (m2[0]+6, m2[1]+4),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200,200,200), 1, cv2.LINE_AA)

def draw_aircraft_symbol(img, center, size=20, color=(0,255,255), thickness=2):
    cx, cy = center
    # triángulo simple tipo HUD
    pts = np.array([
        [cx, cy - size],
        [cx - size, cy + size//2],
        [cx + size, cy + size//2]
    ], np.int32)
    cv2.polylines(img, [pts], isClosed=True, color=color, thickness=thickness, lineType=cv2.LINE_AA)
    cv2.line(img, (cx - size//2, cy), (cx + size//2, cy), color, thickness, cv2.LINE_AA)

# ---------- MAIN ----------
def main():
    cap = cv2.VideoCapture(CAM_INDEX)
    if not cap.isOpened():
        print("No se pudo abrir la cámara:", CAM_INDEX)
        return

    fps_time = time.time()
    t0 = time.time()
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # corregir espejo si es necesario (cámara frontal)
        if FLIP_HORIZONTAL:
            frame = cv2.flip(frame, 1)

        h, w = frame.shape[:2]
        cx, cy = w // 2, h // 2

        # Simulador IMU/servos (reemplazar por lecturas reales)
        t = time.time() - t0
        roll, pitch, yaw, pan, tilt = simulate_imu_and_servos(t)

        # DIBUJOS: horizon + símbolo de avión + textos
        draw_horizon(frame, (cx, cy), roll_deg=roll, pitch_deg=pitch, line_color=HORIZON_COLOR, thickness=2)
        draw_aircraft_symbol(frame, (cx, cy + 80), size=18, color=AIRCRAFT_COLOR, thickness=2)

        # texto fecha y hora (pequeño)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(frame, timestamp, (10, 22),
                    cv2.FONT_HERSHEY_SIMPLEX, SMALL_TEXT_SCALE, TEXT_COLOR, TEXT_THICK, cv2.LINE_AA)

        # texto de telemetría
        telemetry = [
            f"Roll (deg):  {roll:6.2f}",
            f"Pitch (deg): {pitch:6.2f}",
            f"Yaw (deg):   {yaw:6.2f}",
            f"Pan (deg):   {pan:6.2f}",
            f"Tilt (deg):  {tilt:6.2f}"
        ]
        for i, line in enumerate(telemetry):
            cv2.putText(frame, line, (10, 45 + i*20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, TEXT_COLOR, 1, cv2.LINE_AA)

        # FPS simple
        now = time.time()
        fps = 1.0 / (now - fps_time) if (now - fps_time) > 0 else 0.0
        fps_time = now
        cv2.putText(frame, f"FPS: {fps:4.1f}", (w-110, 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, TEXT_COLOR, 1, cv2.LINE_AA)

        cv2.imshow("Camara - HUD Actitud", frame)

        # salir con 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
