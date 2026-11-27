---
name: analisis-circuitos
description: Analiza y resuelve circuitos eléctricos y electrónicos a partir de una foto, captura de pantalla o descripción — mejora la imagen, reconstruye el circuito en SVG vectorial, pide confirmación visual, recomienda el método con menos ecuaciones (nodos, mallas, supernodo, supermalla, Thévenin, Norton, superposición, transformación de fuentes, serie/paralelo, Δ-Y) y lo resuelve paso a paso con matrices y verificación. Úsala siempre que el usuario suba o describa un circuito, un ejercicio de libro de circuitos, o pida resolver, analizar, calcular corrientes, voltajes, potencias, equivalentes o respuestas de circuitos DC, AC (fasores), transitorios RC/RL/RLC, con fuentes dependientes, amplificadores operacionales, diodos o transistores, aunque no diga "método" ni "skill", y también cuando mencione Kirchhoff, ley de Ohm, LCK, LVK, divisor de tensión o de corriente.
---

# Análisis de circuitos

Esta skill lleva un circuito desde una imagen (o una descripción) hasta un resultado verificado. El flujo tiene dos puertas de confirmación con el usuario, porque un error al leer un valor o una polaridad arruina todo lo que viene después y no se nota en el resultado final. Por eso el circuito se reconstruye, se dibuja y se confirma visualmente antes de calcular nada.

Idioma: responde en el idioma del usuario (por defecto, español). El formato de la entrega (texto en el chat, PDF, Word, etc.) lo elige el usuario en el paso 3.

## Flujo general

1. Mejorar la imagen
2. Reconstruir el circuito (inventario + preguntas por valores dudosos)
3. Vectorizar en SVG y pedir confirmación visual
4. Elegir el método con menos ecuaciones y confirmar el nodo de referencia
5. Plantear y resolver paso a paso con matrices
6. Verificar
7. Entregar según el modo (explicación completa o solo resultado) y el formato elegidos (chat, PDF, Word u otro)

Si el usuario no trae imagen sino un circuito descrito con palabras o texto, salta al paso 2 y dibuja el SVG igualmente: el dibujo es la forma de acordar qué circuito se va a resolver.

## Paso 1 — Mejorar la imagen

Ejecuta `scripts/mejorar_imagen.py` sobre la imagen. Amplía, aplana la iluminación (típico de fotos de libro), reduce ruido, endereza ligeramente y genera una versión en gris y otra binarizada. Luego mira los resultados con Read y trabaja con la versión que se vea más legible; la binaria ayuda con trazos finos, la gris con valores pequeños.

```
python3 scripts/mejorar_imagen.py entrada.jpg --salida mejorada/
```

La versión binaria es buena para ver trazos y conexiones, pero puede deformar los dígitos pequeños (en pruebas un 12 se convirtió en 32). Los valores numéricos se leen en la versión gris, en la de color o en la imagen original, nunca solo en la binaria; si un dígito no se distingue con claridad en ninguna, se pregunta (paso 2).

Si la imagen trae varios circuitos o texto alrededor (enunciado, incisos), recorta con `--recorte x,y,ancho,alto`. Si en la captura hay un enunciado, léelo: suele decir qué variable se pide (por ejemplo "halle Vo" o "potencia en R3"), y eso decide el método.

## Paso 2 — Reconstruir

Antes de dibujar, escribe para ti un inventario: cada elemento con su tipo, valor y unidad, polaridad o sentido, y los nodos a los que conecta. Incluye:

- Resistencias, capacitores, inductores (y en AC su impedancia luego).
- Fuentes de tensión (tipo barra o tipo círculo) con su polaridad. En la fuente de barra, la barra más larga es el positivo.
- Fuentes de corriente con el sentido de su flecha.
- Fuentes dependientes: tipo (VCVS, VCCS, CCVS, CCCS), variable de control y ganancia.
- Amplificadores operacionales, diodos, transistores, transformadores, interruptores si aparecen.
- La variable que se pide.

**Valores ilegibles o ambiguos: pregunta, no los dejes como dudosos ni los asumas.** Una resistencia leída como 1 kΩ en lugar de 7 kΩ cambia todo el problema. Agrupa todas las dudas en un solo mensaje (con AskUserQuestion si hay opciones claras, o en texto si son valores abiertos), diciendo en cada una dónde está el elemento ("la resistencia vertical del centro") y qué alternativas ves. Lo mismo para polaridades o sentidos que no se distingan, y para unidades omitidas.

No inventes datos faltantes. Si el circuito no tiene suficiente información para resolverse (falta una fuente, un valor, una frecuencia), dilo y pregunta.

## Paso 3 — Vectorizar en SVG y confirmar

