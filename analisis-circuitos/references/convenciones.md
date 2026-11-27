# Convenciones de signos, sentidos y formato

Contenido: sentido de las corrientes, polaridad de fuentes, convención de nodos, convención de mallas (con casos de conflicto), formato de ecuaciones y fracciones, y un ejemplo completo resuelto de punta a punta.

## Corrientes y fuentes

- Se usa siempre el sentido convencional de la corriente: el de las cargas positivas, que sale por el borne positivo de una fuente hacia el circuito externo y regresa por el negativo.
- Fuente de tensión con signos + y −: ese es el polaridad.
- Fuente de tensión tipo barra (símbolo de batería sin signos): la barra más larga es el positivo, la corta es el negativo.
- Fuente de corriente: la flecha de la fuente indica el sentido de la corriente y ese sentido prevalece sobre cualquier otra consideración.
- Resistencia: la caída de tensión es positiva en el extremo por donde entra la corriente (convención pasiva): V = R·I, con la corriente entrando por el + de la caída.

## Nodos

- Elige el nodo de referencia (tierra, V = 0). Si el circuito o el usuario no lo marcan, sugiere uno (normalmente el nodo con más ramas, o el borne negativo de una fuente de tensión) y pide confirmación antes de plantear.
- Los voltajes de nodo se miden respecto a la referencia y se nombran V1, V2, …
- En cada LCK se suponen todas las corrientes saliendo del nodo, así que todos los términos se escriben igual: (V_nodo − V_vecino) / R, y las fuentes de corriente que entran al nodo pasan al lado derecho con el signo que corresponda.
- Una rama con una fuente de tensión en serie con una resistencia aporta (V_nodo − V_fuente_lado_opuesto) / R, donde V_fuente_lado_opuesto es el voltaje del extremo de la fuente que no toca la resistencia, medido respecto a la referencia.
- Supernodo (fuente de tensión ideal entre dos nodos que no son referencia): una sola LCK para el conjunto de los dos nodos y la ecuación de restricción V_a − V_b = Vs, con el signo según la polaridad.

## Mallas

El sentido de cada corriente de malla se decide así, en este orden de prioridad:

1. Si la malla contiene una fuente de corriente que solo pertenece a esa malla: el sentido de la flecha de la fuente (la corriente de malla vale ±Is).
2. Si contiene una o más fuentes de tensión: la corriente sale por el borne positivo de la fuente hacia el circuito externo de la malla. Si hay varias fuentes de tensión que piden sentidos opuestos, se toma el sentido de la fuente de mayor valor. Con empate, horario.
3. Si no hay fuentes en la malla: horario.

Se indica el sentido elegido en el dibujo (con `corriente_malla` en el SVG) o en una línea de texto, para que el usuario lo vea.

Ecuación de cada malla (LVK): suma de caídas en resistencias en el sentido de la corriente de malla = suma de las elevaciones de tensión de las fuentes en ese sentido (una fuente suma si la corriente sale por su +, resta si entra por su +).

Resistencias compartidas entre dos mallas:
- Si las dos corrientes de malla pasan en el mismo sentido por la rama compartida, la caída es R·(Ia + Ib).
- Si pasan en sentidos opuestos, la caída es R·(Ia − Ib).
En cada ecuación, el término compartido toma el signo de la corriente de la otra malla según esto. Con corrientes todas horarias, los términos mutuos son siempre negativos; con sentidos mezclados, algunos son positivos. Cuidado con esto al armar la matriz: es el error más frecuente.

Supermalla (fuente de corriente compartida entre dos mallas): se omite la LVK de la fuente y se escribe una LVK para el lazo exterior que rodea ambas mallas, más la restricción Ia − Ib = ±Is según los sentidos.

## Formato de ecuaciones

- Fracciones apiladas en el bloque de texto (numerador, raya, denominador) y nunca con barra inclinada en texto corrido. `resolver_sistema.py` ya las escribe así. Si el usuario prefiere la forma en una línea con paréntesis, usa `--fmt parentesis`: (12)/(5).
- Las ecuaciones con fracciones se escriben en un bloque de código para que se alineen. Ejemplo (LCK con conductancias):

```
V − 12     V     V − 6
────── +  ─── +  ───── = 0
  2         4      6
```

- Después se multiplica toda la ecuación por el mínimo común múltiplo de los denominadores (aquí 12) como un paso aparte, para que los coeficientes queden enteros:

