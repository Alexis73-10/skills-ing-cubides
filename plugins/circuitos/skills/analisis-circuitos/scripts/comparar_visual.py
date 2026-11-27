#!/usr/bin/env python3
"""Genera una imagen lado a lado: original (foto o captura) y reconstrucción SVG.

Sirve para la confirmación visual con el usuario: así ve el circuito original y
el dibujo vectorizado en la misma imagen y puede revisar valores, polaridades y
sentidos de fuentes.

Uso:
    python3 comparar_visual.py original.jpg circuito.svg --salida comparacion.png
"""
import argparse
import io
import os
import sys

import cairosvg
from PIL import Image, ImageDraw, ImageFont


def fuente(tam):
    for ruta in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
    ):
        if os.path.exists(ruta):
            return ImageFont.truetype(ruta, tam)
    return ImageFont.load_default()


def ajustar(img, alto):
    w, h = img.size
    return img.resize((max(1, int(w * alto / h)), alto), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original")
    ap.add_argument("svg")
    ap.add_argument("--salida", default="comparacion.png")
    ap.add_argument("--altura", type=int, default=800, help="alto común de ambas imágenes en px")
    a = ap.parse_args()

    orig = Image.open(a.original).convert("RGB")
    png = cairosvg.svg2png(url=a.svg, output_height=a.altura, background_color="white")
    recon = Image.open(io.BytesIO(png)).convert("RGB")
    orig = ajustar(orig, a.altura)
    recon = ajustar(recon, a.altura)

    margen, banda, sep = 24, 56, 30
    W = orig.width + recon.width + sep + 2 * margen
    H = a.altura + banda + 2 * margen
    lienzo = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(lienzo)
    f = fuente(26)
    x1 = margen
    x2 = margen + orig.width + sep
    d.text((x1, margen // 2 + 6), "ORIGINAL", fill=(20, 20, 20), font=f)
    d.text((x2, margen // 2 + 6), "RECONSTRUCCIÓN VECTORIAL (SVG)", fill=(20, 20, 20), font=f)
    y = banda + margen // 2
    lienzo.paste(orig, (x1, y))
    lienzo.paste(recon, (x2, y))
    d.rectangle([x1 - 1, y - 1, x1 + orig.width, y + a.altura], outline=(120, 120, 120), width=2)
    d.rectangle([x2 - 1, y - 1, x2 + recon.width, y + a.altura], outline=(120, 120, 120), width=2)
    lienzo.save(a.salida)
    print(f"Comparación guardada en {a.salida} ({W}×{H})")


if __name__ == "__main__":
    sys.exit(main())