Dibuja el circuito con la librería `scripts/svg_circuito.py` (símbolos ya hechos: resistencia, fuente de barra con la barra larga como positivo, fuente de tensión circular, fuente de corriente con flecha, fuentes dependientes en rombo, capacitor, inductor, tierra, cables, nodos, flechas de corriente de malla). Usarla asegura que los símbolos sean consistentes y que la convención de la barra larga se respete. Lee `references/svg-simbolos.md` para la API y un ejemplo completo.

Reglas del dibujo:
- Rotula cada elemento con su nombre y valor (R1 = 4 kΩ) y marca los nodos con puntos donde haya más de dos conexiones.
- Conserva la disposición del original lo mejor posible: el usuario compara a ojo y la semejanza acelera la confirmación.
- Incluye el nombre de la variable pedida y, si ya está decidido, el nodo de referencia.

Genera la comparación lado a lado con el original y envíala:

```
python3 scripts/comparar_visual.py original.jpg circuito.svg --salida comparacion.png
```

Envía `comparacion.png` con SendUserFile (display render) y el `.svg` como entregable aparte (el SVG basta como formato vectorial). Pide confirmación explícita, algo como: "¿El circuito de la derecha es igual al original? Revisa valores, polaridades y sentidos de fuentes." No sigas hasta recibir el sí. Si el usuario corrige algo, corrige el SVG, regenera la comparación y vuelve a pedir confirmación.

En ese mismo mensaje de confirmación haz las preguntas de modo y de formato, **una sola vez por sesión** (si el usuario ya lo dijo antes o ya respondió en esta sesión, no las repitas):

"¿Quieres la explicación completa paso a paso, o solo el resultado?"

"¿En qué formato quieres la solución: aquí en el chat, en PDF, en Word (.docx) u otro?"

Si la herramienta que usas permite preguntas con opciones, úsalas para estas dos preguntas. El usuario puede cambiar de modo o de formato cuando quiera; respeta lo último que haya pedido.

## Paso 4 — Elegir el método

Criterio: el método con menos ecuaciones simultáneas. Las simplificaciones previas (serie/paralelo, Δ-Y, transformación de fuentes, divisores) no cuentan como costo, porque son aritmética directa y no sistemas de ecuaciones. Si hay empate en número de ecuaciones, gana el que produzca números más limpios (coeficientes enteros pequeños, determinante pequeño, resultado sin fracciones feas). Si el usuario indicó un método específico, úsalo sin discutir; a lo sumo una línea diciendo si había uno con menos ecuaciones.

Procedimiento:
1. Aplica mentalmente las simplificaciones gratis (qué se puede reducir sin tocar la variable pedida; ojo: si transformas un elemento, su corriente o voltaje original ya no aparece y hay que recuperarlo después en el circuito original).
2. Cuenta las ecuaciones de cada método candidato siguiendo `references/seleccion-metodo.md` (reglas de conteo para nodos, supernodos, mallas, supermallas, Thévenin/Norton, superposición, fuentes dependientes, AC, op-amps).
3. Si hay empate, arma ambas matrices en borrador y compara la limpieza.
4. Presenta la recomendación en pocas líneas: método elegido, número de ecuaciones de cada candidato y la razón, una línea por candidato.

**Nodo de referencia:** si el usuario no lo indicó o el circuito no lo marca con claridad, sugiérelo (normalmente el nodo con más ramas conectadas, o el negativo de una fuente de tensión, porque así su nodo queda fijo) y pide confirmación antes de plantear. Hazlo en el mismo mensaje de la recomendación del método.

## Paso 5 — Plantear y resolver

Convenciones (detalle y ejemplos en `references/convenciones.md`):

- Sentido convencional de la corriente (el de las cargas positivas).
- Fuentes de tensión: la corriente de malla sale por el borne + y recorre el circuito externo hacia el −. En la fuente de barra, el + es la barra larga.
- Fuentes de corriente: prevalece el sentido de la fuente. La corriente de malla que pasa por ella toma ese sentido.
- Si la malla no tiene fuentes que fijen el sentido: horario.
- Prioridad cuando hay varias: fuente de corriente, luego fuente de tensión, luego horario. Con fuentes de tensión opuestas en una misma malla, toma el sentido de la de mayor valor; con empate, horario.
- Dibuja o describe los sentidos elegidos (puedes añadir las flechas de malla al SVG con `corriente_malla`).

Pasos del desarrollo, sin saltarse ninguno:

1. Variables e incógnitas, con sus sentidos o referencias.
2. Una ecuación por vez (LCK o LVK), primero con símbolos y luego sustituyendo valores.
3. Si hay divisiones (conductancias), escríbelas como fracción y luego multiplica toda la ecuación por el mínimo común múltiplo para obtener coeficientes enteros; muestra esa multiplicación como un paso explícito.
4. Ecuaciones de restricción de supernodos/supermallas y de fuentes dependientes.
5. Orden estándar de las ecuaciones y forma matricial [A][x] = [b], en bloque de texto alineado.
6. Resolución con matrices (ver más abajo).
7. Cálculo de las magnitudes pedidas a partir de las incógnitas (ley de Ohm, potencias), con unidades.

