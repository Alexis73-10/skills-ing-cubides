# AC, transitorios, op-amps, semiconductores y otros

El flujo general es el mismo (reconstruir, confirmar, método con menos ecuaciones, matrices, verificar). Aquí están los modelos y las preguntas propias de cada tipo. Nada de esto se asume sin preguntar al usuario cuando la imagen no lo dice.

Contenido: AC en régimen permanente, transitorios, op-amps, diodos, BJT y MOSFET, inductancia mutua y transformadores, trifásicos, bipuertos.

## AC en régimen permanente (fasores)

Datos necesarios: frecuencia o ω, y si los valores de las fuentes son pico o eficaces (RMS). Si falta alguno, pregunta. No asumas.

- Impedancias: R, jωL para inductor, 1/(jωC) = −j/(ωC) para capacitor. Calcula primero X_L y X_C numéricos y escribe cada impedancia en forma rectangular (a + bj).
- Fuentes como fasores (magnitud y ángulo). Pasa a rectangular para el sistema matricial y regresa a polar al final.
- Los métodos son los mismos de DC con impedancias (o admitancias). El conteo de ecuaciones no cambia, pero la aritmética compleja pesa más: a igualdad de ecuaciones, prefiere el método con menos entradas complejas.
- Para el sistema matricial pasa los números complejos al script como `3+4j`; Cramer o Gauss-Jordan funcionan igual.
- Resultado final: magnitud y ángulo (polar) y, si se pide, la señal en el tiempo con la frecuencia dada.
- Potencia: S = V·I* (complejos, con valores eficaces), P = Re(S), Q = Im(S), fp = cos(θ). Verificación: la suma de las potencias complejas entregadas por las fuentes es igual a la suma de las absorbidas (conservación de potencia compleja), P y Q por separado.
- Resonancia serie/paralelo, Q, ancho de banda: se resuelven con fórmulas directas, 0 ecuaciones.
- Fuentes de distintas frecuencias: superposición obligatoria, un análisis fasorial por frecuencia y suma en el dominio del tiempo.

## Transitorios (RC, RL, RLC)

Preguntar o identificar: cuándo ocurre la conmutación, el estado inicial (condiciones iniciales de capacitores e inductores) y qué variable se pide.

- Primer orden: x(t) = x(∞) + [x(0⁺) − x(∞)]·e^(−t/τ). Con τ = R_th·C o L/R_th, donde R_th es la que ve el elemento almacenador (usa Thévenin, 0 ecuaciones con serie/paralelo).
- Condiciones: v_C y i_L son continuas en la conmutación. Calcula x(0⁻) con el circuito en régimen previo (capacitor = abierto, inductor = corto en DC), luego x(0⁺) con el elemento almacenador sustituido por fuente de valor inicial, y x(∞) con el régimen nuevo.
- Segundo orden: ecuación característica s² + 2αs + ω₀² = 0 (RLC serie: α = R/(2L); paralelo: α = 1/(2RC); ω₀ = 1/√(LC)). Casos: sobreamortiguado (α > ω₀), críticamente amortiguado (α = ω₀), subamortiguado (α < ω₀). Resuelve las constantes con x(0⁺) y dx/dt(0⁺).
- Alternativa en Laplace: modelo del elemento con condiciones iniciales y circuito en s; el sistema matricial con entradas en s se resuelve por Cramer o Gauss-Jordan simbólico (con `sympy`), o se reduce con divisores.
- Verificación: comprobar x(0⁺) y x(∞) en la respuesta final, y que la ecuación diferencial se cumpla.

## Amplificadores operacionales

Preguntar si es ideal (lo normal en ejercicios). Si no, se necesita la ganancia A, R_in, R_out.

- Op-amp ideal con realimentación negativa: corrientes de entrada cero y V+ = V− (cortocircuito virtual).
- Método de nodos casi siempre es el mejor: no se escribe LCK en el nodo de salida del op-amp (su corriente es desconocida y se recupera al final), y la restricción V+ = V− elimina una incógnita por op-amp.
- Configuraciones conocidas (inversor, no inversor, seguidor, sumador, restador, integrador, derivador) tienen fórmula directa, pero muestra la deducción por nodos si se pidió explicación.
- Verifica que la salida no sature (comparar con las tensiones de alimentación si las dan).
- Realimentación positiva (comparador, Schmitt): ya no hay cortocircuito virtual; el estado de salida (±Vsat) se asume y se verifica, como los diodos.

