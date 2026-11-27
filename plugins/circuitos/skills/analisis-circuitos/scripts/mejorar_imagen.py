#!/usr/bin/env python3
"""Mejora la imagen de un circuito (foto de libro, captura de pantalla) para leerla mejor.

Pasos: recorte opcional, ampliación, aplanado de iluminación (quita sombras de
la foto), reducción de ruido, enderezado suave, contraste local y nitidez.
Genera varias versiones; usa la que se vea más legible.

Uso:
    python3 mejorar_imagen.py entrada.jpg --salida mejorada/
    python3 mejorar_imagen.py entrada.png --recorte 100,80,900,600 --lado-objetivo 3000

Salidas en la carpeta indicada:
    01_gris_mejorada.png   gris con iluminación aplanada y contraste (la más fiel)
    02_binaria.png         blanco y negro limpio (ayuda con trazos finos)
    03_color_mejorada.png  solo si la entrada es en color (colores de resistencias, etc.)
"""
import argparse
import os
import sys

import cv2
import numpy as np


def leer(ruta):
    img = cv2.imread(ruta, cv2.IMREAD_UNCHANGED)
    if img is None:
        sys.exit(f"No se pudo leer la imagen: {ruta}")
    if img.ndim == 3 and img.shape[2] == 4:  # transparencia -> fondo blanco
        alfa = img[:, :, 3:4].astype(np.float32) / 255.0
        img = (img[:, :, :3] * alfa + 255 * (1 - alfa)).astype(np.uint8)
    return img


def ampliar(img, lado_objetivo, maximo=4.0):
    h, w = img.shape[:2]
    escala = min(maximo, max(1.0, lado_objetivo / max(h, w)))
    if escala > 1.01:
        img = cv2.resize(img, None, fx=escala, fy=escala, interpolation=cv2.INTER_LANCZOS4)
    return img, escala


def estimar_inclinacion(gris):
    """Ángulo de inclinación (grados) a partir de líneas casi horizontales o verticales."""
    bordes = cv2.Canny(gris, 50, 150)
    lado = max(gris.shape)
    lineas = cv2.HoughLinesP(bordes, 1, np.pi / 720, threshold=120, minLineLength=lado // 12, maxLineGap=lado // 150)
    if lineas is None or len(lineas) < 10:
        return 0.0
    angulos = []
    for x1, y1, x2, y2 in np.asarray(lineas).reshape(-1, 4):
        a = np.degrees(np.arctan2(y2 - y1, x2 - x1))
        a = (a + 45) % 90 - 45  # lleva a (-45, 45]: horizontal y vertical dan lo mismo
        if abs(a) < 10:
            angulos.append(a)
    if len(angulos) < 8:
        return 0.0
    return float(np.median(angulos))


def rotar(img, ang, relleno):
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=relleno)


def aplanar_iluminacion(gris):
    sigma = max(gris.shape) / 25
    fondo = cv2.GaussianBlur(gris, (0, 0), sigma)
    return cv2.divide(gris, fondo, scale=255)


def nitidez(img, cantidad=0.8, sigma=1.4):
    desenfoque = cv2.GaussianBlur(img, (0, 0), sigma)
    return cv2.addWeighted(img, 1 + cantidad, desenfoque, -cantidad, 0)


def limpiar_motas(binaria_negro_sobre_blanco, area_min):
    inv = 255 - binaria_negro_sobre_blanco
    n, etiquetas, stats, _ = cv2.connectedComponentsWithStats(inv, connectivity=8)
    limpia = np.zeros_like(inv)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] >= area_min:
            limpia[etiquetas == i] = 255
    return 255 - limpia


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada")
    ap.add_argument("--salida", default="mejorada")
    ap.add_argument("--recorte", default=None, help="x,y,ancho,alto en px de la imagen original")
    ap.add_argument("--lado-objetivo", type=int, default=2400, help="lado mayor deseado tras ampliar (px)")
    ap.add_argument("--sin-enderezar", action="store_true")
    a = ap.parse_args()

    os.makedirs(a.salida, exist_ok=True)
    img = leer(a.entrada)
    if a.recorte:
        x, y, w, h = [int(v) for v in a.recorte.split(",")]
        img = img[y:y + h, x:x + w]

    es_color = img.ndim == 3
    img, escala = ampliar(img, a.lado_objetivo)
    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if es_color else img.copy()

    if not a.sin_enderezar:
        ang = estimar_inclinacion(gris)
        if 0.3 < abs(ang) < 10:
            gris = rotar(gris, ang, 255)
            if es_color:
                img = rotar(img, ang, (255, 255, 255))
            print(f"Enderezado: {ang:.2f}°")

    plano = aplanar_iluminacion(gris)
    plano = cv2.fastNlMeansDenoising(plano, None, h=6, templateWindowSize=7, searchWindowSize=21)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    gris_mej = nitidez(clahe.apply(plano))
    cv2.imwrite(os.path.join(a.salida, "01_gris_mejorada.png"), gris_mej)

    bloque = int(max(31, (min(gris_mej.shape) // 28) | 1))
    binaria = cv2.adaptiveThreshold(gris_mej, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, bloque, 12)
    binaria = limpiar_motas(binaria, area_min=max(6, int(8 * escala)))
    cv2.imwrite(os.path.join(a.salida, "02_binaria.png"), binaria)

    salidas = ["01_gris_mejorada.png", "02_binaria.png"]
    if es_color:
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, ca, cb = cv2.split(lab)
        l = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(aplanar_iluminacion(l))
        color = nitidez(cv2.cvtColor(cv2.merge([l, ca, cb]), cv2.COLOR_LAB2BGR), 0.6)
        cv2.imwrite(os.path.join(a.salida, "03_color_mejorada.png"), color)
        salidas.append("03_color_mejorada.png")

    h, w = gris_mej.shape
    print(f"Ampliación ×{escala:.2f}, tamaño final {w}×{h}")
    for s in salidas:
        print(os.path.join(a.salida, s))


if __name__ == "__main__":
    main()