**Resolución del sistema:** usa método matricial, y elige el que dé menos pasos en ese caso: Cramer para 2×2 (y 3×3 con enteros pequeños), Gauss-Jordan cuando hay fracciones o el sistema es de 4×4 o más, matriz inversa solo si el usuario la pide. Si el usuario especifica otro método, ese. Usa `scripts/resolver_sistema.py`: hace la aritmética exacta (fracciones, sin decimales) y escribe cada operación de fila o cada determinante, así que lo que se muestra es lo que realmente se calculó.

```
python3 scripts/resolver_sistema.py --A "[[3,-1],[-1,2]]" --b "[10,5]" --nombres "I1,I2" --metodo auto
```

Copia su salida al desarrollo. Con `--modo resultado` imprime solo la solución y la comprobación. Para circuitos AC pasa los números complejos como `3+4j`; el script los maneja.

**Formato del desarrollo:**
- Fracciones apiladas en bloque de texto (numerador, raya, denominador), nunca con barra inclinada en el texto corrido. El script las genera así por defecto. Si el usuario pide la forma en línea con paréntesis, usa `--fmt parentesis`, que escribe (numerador)/(denominador).
- Matrices y sistemas en bloques de texto alineados por columnas, dentro de bloques de código.
- Unidades coherentes: con kΩ y mA el resultado sale en V y los números quedan limpios; dilo si lo usas.

## Paso 6 — Verificar

Siempre incluye al menos dos comprobaciones independientes del resultado:
- Sustituir la solución en el sistema (el script lo hace: A·x = b).
- Una comprobación física en el circuito: balance de potencias (potencia entregada por las fuentes igual a la absorbida por los elementos), o LCK en un nodo / LVK en una malla que no se haya usado en el planteamiento, o recalcular la variable pedida con otro método corto (divisor, Thévenin).

Si algo no cuadra, no entregues: busca el error (signo, polaridad, valor mal leído) y corrige. Si el desfase apunta a una lectura de la imagen, pregunta al usuario.

## Paso 7 — Entregar según el modo y el formato

Modo explicación completa: todo el desarrollo del paso 5, la verificación del paso 6 y el resumen final con las respuestas.

Modo solo resultado: la recomendación del método (breve), las magnitudes pedidas con unidades y una línea de verificación que diga qué se comprobó. Ofrece el desarrollo si lo quieren.

Cierra con las respuestas finales destacadas y, si aplica, el SVG final.

Formato de la entrega:
- **Chat:** el desarrollo va directamente en la respuesta, con matrices y sistemas en bloques de código.
- **PDF o Word (.docx):** arma un documento con título, el circuito (inserta el SVG convertido a PNG para que se vea en cualquier visor), el método elegido, el desarrollo, la verificación y un recuadro final con las respuestas. Si tienes disponible una skill de PDF o de Word, cárgala y síguela para construir el archivo; si no, genéralo con las librerías que haya (por ejemplo reportlab o python-docx). Entrega el archivo y, en el chat, solo las respuestas finales y una línea que diga qué contiene el documento.
- **Otro formato** (LaTeX, Markdown, imagen, presentación…): hazlo si puedes generarlo; si no, dilo con claridad y ofrece el formato más cercano.

Si el usuario no eligió formato, entrega en el chat y ofrece el documento como siguiente paso.

## Otros tipos de circuito

Para AC en régimen permanente (fasores, impedancias, potencia compleja, resonancia), transitorios (RC, RL, RLC, Laplace), amplificadores operacionales, diodos, BJT/MOSFET, transformadores e inductancia mutua, y trifásicos, lee `references/ac-y-otros.md`. El flujo general no cambia: reconstruir, confirmar, elegir método con menos ecuaciones, resolver con matrices, verificar. Lo que cambia son los modelos y las preguntas que hay que hacer (por ejemplo la frecuencia en AC, el estado de un diodo o la β de un transistor, que no se asumen sin preguntar).

## Archivos de la skill

- `scripts/mejorar_imagen.py`: mejora de imagen (paso 1)
- `scripts/svg_circuito.py`: librería de símbolos SVG (paso 3)
- `scripts/comparar_visual.py`: original contra reconstrucción (paso 3)
- `scripts/resolver_sistema.py`: solución exacta de sistemas lineales con pasos (paso 5)
- `references/seleccion-metodo.md`: conteo de ecuaciones por método (paso 4)
- `references/convenciones.md`: signos, sentidos, formato y ejemplo resuelto completo (paso 5)
- `references/svg-simbolos.md`: API de la librería de dibujo y ejemplo (paso 3)
- `references/ac-y-otros.md`: AC, transitorios, op-amps, semiconductores y más