## Diodos

Preguntar el modelo: ideal, con caída constante (0.7 V Si, 0.3 V Ge, y en LED el que den) o con resistencia dinámica. No lo asumas.

- Método de suposición y comprobación: asume cada diodo encendido o apagado, resuelve el circuito lineal resultante y verifica (encendido: corriente > 0; apagado: tensión inversa o menor que la de umbral). Si falla, cambia la suposición. Con N diodos hay hasta 2^N combinaciones; se razona cuáles son posibles para reducirlas.
- Zener: tres estados (directo, apagado, ruptura).
- Cada suposición produce un sistema lineal pequeño que se resuelve con las reglas habituales.

## BJT y MOSFET

Preguntar o localizar en la imagen: β (o h_FE), V_BE(on) (0.7 V típico, preguntar), V_CE(sat), o V_th, k (o K_n), λ para MOSFET.

- Polarización DC: asumir región activa (BJT: I_C = βI_B; MOSFET: saturación, I_D = (k/2)(V_GS − V_th)²), resolver con Thévenin en la base o compuerta para reducir ecuaciones, y verificar la región (V_CE > V_CE(sat); V_DS ≥ V_GS − V_th). Si no se cumple, repetir con la región correcta (saturación del BJT, triodo del MOSFET).
- El MOSFET en saturación da una ecuación cuadrática: resolver y descartar la raíz que contradiga V_GS > V_th.
- Pequeña señal: sustituir fuentes DC por cero (tensión → corto, corriente → abierto), capacitores de acople en corto, modelo híbrido-π o T con g_m = I_C/V_T (V_T ≈ 25 mV) o g_m = k(V_GS − V_th), r_π = β/g_m. Luego es un circuito lineal con fuente dependiente: nodos suele ser el mejor.

## Inductancia mutua y transformadores

Preguntar o leer los puntos de polaridad y el coeficiente de acoplamiento o M.

- Con puntos de polaridad, la tensión mutua suma o resta según si las corrientes entran o salen por los terminales punteados. Un error de signo aquí es el fallo típico: dibuja los puntos en el SVG.
- Método de mallas es el natural: una ecuación por bobina con el término ±jωM·I de la otra.
- Transformador ideal: V₁/V₂ = N₁/N₂ con puntos que fijan el signo, I₁/I₂ = −N₂/N₁ (según sentidos); refleja la impedancia con (N₁/N₂)² para reducir (0 ecuaciones).

## Trifásicos

Preguntar: secuencia (ABC o ACB), conexión de fuente (Y o Δ), conexión de carga, si es equilibrado, y si los valores son de línea o de fase.

- Equilibrado: se analiza una sola fase (equivalente monofásico, conversión Y-Δ de la carga si hace falta) y se deducen las otras por desfase de ±120°. 0 o 1 ecuaciones.
- Desequilibrado: método de nodos con el desplazamiento del neutro (un nodo extra) o mallas, según el menor conteo.
- Potencia total: la suma de las tres fases; en equilibrado S = 3·V_fase·I_fase*.

## Bipuertos y respuestas en frecuencia

- Parámetros Z, Y, h, ABCD: se obtienen con pruebas de circuito abierto o cortocircuito; cada prueba suele ser un divisor (0 ecuaciones) o pequeño sistema.
- Respuesta en frecuencia: función de transferencia H(jω) por divisor de impedancias; polos y ceros; Bode asintótico. Si la imagen es un Bode, pide el dato de entrada.

## Preguntas típicas que hay que hacer (cuando el dato no está claro)

- AC: ¿frecuencia? ¿valores pico o RMS?
- Transitorio: ¿instante de conmutación? ¿condiciones iniciales?
- Op-amp: ¿ideal? ¿tensiones de alimentación?
- Diodo: ¿qué modelo? ¿caída de conducción?
- Transistor: ¿β o V_th y k? ¿V_BE(on)?
- Mutua: ¿puntos de polaridad? ¿M o k?
- Trifásico: ¿secuencia? ¿valores de línea o de fase?
