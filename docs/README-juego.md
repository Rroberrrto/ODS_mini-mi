# Mini Mí

Juego cognitivo activo para niños de 4 a 6 años. Alternativa al contenido pasivo tipo Cocomelon: cada mini-juego entrena una función ejecutiva específica (atención, memoria de trabajo, control inhibitorio) a través de paradigmas clásicos de psicología cognitiva.

Proyecto escolar — Tec de Monterrey campus León.

## Qué entrena cada juego

| Juego | Paradigma | Función cognitiva |
|---|---|---|
| Hojas navegantes | Flanker simplificado con color-coded rules | Control inhibitorio + flexibilidad cognitiva |
| Arma tu casa | Span visuoespacial | Memoria de trabajo visoespacial |
| Aprendo palabras | Aprendizaje incidental con asociación audio-visual | Vocabulario receptivo |

## Cómo correrlo

Requiere Python 3.9 o superior.

```bash
# 1. Clonar el repo
git clone https://github.com/<tu-usuario>/mini-mi.git
cd mini-mi

# 2. (Recomendado) Crear entorno virtual
python -m venv .venv
source .venv/bin/activate      # en macOS/Linux
# .venv\Scripts\activate       # en Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Correr
python main.py
```

La ventana del juego abre en 1024×768. `Esc` siempre vuelve al inicio.

## Estructura del código

```
mini-mi/
├── main.py              # loop principal + enrutador entre pantallas
├── requirements.txt     # pygame
├── common/
│   ├── colors.py        # paleta central (una sola fuente de verdad)
│   ├── storage.py       # persistencia JSON del progreso
│   └── widgets.py       # botón reusable + helpers de dibujo
└── screens/
    ├── welcome.py       # V1 - bienvenida y menú
    ├── leaves.py        # V2 - Hojas navegantes
    ├── house.py         # V3 - Arma tu casa
    ├── words.py         # V4 - Aprendo palabras
    └── progress.py      # V5 - Mi progreso
```

Cada pantalla implementa la misma interfaz mínima: `handle_event`, `update`, `draw`.

## Dónde se guarda el progreso

En `~/.mini_mi/progress.json`. Para borrarlo (lo que sería el botón "Borrar progreso" en un futuro panel de padres), basta con eliminar el archivo.

## Decisiones de diseño

1. **Vanilla pygame, sin frameworks.** El código tiene que ser explicable a un desarrollador junior; cada comportamiento vive en un solo archivo, sin inyección de dependencias ni abstracciones de más.
2. **Sin recompensa variable.** Cero streaks, cero loot boxes, cero animaciones adictivas. El refuerzo es simple ("¡Muy bien!") y consistente. Esto es lo que separa a Mini Mí del contenido tipo TikTok Kids.
3. **Ritmo del niño.** Sin cronómetros, sin presión. La única cuenta es cuántas rondas faltan.
4. **Target táctil grande.** Botones mínimo 56×56 px; la mayoría más grandes.
5. **Sin audio de voz en esta versión.** El MVP original (web) usaba Web Speech API; al portar a Python aceptamos quedarnos sin instrucciones habladas para mantener el stack simple (sin dependencias extra tipo pyttsx3). Los niños de 4-6 años pueden jugar con apoyo de un adulto que les lea las instrucciones la primera vez.

## Limitaciones conocidas del MVP

- Desktop únicamente. Sin versión móvil ni tablet (pygame no está pensado para touch).
- Sin audio ni voz. Las instrucciones son visuales; un adulto lee al niño en la primera partida.
- Hojas navegantes usa 1 hoja, no múltiples con distractores (Flanker completo). Simplificación consciente para el MVP.
- Arma tu casa solo tiene un nivel (3 piezas). Los niveles de 4 y 5 piezas quedan para la siguiente iteración.
- Aprendo palabras tiene 4 objetos fijos (mesa, silla, ventana, lámpara). No hay rotación de vocabulario.
- No hay panel para padres. Esa es la Fase 2.

## Siguientes pasos

- Agregar panel para padres: resumen semanal + opción de borrar progreso desde la app.
- Flanker completo: 3-5 hojas por ronda con distractores.
- Rotación de vocabulario por sesión (escenas: habitación, cocina, parque).
- Audio pregrabado de las instrucciones.
- Empaquetar como ejecutable con PyInstaller para que el profesor no necesite instalar Python.

## Créditos

Proyecto escolar de [tu materia], Tec de Monterrey campus León, Otoño 2026. Equipo: 4 integrantes.