```
12 · (V − 12)/2 + 12 · V/4 + 12 · (V − 6)/6 = 0
```

Aquí 12·(V−12)/2 se escribe como 6·(V − 12) en el siguiente renglón, y así sucesivamente, mostrando cada simplificación.
- Matrices y sistemas en bloques alineados por columnas (el script genera el formato).
- Unidades: con kΩ y mA el resultado sale en V y mW; dilo para que se vea por qué los números son tan limpios.

## Ejemplo completo

Circuito: dos fuentes de tensión, tres resistencias.
- Rama izquierda: V1 = 12 V en serie con R1 = 2 kΩ, borne positivo de V1 hacia el nodo superior.
- Rama central: R3 = 4 kΩ.
- Rama derecha: R2 = 6 kΩ en serie con V2 = 6 V, borne positivo de V2 hacia el nodo superior.
- Se pide la corriente por R3 (hacia abajo) y su voltaje.

### Elección del método

Tres ramas entre dos nodos esenciales, sin fuentes de corriente ideales ni fuentes de tensión ideales entre nodos distintos de la referencia.
- Nodos: 2 − 1 = 1 ecuación.
- Mallas: 3 − 2 + 1 = 2 ecuaciones.
- Se recomienda nodos (1 ecuación contra 2). Se sugiere el nodo inferior como referencia (V = 0): une las tres ramas y el borne negativo de ambas fuentes. Se pide confirmación del nodo de referencia.

### Planteamiento por nodos

Incógnita: V, voltaje del nodo superior respecto a la referencia. LCK con todas las corrientes saliendo del nodo:

```
V − 12     V     V − 6
────── +  ─── +  ───── = 0
  2         4      6
```

Multiplicar por 12:

```
6·(V − 12) + 3·V + 2·(V − 6) = 0
6V − 72 + 3V + 2V − 12 = 0
11V = 84
```

Forma matricial: [11][V] = [84]. Solución: V = 84/11 V, en bloque apilado:

```
     84
V = ────  V
     11
```

Corriente por R3 hacia abajo: I3 = V/4 = 21/11 mA. Voltaje en R3 = V = 84/11 V.

### Verificación (dos comprobaciones)

1. LCK con los valores (corrientes saliendo del nodo): rama izquierda (V − 12)/2 = −24/11 mA (es decir, 24/11 mA entran al nodo desde V1); rama central V/4 = 21/11 mA; rama derecha (V − 6)/6 = 3/11 mA. Suma: −24/11 + 21/11 + 3/11 = 0. ✓
2. Balance de potencias: entregada por V1 = 12·24/11 = 288/11 mW; V2 entrega 6·(−3/11) = −18/11 mW (absorbe). Total entregado = 270/11 mW. Absorbida: R1 = 2·(24/11)² = 1152/121, R2 = 6·(3/11)² = 54/121, R3 = 4·(21/11)² = 1764/121; suma = 2970/121 = 270/11 mW. ✓

### Mismo circuito por mallas (si el usuario lo exige)

Sentidos: V1 tiene su + arriba, así que I1 sale por arriba y recorre su malla en sentido horario. V2 tiene su + arriba, así que I2 sale por arriba hacia la izquierda: sentido antihorario. Las dos corrientes bajan por R3, así que en R3 se suman: R3·(I1 + I2).

```
Malla 1:  12 = 2·I1 + 4·(I1 + I2)   →   6·I1 + 4·I2 = 12
Malla 2:   6 = 6·I2 + 4·(I1 + I2)   →   4·I1 + 10·I2 = 6
```

```
│ 6   4  │ │ I1 │   │ 12 │
│ 4   10 │ │ I2 │ = │ 6  │
```

Cramer (2×2): det(A) = 6·10 − 4·4 = 44; I1 = 96/44 = 24/11 mA; I2 = −12/44 = −3/11 mA. El signo negativo de I2 indica que la corriente real de esa malla va en sentido horario, es decir, la fuente V2 está absorbiendo potencia (carga), como confirma el balance de potencias. La corriente por R3 es I1 + I2 = 21/11 mA, igual que por nodos.

Correr `python3 scripts/resolver_sistema.py --A "[[6,4],[4,10]]" --b "[12,6]" --nombres "I1,I2"` produce los pasos de Cramer exactos.
