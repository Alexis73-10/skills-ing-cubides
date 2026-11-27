# Dibujo del circuito en SVG con `svg_circuito.py`

Contenido: cómo se usa la librería, la lista de símbolos, reglas de colocación para que el dibujo sea legible y un ejemplo completo. El archivo `scripts/svg_circuito.py` ejecutado solo genera un ejemplo funcional (`demo_circuito.svg`) que sirve de plantilla.

## Uso básico

```python
import sys
sys.path.insert(0, "ruta/a/analisis-circuitos/scripts")
from svg_circuito import Circuito

c = Circuito(640, 320)          # ancho y alto en px
c.resistencia((100, 70), (300, 70), "R1", "2 kΩ")
c.cable((300, 70), (300, 250))
c.guardar("circuito.svg")
```

Las coordenadas van en píxeles, con el origen arriba a la izquierda y y creciendo hacia abajo. Trabaja sobre una rejilla de 20 o 40 px para que los cables salgan rectos. Cada componente de dos terminales se dibuja entre dos puntos p1 y p2 (horizontal, vertical o inclinado) y la librería añade los cables de conexión hasta el cuerpo del componente; la distancia entre p1 y p2 debe ser mayor que el cuerpo (50 px para resistencia e inductor, 34 px para fuentes circulares, 44 para rombos).

## Símbolos

Todos los de dos terminales aceptan `etiqueta`, `valor` y `lado` ("arriba", "abajo", "izq", "der"). Arriba y abajo escriben "R1 = 2 kΩ" en una línea; a los lados escriben nombre y valor en dos líneas, que ocupa menos ancho.

- `resistencia(p1, p2, etiqueta, valor, lado)`
- `capacitor(p1, p2, ...)`
- `inductor(p1, p2, ...)`
- `fuente_barra(p1, p2, positivo="p1" | "p2", ...)` fuente tipo batería: la barra larga es el positivo. Con `signos=True` (por defecto) también escribe + y − junto a las placas. El parámetro `positivo` dice cuál de los dos terminales es el positivo: respétalo tal como se ve en la imagen.
- `fuente_v(p1, p2, positivo=...)` fuente de tensión circular con + y −.
- `fuente_i(p1, p2, ...)` fuente de corriente circular. La flecha interior apunta de p1 hacia p2: ordena p1 y p2 para que la flecha vaya en el sentido de la fuente original.
- `fuente_dep_v(p1, p2, positivo=...)` y `fuente_dep_i(p1, p2, ...)`: rombos. En la etiqueta escribe la relación, por ejemplo etiqueta="Vx dep." y valor="2·Ix".
- `interruptor(p1, p2, ...)`
- `cable(*puntos)` polilínea. Une los puntos con segmentos rectos; usa varios puntos para esquinas.
- `nodo(x, y)` punto grueso donde se unen tres o más cables.
- `tierra(x, y)` símbolo de tierra con el cable entrando por arriba.
- `texto(x, y, s, anchor, tam, negrita)` texto libre.
- `etiqueta_nodo(x, y, s)` nombre de un nodo (A, B, V1, …).
- `flecha(p1, p2, etiqueta, lado)` flecha de corriente de rama o de voltaje, desplazada del cable.
- `corriente_malla(cx, cy, etiqueta, radio, sentido="horario" | "antihorario")` flecha circular de corriente de malla. Pon una en el centro de cada malla.
- `polaridad(x, y, mas, menos, horizontal)` signos + y − para marcar un voltaje pedido.

## Reglas de dibujo para que la comparación visual funcione

1. Mantén la disposición del original: lo que está arriba arriba, lo que está a la izquierda a la izquierda. El usuario compara a ojo.
2. Dibuja cada elemento en la misma posición relativa y con el mismo sentido que en el original: una fuente invertida es el error que más cuesta.
3. En fuentes de barra pon `positivo` según la barra larga del original, no según tu suposición de sentido de corriente.
4. Etiqueta todos los elementos con su valor. Si un valor se confirmó por pregunta, usa el valor confirmado.
5. Coloca un `nodo(x, y)` en cada unión de tres o más cables (nunca en cruces simples sin conexión: en ese caso se dibuja el cruce sin punto).
6. Deja margen: las etiquetas laterales necesitan unos 80 px a cada lado del dibujo.
7. Incluye las corrientes de malla elegidas y el nodo de referencia (tierra) cuando ya estén decididos. Antes de la confirmación visual, solo el circuito tal como se ve y los nombres de los elementos.
8. Revisa el SVG renderizado antes de enviarlo: que no haya etiquetas superpuestas ni cortadas por el borde.

## Convención de colores

Todo en negro sobre fondo blanco para que se vea igual en pantalla, en impresión y en el PNG de comparación. Si se quiere resaltar algo (la variable pedida, la rama a analizar), pasa `color` a `texto` o dibuja con `cable` y luego un segundo trazo; la librería no obliga a nada más.

## Renderizado de verificación

```python
import cairosvg
cairosvg.svg2png(url="circuito.svg", write_to="circuito.png", output_width=1000, background_color="white")
```

Luego mira el PNG con Read para comprobar que no hay solapes. Si `cairosvg` no está instalado: `pip install --break-system-packages cairosvg`.
