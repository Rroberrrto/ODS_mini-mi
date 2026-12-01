# Mini Mí — versión web

Juego web para niños de **4 a 6 años** con tres mini-juegos cortos que ejercitan funciones ejecutivas. Es un MVP escolar: una alternativa *activa* al contenido pasivo de video, donde el niño decide, recuerda y responde en lugar de solo mirar.

**Jugar en línea:** https://rroberrrto.github.io/ODS_mini-mi/

> Esta carpeta es un build adicional en HTML/CSS/JS, pensado para jugarse desde cualquier navegador sin instalar nada. La entrega oficial del curso (Python puro, requisito del primer semestre) vive en [`/docs`](../docs), junto con la documentación y los diseños originales del proyecto.

## Actividades

| Actividad | Qué hace el niño | Función cognitiva |
|---|---|---|
| **Hojas navegantes** | Dice hacia dónde apunta o vuela la hoja grande, ignorando las hojas chicas de los lados. La regla cambia según el color. | Control inhibitorio y flexibilidad cognitiva (inspirado en la tarea Flanker) |
| **Arma tu casa** | Mira una casa modelo unos segundos y la reconstruye de memoria con piezas. | Memoria de trabajo visoespacial |
| **Aprendo palabras** | Explora un cuarto, escucha el nombre de 4 objetos y luego los identifica. | Atención, vocabulario y memoria verbal |

Hay además una pantalla de bienvenida y una de **Mi progreso** (5 pantallas en total).

## Cómo correrlo localmente

Abre `index.html` en Chrome o Firefox. No hay nada que instalar ni compilar.

## Decisiones de diseño

- **JavaScript sin frameworks.** Son 5 pantallas; un framework añadiría instalación, compilación y código que no podríamos explicar línea por línea. Aquí todo el código que corre está en esta carpeta.
- **Scripts clásicos, sin módulos.** Los módulos ES no cargan al abrir un archivo con doble clic (`file://`); con `<script>` normales el juego funciona sin servidor.
- **Web Speech API para la voz.** Los niños de esta edad aún no leen, así que toda instrucción se narra. La voz del navegador evita grabar y distribuir archivos de audio. Si el navegador no la soporta, el juego sigue siendo jugable en silencio.
- **localStorage para el progreso.** No hay cuentas, servidor ni datos que salgan del dispositivo. Tampoco hay cookies, analítica ni rastreo.
- **Sin recompensa variable.** Plataformas como Cocomelon o TikTok retienen con estímulos rápidos y premios impredecibles. Aquí el refuerzo es siempre el mismo ("¡Muy bien!"), no hay cronómetro, rachas, monedas ni autoplay: el juego termina y lo dice.
- **Errores sin castigo.** Un error muestra una pista y deja reintentar. El progreso nunca usa porcentajes ni compara con otros niños.
- **SVG dibujado en el código.** Sin imágenes externas: no hay nada que descargar y cada dibujo se puede leer y modificar.

## Estructura de archivos

```
mini-mi-web/
├── index.html           Página única: barra superior y contenedor donde se dibuja cada pantalla
├── css/styles.css       Paleta, botones y estilos de cada ventana
└── js/
    ├── app.js           Enrutador por hash, estado en localStorage, voz y utilidades compartidas
    ├── v1-bienvenida.js Menú principal
    ├── v2-hojas.js      Juego Hojas navegantes
    ├── v3-casa.js       Juego Arma tu casa (arrastrar o tocar-y-colocar)
    ├── v4-palabras.js   Juego Aprendo palabras
    └── v5-progreso.js   Pantalla Mi progreso
```

### Cómo se conectan las piezas

1. `app.js` crea un objeto global `MiniMi`.
2. Cada archivo `vN-*.js` llama a `MiniMi.registrar('nombre', funcion)`; esa función dibuja su pantalla dentro de `<main id="app">`.
3. El enrutador lee el hash de la URL (`#bienvenida`, `#hojas`, `#casa`, `#palabras`, `#progreso`) y llama a la función correspondiente. Cualquier botón con `data-ir="nombre"` navega a esa pantalla.

### Qué se guarda

Una sola clave de `localStorage`, `miniMi.v1`:

```json
{
  "sonido": true,
  "ultimoJuego": "hojas",
  "juegos": {
    "hojas":    { "mejor": 6, "veces": 2 },
    "casa":     { "mejor": 4, "veces": 1 },
    "palabras": { "mejor": 4, "veces": 3 }
  }
}
```

`mejor` es el resultado de la mejor sesión y `veces` las sesiones terminadas. Si el dato está corrupto, el juego empieza de cero sin fallar.

## Despliegue

Un workflow de GitHub Actions (`.github/workflows/pages.yml`) publica esta carpeta en GitHub Pages cada vez que cambia algo dentro de `mini-mi-web/` en `main`. No usa la carpeta `/docs` como origen de Pages porque esa carpeta ya es la entrega del curso en Python.

## Limitaciones conocidas del MVP

- **Sin reconocimiento de voz.** En "Aprendo palabras" el niño dice la palabra y toca "Ya la dije"; el juego no verifica que la haya dicho.
- **La voz depende del dispositivo.** La calidad cambia entre navegadores, algunos necesitan conexión para sintetizar y si no hay voz en español instalada puede sonar con acento extraño o no sonar.
- **"Arma tu casa" no se puede jugar solo con teclado**, y una sesión solo se guarda si se terminan las tres casas.
- **El resultado de la casa** cuenta las piezas correctas en la primera revisión de la tercera casa, no en las tres.
- **Contenido fijo:** una sola casa, 4 palabras y dificultad que no se adapta al niño.
- **Probado en Chromium** (escritorio y ancho de teléfono emulado). No se ha probado con niños ni en teléfonos reales, Safari o Firefox.
- **No es un instrumento validado.** Las actividades se inspiran en tareas de psicología cognitiva, pero no hay evidencia de que este juego mejore esas funciones.

## Siguientes pasos

- Controles para padres (límite de tiempo, reiniciar progreso).
- Más niveles y contenido: más casas, más cuartos y palabras.
- Soporte sin conexión con audio pregrabado en lugar de voz sintetizada.
- Pruebas con niños reales y ajuste de dificultad según lo observado.

## Créditos

Proyecto escolar — ODS 4 (Educación de Calidad), Tecnológico de Monterrey campus León.

- Roberto García Pérez (A00575708) — Product Owner / Datos
- Valentina Muñoz Castro (A00574011) — Tech Lead
- Patricio Castro Ramírez (A00575657) — Desarrollador UI
- Stephanie Azorín Cota (A00575555) — QA / Pruebas
