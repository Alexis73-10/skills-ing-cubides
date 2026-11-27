# Selección del método: conteo de ecuaciones

Objetivo: el método con menos ecuaciones simultáneas. Las simplificaciones previas no cuestan nada. Si hay empate, números más limpios. Si el usuario fijó el método, se usa ese.

Contenido: definiciones, reglas de conteo, simplificaciones gratis, cuándo conviene cada método, desempate, ejemplo.

## Definiciones

- b: número de ramas (elementos entre nodos, tras agrupar elementos en serie en una sola rama).
- n: número de nodos esenciales (donde se unen tres o más ramas), después de simplificar.
- Mallas independientes (circuitos planos): m = b − n + 1.
- Fuente ideal de tensión: sin resistencia en serie. Fuente ideal de corriente: sin resistencia en paralelo.

Cuenta siempre sobre el circuito ya simplificado con las reducciones gratis, pero conservando los elementos cuya corriente o voltaje se pide (o sabiendo cómo recuperarlos).

## Reglas de conteo

Método de nodos (voltajes de nodo):
- Ecuaciones = n − 1 − (fuentes de tensión ideales).
- Una fuente de tensión ideal conectada al nodo de referencia fija el voltaje de ese nodo: una incógnita menos.
- Una fuente de tensión ideal entre dos nodos que no son referencia forma un supernodo: las dos incógnitas quedan ligadas por una ecuación de restricción (V1 − V2 = Vs) y se escribe una sola LCK para el supernodo. Neto: una ecuación menos que con fuente real.
- Las fuentes de corriente no cambian el conteo; solo entran en el lado derecho.
- Ventaja: todas las resistencias entran como conductancias y el sistema es simétrico. Es el mejor cuando se pide un voltaje, o cuando hay muchas mallas y pocos nodos.

Método de mallas (corrientes de malla), solo circuitos planos:
- Ecuaciones = m − (fuentes de corriente ideales).
- Una fuente de corriente ideal en una rama que pertenece a una sola malla fija la corriente de esa malla: una incógnita menos.
- Una fuente de corriente ideal compartida por dos mallas forma una supermalla: se omite la LVK del lazo exterior que la contiene y se agrega la ecuación de restricción (Ia − Ib = Is). Neto: una ecuación menos.
- Ventaja: es el mejor cuando se pide una corriente, o cuando hay muchos nodos y pocas mallas, o muchas fuentes de corriente.

Fuentes dependientes:
- Si la variable de control ya es una incógnita o se expresa con una sola incógnita (por ejemplo un voltaje de nodo, o una corriente de malla en una rama no compartida), no agrega ecuaciones: solo cambia coeficientes.
- Si la variable de control es una corriente de rama que no es directamente una incógnita (en nodos) o un voltaje de resistencia (en mallas) hay que escribir una ecuación auxiliar que la exprese: cuenta +0 si se sustituye directo en una sola expresión, +1 si requiere una ecuación aparte con otras incógnitas.
- Una fuente dependiente de tensión entre nodos que no son referencia genera supernodo; una dependiente de corriente en una rama compartida entre mallas genera supermalla, igual que las independientes.

Thévenin / Norton:
- Se cuenta el costo de obtener Vth (o In) con circuito abierto (o cortocircuito) más Rth. Rth por serie/paralelo y Δ-Y cuesta 0; con fuentes dependientes hay que usar una fuente de prueba, que cuesta lo que cueste ese circuito (a veces 1 o 2 ecuaciones) más la relación Vprueba/Iprueba.
- Más el paso final, que suele ser un divisor o una sola ecuación de lazo (1).
- Conviene cuando solo se pide una variable en un elemento y el resto del circuito se reduce con facilidad, o cuando la carga varía y se quieren varios casos, o cuando se pide máxima transferencia de potencia.

Superposición:
- Costo = suma de las ecuaciones de cada subcircuito (uno por fuente independiente; las fuentes dependientes se dejan siempre). Rara vez gana: sirve cuando cada subcircuito es serie/paralelo puro o un divisor (costo ~0 cada uno) y hay pocas fuentes. En AC con fuentes de distinta frecuencia es obligatoria.

Divisor de tensión / divisor de corriente / reducción serie-paralelo total:
- Si el circuito se reduce a un lazo o a un par de nodos, son 0 o 1 ecuaciones. Siempre revisa esta posibilidad primero.

Transformación de fuentes:
- Gratis. Úsala para que una fuente de tensión con resistencia en serie pase a corriente con resistencia en paralelo (o al revés) y así quitar nodos o mallas. Cuidado: la corriente y el voltaje del elemento que se transformó ya no son los del original. Si se pide alguna de esas, se recupera al final regresando al circuito original con el voltaje o la corriente ya conocidos del resto.
- Una fuente ideal de tensión en paralelo con una resistencia (o una fuente de corriente en serie con una resistencia) hace que esa resistencia no afecte al resto: se puede quitar para el cálculo, pero se recuerda al recuperar su corriente.

Triángulo-estrella (Δ-Y): gratis, puede eliminar un nodo o una malla. Mismo cuidado de recuperación de variables internas.

## Método de resolución del sistema matricial

Entre los métodos matriciales, el que dé menos pasos:
- 2×2: Cramer.
- 3×3 con enteros pequeños: Cramer; con fracciones o coeficientes grandes: Gauss-Jordan.
- 4×4 o más: Gauss-Jordan.
- Matriz inversa: solo si el usuario la pide o si se resuelve el mismo A con varios b.

## Desempate: números más limpios

Si dos métodos tienen igual número de ecuaciones:
1. Compara las matrices en borrador: menos entradas que sean fracciones, entradas enteras más pequeñas, más ceros.
2. Compara el determinante: un determinante pequeño y entero produce un resultado limpio.
3. Prefiere el método en el que la variable pedida sea directamente una incógnita (voltaje de nodo para voltajes, corriente de malla para corrientes).
4. Prefiere el que no requiera ecuaciones de restricción.

## Orden de revisión recomendado

1. ¿Se reduce todo a un lazo, a un par de nodos o a un divisor? Entonces 0 o 1 ecuaciones.
2. ¿Se pide un solo elemento y el resto se simplifica? Considera Thévenin/Norton.
3. Cuenta nodos (n − 1 − fuentes de tensión) y mallas (m − fuentes de corriente) y compara.
4. Aplica el desempate.

## Ejemplo de redacción de la recomendación

Circuito con 4 nodos esenciales, 3 mallas, una fuente de corriente de 2 mA en una rama exterior y una fuente de tensión de 12 V conectada a tierra.

- Nodos: 4 − 1 − 1 = 2 ecuaciones.
- Mallas: 3 − 1 = 2 ecuaciones (la fuente de corriente fija una corriente de malla).
- Empate. Se comparan las matrices en borrador: nodos da coeficientes enteros tras multiplicar por el mínimo común múltiplo; mallas da una fracción. Se recomienda nodos, y el voltaje pedido es directamente una incógnita.

Presenta algo equivalente, breve y en líneas.
