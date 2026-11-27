#!/usr/bin/env python3
"""Resuelve A·x = b con aritmética exacta (fracciones) y muestra cada paso.

Pensado para circuitos: las matrices salen en bloques de texto alineados y las
fracciones se escriben apiladas (numerador, raya, denominador), sin barra
inclinada. Admite números complejos para AC (escribe 3+4j).

Uso básico:
    python3 resolver_sistema.py --A "[[3,-1],[-1,2]]" --b "[10,5]" --nombres "I1,I2"

Opciones:
    --metodo   auto | cramer | gauss | inversa   (auto = el de menos pasos)
    --fmt      apilada (por defecto) | parentesis   -> (12)/(5) en una línea
    --modo     explicado (por defecto) | resultado
    --ascii    usa solo caracteres ASCII (- y |) en lugar de ─ y │
"""
import argparse
import json
import re
import sys

import sympy as sp

ASCII = False
FMT = "apilada"


# ----------------------------------------------------------------- números
def to_sym(x):
    if isinstance(x, sp.Basic):
        return x
    s = str(x).strip().replace("j", "I")
    return sp.nsimplify(sp.sympify(s, rational=True))


class Name(str):
    """Etiqueta de texto (nombre de incógnita) para usar dentro de una matriz."""


def parse_lista(texto):
    """Lee una lista JSON-like; acepta fracciones (2/3) y complejos (3+4j) sin comillas."""
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        s = re.sub(r"(\d(?:\.\d+)?)j", r"\1*I", texto.replace(" ", ""))
        s = re.sub(r"(?<![\w*])j", "I", s)
        data = sp.sympify(s, rational=True)
        return [[x for x in r] if isinstance(r, (list, tuple)) else r for r in data]


def bar():
    return "-" if ASCII else "─"


def inline(x):
    """Texto en una línea para un número (fracciones en forma (n)/(d))."""
    x = to_sym(x)
    if x.is_Rational:
        if x.q == 1:
            return str(x.p)
        sign = "-" if x.p < 0 else ""
        return f"{sign}({abs(x.p)})/({x.q})"
    re, im = sp.re(x), sp.im(x)
    im_abs = abs(im)
    im_txt = "j" if im_abs == 1 else f"{inline(im_abs)}j"
    if re == 0:
        return ("-" if im < 0 else "") + im_txt
    return f"{inline(re)} {'-' if im < 0 else '+'} {im_txt}"


def num_block(x):
    """Bloque de líneas para un número: 1 línea o 3 si es fracción apilada."""
    if isinstance(x, Name):
        return [str(x)]
    x = to_sym(x)
    if x.is_Rational:
        if x.q == 1:
            return [str(x.p)]
        if FMT == "parentesis":
            return [inline(x)]
        n, d = abs(x.p), x.q
        w = max(len(str(n)), len(str(d)))
        lines = [str(n).center(w), bar() * w, str(d).center(w)]
        if x.p < 0:
            lines = ["  " + lines[0], "- " + lines[1], "  " + lines[2]]
        return lines
    return [inline(x)]


# ----------------------------------------------------------------- bloques
def hstack(blocks, gap=0):
    h = max(len(b) for b in blocks)
    padded = []
    for b in blocks:
        w = max((len(l) for l in b), default=0)
        top = (h - len(b)) // 2
        lines = [" " * w] * top + [l.ljust(w) for l in b] + [" " * w] * (h - len(b) - top)
        padded.append(lines)
    return [(" " * gap).join(p[i] for p in padded) for i in range(h)]


