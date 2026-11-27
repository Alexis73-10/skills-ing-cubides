# Skills del Ing. Cubides ⚡

Skills para Claude hechas por el Ing. Cubides (TikTok: @inge_cubides). Una skill le enseña a Claude a hacer una tarea paso a paso, siempre de la misma forma.

## analisis-circuitos

Resuelve circuitos eléctricos y electrónicos a partir de una foto, una captura o una descripción:

- Mejora la imagen y reconstruye el circuito en un dibujo vectorial.
- Te pide confirmar que leyó bien el circuito antes de calcular nada.
- Elige el método con menos ecuaciones (nodos, mallas, supernodo, supermalla, Thévenin, Norton, superposición, transformación de fuentes, serie/paralelo, Δ-Y).
- Lo resuelve paso a paso con matrices y verifica el resultado.
- Te pregunta si quieres la explicación completa o solo el resultado, y en qué formato: en el chat, en PDF, en Word u otro.

Sirve para DC, AC con fasores, transitorios RC/RL/RLC, fuentes dependientes, amplificadores operacionales, diodos y transistores. Todo en español.

## Cómo instalarla

### En Claude Code (lo más fácil)

Pégale a Claude Code este link y dile "instálame esta skill":

```
https://github.com/Alexis73-10/skills-ing-cubides
```

O instálala tú mismo con estos dos comandos dentro de Claude Code:

```
/plugin marketplace add Alexis73-10/skills-ing-cubides
/plugin install circuitos@ing-cubides
```

### En claude.ai o la app de Claude

1. Descarga `analisis-circuitos.zip` de este repositorio (clic en el archivo › botón de descarga).
2. Ve a Personalizar › Habilidades, toca el "+", luego "Crear habilidad" › "Cargar una habilidad".
3. Sube el .zip sin descomprimirlo y deja la skill activada.

Necesitas un plan de Claude con ejecución de código activada (Pro, Max, Team o Enterprise).

## Qué hay en el repositorio

- `plugins/circuitos/skills/analisis-circuitos/`: la skill (SKILL.md, scripts y referencias).
- `analisis-circuitos.zip`: la misma skill empaquetada para subirla a claude.ai.
- `.claude-plugin/marketplace.json`: permite instalarla en Claude Code con `/plugin`.

## Cómo usarla

Sube la foto del ejercicio y escribe algo como "resuélveme este circuito". Claude te muestra el circuito redibujado para que confirmes, te recomienda el método y lo resuelve.

Revisa siempre los resultados: es una herramienta de estudio, no reemplaza entender el método.
