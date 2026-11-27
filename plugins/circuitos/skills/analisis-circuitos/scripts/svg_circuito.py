#!/usr/bin/env python3
"""Librería mínima para dibujar circuitos en SVG con símbolos consistentes.

Convenciones del dibujo:
  - Fuente de barra: la barra LARGA es el positivo, la corta el negativo.
  - Fuente de tensión circular: lleva + y − dentro del círculo.
  - Fuente de corriente: la flecha interior apunta de p1 hacia p2.
  - Fuentes dependientes: rombo.
  - Todos los componentes de dos terminales se dibujan entre dos puntos
    p1 y p2 (pueden estar en cualquier dirección, incluso en vertical).

Ejemplo mínimo:
    from svg_circuito import Circuito
    c = Circuito(500, 300)
    c.cable((60, 60), (60, 120))
    c.fuente_barra((60, 120), (60, 200), positivo="p1", etiqueta="V1", valor="12 V")
    c.guardar("circuito.svg")

Las coordenadas están en píxeles con el origen arriba a la izquierda (y crece hacia abajo).
Usa una rejilla de 20 o 40 px para que los cables queden alineados.
"""
import math


class Circuito:
    def __init__(self, ancho=600, alto=400, tam_fuente=15, color="#111111", grosor=2.2):
        self.w, self.h = ancho, alto
        self.fs = tam_fuente
        self.c = color
        self.g = grosor
        self.el = []

    # ------------------------------------------------------------ utilidades
    def _add(self, s):
        self.el.append(s)

    @staticmethod
    def _geom(p1, p2):
        (x1, y1), (x2, y2) = p1, p2
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dy, dx))
        return (x1 + x2) / 2, (y1 + y2) / 2, L, ang

    @staticmethod
    def _g(mx, my, ang, lx, ly):
        """Punto local (lx, ly) del componente a coordenadas globales."""
        a = math.radians(ang)
        return mx + lx * math.cos(a) - ly * math.sin(a), my + lx * math.sin(a) + ly * math.cos(a)

    def _stroke(self, extra=""):
        return f'stroke="{self.c}" stroke-width="{self.g}" stroke-linecap="round" stroke-linejoin="round" fill="none" {extra}'

    # ------------------------------------------------------------- primitivas
    def cable(self, *puntos):
        pts = " ".join(f"{x},{y}" for x, y in puntos)
        self._add(f'<polyline points="{pts}" {self._stroke()}/>')

    def nodo(self, x, y, r=4.5):
        self._add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{self.c}"/>')

    def texto(self, x, y, s, anchor="middle", tam=None, negrita=False, color=None):
        tam = tam or self.fs
        peso = "bold" if negrita else "normal"
        self._add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans, Arial, sans-serif" '
            f'font-size="{tam}" font-weight="{peso}" text-anchor="{anchor}" '
            f'dominant-baseline="middle" fill="{color or self.c}">{_esc(s)}</text>'
        )

    def tierra(self, x, y):
        """Símbolo de tierra con el cable entrando por arriba en (x, y)."""
        self.cable((x, y), (x, y + 10))
        for i, w in enumerate((26, 17, 8)):
            yy = y + 10 + i * 6
            self.cable((x - w / 2, yy), (x + w / 2, yy))

    def etiqueta_nodo(self, x, y, s, dx=10, dy=-12, anchor="start"):
        self.texto(x + dx, y + dy, s, anchor=anchor, negrita=True)

    # -------------------------------------------------- bipolos (dos terminales)
    def _bipolo(self, p1, p2, cuerpo, local, etiqueta, valor, lado, alto_etiq, extras=None):
        mx, my, L, ang = self._geom(p1, p2)
        half = cuerpo / 2
        leads = ""
        if L > cuerpo:
            leads = (
                f'<line x1="{-L / 2:.1f}" y1="0" x2="{-half:.1f}" y2="0" {self._stroke()}/>'
                f'<line x1="{half:.1f}" y1="0" x2="{L / 2:.1f}" y2="0" {self._stroke()}/>'
            )
        self._add(f'<g transform="translate({mx:.1f},{my:.1f}) rotate({ang:.2f})">{leads}{local}</g>')
        if extras:
            for (lx, ly, txt, tam) in extras:
                gx, gy = self._g(mx, my, ang, lx, ly)
                self.texto(gx, gy, txt, tam=tam, negrita=True)
        if etiqueta or valor:
            horizontal = abs(math.sin(math.radians(ang))) < 0.5
            if lado is None:
                lado = "arriba" if horizontal else "der"
            off = alto_etiq + 10
            if lado in ("arriba", "abajo"):
                txt = f"{etiqueta} = {valor}" if (etiqueta and valor) else (etiqueta or valor)
                self.texto(mx, my - off if lado == "arriba" else my + off, txt)
            else:
                # a los lados va en dos líneas (nombre y valor) para no invadir el dibujo
                anchor = "end" if lado == "izq" else "start"
                x = mx - off if lado == "izq" else mx + off
                if etiqueta and valor:
                    self.texto(x, my - self.fs * 0.6, etiqueta, anchor=anchor, negrita=True)
                    self.texto(x, my + self.fs * 0.7, valor, anchor=anchor)
                else:
                    self.texto(x, my, etiqueta or valor, anchor=anchor)

    def cable_recto(self, p1, p2):
        self.cable(p1, p2)

    def resistencia(self, p1, p2, etiqueta="", valor="", lado=None, cuerpo=50):
        n, amp = 6, 9
        pts = [(-cuerpo / 2, 0)]
        for i in range(n):
            x = -cuerpo / 2 + cuerpo * (i + 0.5) / n
            pts.append((x, amp if i % 2 == 0 else -amp))
        pts.append((cuerpo / 2, 0))
        poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        local = f'<polyline points="{poly}" {self._stroke()}/>'
        self._bipolo(p1, p2, cuerpo, local, etiqueta, valor, lado, amp)

    def capacitor(self, p1, p2, etiqueta="", valor="", lado=None):
        gap, alt = 12, 13
        local = (
            f'<line x1="{-gap / 2}" y1="{-alt}" x2="{-gap / 2}" y2="{alt}" {self._stroke()}/>'
            f'<line x1="{gap / 2}" y1="{-alt}" x2="{gap / 2}" y2="{alt}" {self._stroke()}/>'
        )
        self._bipolo(p1, p2, gap, local, etiqueta, valor, lado, alt)

    def inductor(self, p1, p2, etiqueta="", valor="", lado=None, cuerpo=48):
        r = cuerpo / 8
        d = f"M {-cuerpo / 2} 0 " + " ".join(f"a {r} {r} 0 0 1 {2 * r} 0" for _ in range(4))
        local = f'<path d="{d}" {self._stroke()}/>'
        self._bipolo(p1, p2, cuerpo, local, etiqueta, valor, lado, r + 3)

    def fuente_barra(self, p1, p2, positivo="p2", etiqueta="", valor="", lado=None, signos=True):
        """Fuente de tensión tipo batería: barra larga = positivo.

        positivo: "p1" o "p2" indica cuál terminal es el positivo.
        """
        gap = 12
        s = 1 if positivo == "p2" else -1
        larga = (
            f'<line x1="{s * gap / 2}" y1="-17" x2="{s * gap / 2}" y2="17" {self._stroke()}/>'
        )
        corta = (
            f'<line x1="{-s * gap / 2}" y1="-9" x2="{-s * gap / 2}" y2="9" stroke="{self.c}" '
            f'stroke-width="{self.g + 1.8}" stroke-linecap="round"/>'
        )
        extras = None
        if signos:
            extras = [(s * (gap / 2 + 11), -20, "+", self.fs - 1), (-s * (gap / 2 + 11), -20, "−", self.fs)]
        self._bipolo(p1, p2, gap, larga + corta, etiqueta, valor, lado, 17, extras)

    def _circulo(self, interior, extras):
        r = 17
        return f'<circle cx="0" cy="0" r="{r}" {self._stroke()}/>' + interior

    def fuente_v(self, p1, p2, positivo="p2", etiqueta="", valor="", lado=None):
        """Fuente de tensión circular con + y − dentro."""
        r = 17
        s = 1 if positivo == "p2" else -1
        local = f'<circle cx="0" cy="0" r="{r}" {self._stroke()}/>'
        extras = [(s * 8, 0, "+", self.fs - 2), (-s * 8, 0, "−", self.fs - 2)]
        self._bipolo(p1, p2, 2 * r, local, etiqueta, valor, lado, r, extras)

    def fuente_i(self, p1, p2, etiqueta="", valor="", lado=None):
        """Fuente de corriente; la flecha interior apunta de p1 hacia p2."""
        r = 17
        local = (
            f'<circle cx="0" cy="0" r="{r}" {self._stroke()}/>'
            f'<line x1="-9" y1="0" x2="8" y2="0" {self._stroke()}/>'
            f'<polygon points="11,0 3,-5 3,5" fill="{self.c}"/>'
        )
        self._bipolo(p1, p2, 2 * r, local, etiqueta, valor, lado, r)

    def fuente_dep_v(self, p1, p2, positivo="p2", etiqueta="", valor="", lado=None):
        """Fuente de tensión dependiente (rombo con + y −)."""
        s = 1 if positivo == "p2" else -1
        a = 22
        local = f'<polygon points="{-a},0 0,{-a} {a},0 0,{a}" {self._stroke()}/>'
        extras = [(s * 9, 0, "+", self.fs - 3), (-s * 9, 0, "−", self.fs - 3)]
        self._bipolo(p1, p2, 2 * a, local, etiqueta, valor, lado, a, extras)

    def fuente_dep_i(self, p1, p2, etiqueta="", valor="", lado=None):
        """Fuente de corriente dependiente (rombo con flecha de p1 hacia p2)."""
        a = 22
        local = (
            f'<polygon points="{-a},0 0,{-a} {a},0 0,{a}" {self._stroke()}/>'
            f'<line x1="-10" y1="0" x2="8" y2="0" {self._stroke()}/>'
            f'<polygon points="12,0 4,-5 4,5" fill="{self.c}"/>'
        )
        self._bipolo(p1, p2, 2 * a, local, etiqueta, valor, lado, a)

    def interruptor(self, p1, p2, etiqueta="", valor="", lado=None):
        local = (
            f'<circle cx="-18" cy="0" r="3" fill="{self.c}"/><circle cx="18" cy="0" r="3" fill="{self.c}"/>'
            f'<line x1="-18" y1="0" x2="14" y2="-16" {self._stroke()}/>'
        )
        self._bipolo(p1, p2, 36, local, etiqueta, valor, lado, 16)

    # ---------------------------------------------------------- flechas y mallas
    def flecha(self, p1, p2, etiqueta="", lado="arriba", desplaza=16):
        """Flecha de corriente (o de voltaje) de p1 a p2, desplazada del cable."""
        (x1, y1), (x2, y2) = p1, p2
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        k = -1 if lado in ("arriba", "izq") else 1
        if abs(dx) < abs(dy):
            k = -1 if lado == "izq" else 1
        ox, oy = nx * desplaza * k, ny * desplaza * k
        a, b = (x1 + ox, y1 + oy), (x2 + ox, y2 + oy)
        self._add(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" {self._stroke()}/>')
        ux, uy = dx / L, dy / L
        hx, hy = b
        p_a = (hx - ux * 10 + (-uy) * 5, hy - uy * 10 + ux * 5)
        p_b = (hx - ux * 10 - (-uy) * 5, hy - uy * 10 - ux * 5)
        self._add(f'<polygon points="{hx:.1f},{hy:.1f} {p_a[0]:.1f},{p_a[1]:.1f} {p_b[0]:.1f},{p_b[1]:.1f}" fill="{self.c}"/>')
        if etiqueta:
            mx, my = (a[0] + b[0]) / 2 + ox * 0.9, (a[1] + b[1]) / 2 + oy * 0.9
            self.texto(mx, my, etiqueta, negrita=True)

    def corriente_malla(self, cx, cy, etiqueta="", radio=26, sentido="horario"):
        """Flecha circular de corriente de malla centrada en (cx, cy)."""
        horario = sentido == "horario"
        a0 = math.radians(-60)
        a1 = a0 + math.radians(285 if horario else -285)
        sx, sy = cx + radio * math.cos(a0), cy + radio * math.sin(a0)
        ex, ey = cx + radio * math.cos(a1), cy + radio * math.sin(a1)
        sweep = 1 if horario else 0
        self._add(
            f'<path d="M {sx:.1f} {sy:.1f} A {radio} {radio} 0 1 {sweep} {ex:.1f} {ey:.1f}" {self._stroke()}/>'
        )
        # cabeza de flecha tangente al final del arco
        t = a1 + (math.pi / 2 if horario else -math.pi / 2)
        tx, ty = math.cos(t), math.sin(t)
        px, py = -ty, tx
        tip = (ex + tx * 4, ey + ty * 4)
        b1 = (ex - tx * 7 + px * 6, ey - ty * 7 + py * 6)
        b2 = (ex - tx * 7 - px * 6, ey - ty * 7 - py * 6)
        self._add(f'<polygon points="{tip[0]:.1f},{tip[1]:.1f} {b1[0]:.1f},{b1[1]:.1f} {b2[0]:.1f},{b2[1]:.1f}" fill="{self.c}"/>')
        if etiqueta:
            self.texto(cx, cy, etiqueta, negrita=True)

    def polaridad(self, x, y, mas="+", menos="−", horizontal=True, sep=22):
        """Marca + y − para un voltaje pedido (por ejemplo entre dos nodos)."""
        if horizontal:
            self.texto(x - sep / 2, y, mas, negrita=True)
            self.texto(x + sep / 2, y, menos, negrita=True)
        else:
            self.texto(x, y - sep / 2, mas, negrita=True)
            self.texto(x, y + sep / 2, menos, negrita=True)

    # ------------------------------------------------------------------ salida
    def to_svg(self):
        defs = ""
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}">'
        )
        fondo = f'<rect width="100%" height="100%" fill="#ffffff"/>'
        return head + defs + fondo + "\n" + "\n".join(self.el) + "\n</svg>\n"

    def guardar(self, ruta):
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(self.to_svg())
        return ruta


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


if __name__ == "__main__":
    # Demostración: dos mallas con fuente de barra de 12 V (barra larga = +) y fuente de corriente
    c = Circuito(640, 320)
    xi, xm, xd = 100, 300, 520
    yt, yb = 70, 250
    c.cable((xi, yt), (xi, 120))
    c.fuente_barra((xi, 120), (xi, 200), positivo="p1", etiqueta="V1", valor="12 V", lado="izq")
    c.cable((xi, 200), (xi, yb), (xm, yb))
    c.resistencia((xi, yt), (xm, yt), "R1", "2 kΩ")
    c.resistencia((xm, yt), (xm, yb), "R3", "4 kΩ", lado="der")
    c.cable((xm, yb), (xd, yb))
    c.resistencia((xm, yt), (xd, yt), "R2", "6 kΩ")
    c.fuente_i((xd, yt), (xd, yb), "Is", "2 mA", lado="der")
    c.nodo(xm, yt)
    c.nodo(xm, yb)
    c.tierra(xm, yb)
    c.corriente_malla(200, 160, "I1")
    c.corriente_malla(415, 160, "I2")
    c.guardar("demo_circuito.svg")
    print("demo_circuito.svg generado")