def paren(h, side):
    if h == 1 or ASCII:
        col = ["(" if side == "l" else ")"]
        return col if h == 1 else [" "] * (h // 2) + col + [" "] * (h - h // 2 - 1)
    return ["⎛", "⎜", "⎝"] if side == "l" else ["⎞", "⎟", "⎠"]


def num_par(x):
    """Número entre paréntesis si es negativo, fracción o complejo."""
    x = to_sym(x)
    b = num_block(x)
    if x.is_Integer and x >= 0:
        return b
    return hstack([paren(len(b), "l"), b, paren(len(b), "r")])


def expr(*parts):
    """Une texto y números en un bloque. str = texto, otro = número (en paréntesis)."""
    blocks = []
    for p in parts:
        if isinstance(p, str):
            blocks.append([p])
        elif isinstance(p, list):
            blocks.append(p)
        else:
            blocks.append(num_par(p))
    return hstack(blocks)


def expr_plain(*parts):
    """Igual que expr pero los números van sin paréntesis (resultados)."""
    blocks = []
    for p in parts:
        if isinstance(p, str):
            blocks.append([p])
        elif isinstance(p, list):
            blocks.append(p)
        else:
            blocks.append(num_block(p))
    return hstack(blocks)


def show(lines, indent="    "):
    print("\n".join(indent + l.rstrip() for l in lines))


def say(lines):
    """Texto de paso (sin sangría)."""
    show(lines, indent="")


def matrix_block(rows, aug=None, heights_force=None):
    """Matriz (o aumentada) alineada por columnas con bordes."""
    nrows = len(rows)
    ncols = len(rows[0])
    cells = [[num_block(x) for x in r] for r in rows]
    acells = [num_block(aug[i]) for i in range(nrows)] if aug is not None else None
    heights = []
    for i in range(nrows):
        row_cells = cells[i] + ([acells[i]] if acells else [])
        heights.append(3 if any(len(c) == 3 for c in row_cells) else 1)
    if heights_force:
        heights = list(heights_force)
    widths = []
    for j in range(ncols):
        widths.append(max(len(l) for i in range(nrows) for l in cells[i][j]))
    awidth = max(len(l) for i in range(nrows) for l in acells[i]) if acells else 0

    def put(cell, w, h):
        if len(cell) == 1 and h == 3:
            cell = ["", cell[0], ""]
        out = []
        for l in cell:
            pad = w - len(l)
            left = pad // 2
            out.append(" " * left + l + " " * (pad - left))
        return out

    edge = "|" if ASCII else "│"
    out = []
    for i in range(nrows):
        h = heights[i]
        row_lines = [""] * h
        for j in range(ncols):
            c = put(cells[i][j], widths[j], h)
            for k in range(h):
                row_lines[k] += ("  " if j else "") + c[k]
        if acells:
            c = put(acells[i], awidth, h)
            for k in range(h):
                row_lines[k] += "  " + edge + "  " + c[k]
        for k in range(h):
            out.append(f"{edge} {row_lines[k]} {edge}")
        if h == 3 and i < nrows - 1:
            out.append(f"{edge} " + " " * len(row_lines[0]) + f" {edge}")
    return out


def system_block(A, x_names, b):
    """Sistema [A][x] = [b] con las tres partes alineadas fila por fila."""
    n = len(A)
    heights = [
        3 if any(len(num_block(c)) == 3 for c in list(A[i]) + [b[i]]) else 1
        for i in range(n)
    ]
    mA = matrix_block(A, heights_force=heights)
    mx = matrix_block([[Name(v)] for v in x_names], heights_force=heights)
    mb = matrix_block([[v] for v in b], heights_force=heights)
    return hstack([mA, [" "], mx, [" = "], mb])


# -------------------------------------------------------------- determinantes
def det_steps(M, label):
    """Imprime el cálculo del determinante. Devuelve el valor."""
    n = len(M)
    Msym = sp.Matrix(M)
    val = sp.nsimplify(Msym.det(method="berkowitz"))
    if n == 1:
        return val
    if n == 2:
        a, b, c, d = M[0][0], M[0][1], M[1][0], M[1][1]
        show(expr(f"{label} = ", a, "·", d, " − ", b, "·", c))
        p1, p2 = to_sym(a) * to_sym(d), to_sym(b) * to_sym(c)
        show(expr(f"{label} = ", p1, " − ", p2))
        show(expr_plain(f"{label} = ", val))
        return val
    if n == 3:
        m = [[to_sym(x) for x in r] for r in M]
        pos = [(0, 0, 1, 1, 2, 2), (0, 1, 1, 2, 2, 0), (0, 2, 1, 0, 2, 1)]
        neg = [(0, 2, 1, 1, 2, 0), (0, 0, 1, 2, 2, 1), (0, 1, 1, 0, 2, 2)]
        parts = [f"{label} = "]
        terms = []
        for k, t in enumerate(pos + neg):
            r1, c1, r2, c2, r3, c3 = t
            sign = " + " if k < 3 else " − "
            if k == 0:
                sign = ""
            elif k == 3:
                sign = " − "
            a, b, c = m[r1][c1], m[r2][c2], m[r3][c3]
            parts += [sign, a, "·", b, "·", c]
            terms.append((a * b * c) * (1 if k < 3 else -1))
        show(expr(*parts))
        p2 = [f"{label} = "]
        for k, v in enumerate(terms):
            p2 += [v] if k == 0 else [" + ", v]
        show(expr(*p2))
        show(expr_plain(f"{label} = ", val))
        return val
    print(f"    ({label} por expansión de cofactores, matriz {n}×{n})")
    show(expr_plain(f"{label} = ", val))
    return val


# ------------------------------------------------------------------ métodos
def metodo_cramer(A, b, names):
    n = len(A)
    print("Método de Cramer: x_i = det(A_i) / det(A), donde A_i es A con la columna i cambiada por b.\n")
    print("Determinante de A:")
    dA = det_steps(A, "det(A)")
    if dA == 0:
        print("\ndet(A) = 0: el sistema no tiene solución única (revisa el planteamiento).")
        return None
    sol = []
    for i in range(n):
        Ai = [row[:] for row in A]
        for r in range(n):
            Ai[r][i] = b[r]
        print(f"\nMatriz A_{i + 1} (columna {i + 1} cambiada por b):")
        show(matrix_block(Ai))
        dAi = det_steps(Ai, f"det(A_{i + 1})")
        xi = sp.nsimplify(dAi / dA)
        sol.append(xi)
        print("")
        show(hstack([[f"{names[i]} = "], _frac_of(dAi, dA), [" = "], num_block(xi)]))
    return sol


def _frac_of(n, d):
    n, d = to_sym(n), to_sym(d)
    if n.is_Integer and d.is_Integer and FMT == "apilada":
        nn, dd = str(n.p), str(d.p)
        w = max(len(nn), len(dd))
        return [nn.center(w), bar() * w, dd.center(w)]
    if FMT == "parentesis":
        return [f"({inline(n)})/({inline(d)})"]
    return hstack([num_par(n), [" ÷ "], num_par(d)])


def metodo_gauss(A, b, names):
    n = len(A)
    M = [[to_sym(x) for x in A[i]] + [to_sym(b[i])] for i in range(n)]
    print("Método de Gauss-Jordan sobre la matriz aumentada [A | b]. Meta: llevar A a la identidad.\n")
    print("Matriz aumentada inicial:")
    show(matrix_block([r[:n] for r in M], aug=[r[n] for r in M]))

    def cost(x):
        x = to_sym(x)
        return (abs(x) != 1, getattr(x, "q", 1), abs(x) if x.is_real else 0)

    for col in range(n):
        cand = [r for r in range(col, n) if M[r][col] != 0]
        if not cand:
            print("\nColumna sin pivote: el sistema no tiene solución única (revisa el planteamiento).")
            return None
        piv = min(cand, key=lambda r: cost(M[r][col]))
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
            print(f"\nPaso: F{col + 1} ↔ F{piv + 1}  (pivote más cómodo)")
            show(matrix_block([r[:n] for r in M], aug=[r[n] for r in M]))
        p = M[col][col]
        if p != 1:
            M[col] = [sp.nsimplify(x / p) for x in M[col]]
            print("")
            say(expr(f"Paso: F{col + 1} ← F{col + 1} ÷ ", p))
            show(matrix_block([r[:n] for r in M], aug=[r[n] for r in M]))
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [sp.nsimplify(x - f * y) for x, y in zip(M[r], M[col])]
                print("")
                if f.is_real and f < 0:
                    say(expr(f"Paso: F{r + 1} ← F{r + 1} + ", -f, f" · F{col + 1}"))
                else:
                    say(expr(f"Paso: F{r + 1} ← F{r + 1} − ", f, f" · F{col + 1}"))
                show(matrix_block([r_[:n] for r_ in M], aug=[r_[n] for r_ in M]))
    return [M[i][n] for i in range(n)]


def metodo_inversa(A, b, names):
    n = len(A)
    Am = sp.Matrix([[to_sym(x) for x in r] for r in A])
    print("Método de la matriz inversa: x = A⁻¹ · b, con A⁻¹ = adj(A) / det(A).\n")
    print("Determinante de A:")
    dA = det_steps(A, "det(A)")
    if dA == 0:
        print("\ndet(A) = 0: el sistema no tiene solución única.")
        return None
    C = Am.cofactor_matrix()
    print("\nMatriz de cofactores C_ij = (−1)^(i+j) · M_ij:")
    show(matrix_block([[sp.nsimplify(C[i, j]) for j in range(n)] for i in range(n)]))
    adj = C.T
    print("\nAdjunta = transpuesta de la matriz de cofactores:")
    show(matrix_block([[sp.nsimplify(adj[i, j]) for j in range(n)] for i in range(n)]))
    inv = adj / dA
    print("\nA⁻¹ = adjunta ÷ det(A):")
    show(matrix_block([[sp.nsimplify(inv[i, j]) for j in range(n)] for i in range(n)]))
    sol = []
    print("\nx = A⁻¹ · b, fila por fila:")
    for i in range(n):
        parts = [f"{names[i]} = "]
        for j in range(n):
            if j:
                parts.append(" + ")
            parts += [sp.nsimplify(inv[i, j]), "·", to_sym(b[j])]
        show(expr(*parts))
        xi = sp.nsimplify(sum(inv[i, j] * to_sym(b[j]) for j in range(n)))
        sol.append(xi)
        show(expr_plain(f"{names[i]} = ", xi))
    return sol


def elegir_metodo(A):
    n = len(A)
    all_int = all(to_sym(x).is_Integer for r in A for x in r)
    if n == 2:
        return "cramer"
    if n == 3 and all_int:
        return "cramer"
    return "gauss"


# --------------------------------------------------------------- comprobación
def comprobar(A, b, sol, names):
    print("\nComprobación: sustituir la solución en cada ecuación (A·x = b).")
    ok = True
    for i, row in enumerate(A):
        total = sp.nsimplify(sum(to_sym(a) * x for a, x in zip(row, sol)))
        good = sp.simplify(total - to_sym(b[i])) == 0
        ok = ok and good
        parts = [f"Ecuación {i + 1}: lado izquierdo = ", total, " ; b = ", to_sym(b[i]), "  ✓" if good else "  ✗ NO CUMPLE"]
        show(expr_plain(*parts))
    return ok


def main():
    global ASCII, FMT
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--A", required=True, help="matriz de coeficientes en JSON, ej. [[3,-1],[-1,2]]")
    ap.add_argument("--b", required=True, help="vector de términos independientes en JSON")
    ap.add_argument("--nombres", default=None, help="nombres de las incógnitas separados por coma")
    ap.add_argument("--metodo", choices=["auto", "cramer", "gauss", "inversa"], default="auto")
    ap.add_argument("--fmt", choices=["apilada", "parentesis"], default="apilada")
    ap.add_argument("--modo", choices=["explicado", "resultado"], default="explicado")
    ap.add_argument("--ascii", action="store_true")
    a = ap.parse_args()

    ASCII, FMT = a.ascii, a.fmt
    A = parse_lista(a.A)
    b = parse_lista(a.b)
    n = len(A)
    if any(len(r) != n for r in A) or len(b) != n:
        sys.exit("Error: A debe ser cuadrada n×n y b debe tener n elementos.")
    names = a.nombres.split(",") if a.nombres else [f"x{i + 1}" for i in range(n)]
    if len(names) != n:
        sys.exit("Error: la cantidad de nombres no coincide con el tamaño del sistema.")
    names = [s.strip() for s in names]

    metodo = elegir_metodo(A) if a.metodo == "auto" else a.metodo
    if a.metodo == "auto" and a.modo == "explicado":
        print(f"Método matricial elegido: {metodo} (el de menos pasos para este sistema).\n")

    print("Sistema en forma matricial [A][x] = [b]:")
    show(system_block(A, names, b))
    print("")

    if a.modo == "resultado":
        sys_stdout, sys.stdout = sys.stdout, open("/dev/null", "w")
        try:
            sol = {"cramer": metodo_cramer, "gauss": metodo_gauss, "inversa": metodo_inversa}[metodo](A, b, names)
        finally:
            sys.stdout.close()
            sys.stdout = sys_stdout
    else:
        sol = {"cramer": metodo_cramer, "gauss": metodo_gauss, "inversa": metodo_inversa}[metodo](A, b, names)

    if sol is None:
        sys.exit(1)

    print("\nSolución:")
    for nm, v in zip(names, sol):
        show(expr_plain(f"{nm} = ", v))
    ok = comprobar(A, b, sol, names)
    if not ok:
        sys.exit(2)


if __name__ == "__main__":
    main()
