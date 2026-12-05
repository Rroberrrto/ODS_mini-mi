"""Mini Mí - Juego cognitivo para niños de 4 a 6 años.

Punto de entrada. Crea la ventana de pygame y despacha eventos entre
las 5 pantallas (bienvenida, hojas, casa, palabras, progreso).

Ejecutar:
    python main.py

Requiere pygame (ver requirements.txt).
"""

import sys
import pygame

from common.storage import Storage
from screens.welcome import WelcomeScreen
from screens.leaves import LeavesScreen
from screens.house import HouseScreen
from screens.words import WordsScreen
from screens.progress import ProgressScreen


WINDOW_SIZE = (1024, 768)
FPS = 60
TITLE = "Mini Mí"


class App:
    """Controlador central. Mantiene la pantalla activa y el estado global."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.surface = pygame.display.set_mode(WINDOW_SIZE)
        self.clock = pygame.time.Clock()
        self.storage = Storage()

        self.screens = {
            "welcome":  WelcomeScreen,
            "leaves":   LeavesScreen,
            "house":    HouseScreen,
            "words":    WordsScreen,
            "progress": ProgressScreen,
        }
        self.current = None
        self.goto("welcome")

    def goto(self, name):
        """Cambia la pantalla activa. Crea una instancia nueva cada vez
        para que cada juego empiece desde cero."""
        if name not in self.screens:
            raise ValueError(f"Pantalla desconocida: {name}")
        self.current = self.screens[name](self)

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                # Esc siempre regresa al inicio (atajo para el adulto que prueba)
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.goto("welcome")
                    continue
                self.current.handle_event(event)

            self.current.update(dt)
            self.current.draw(self.surface)
            pygame.display.flip()


if __name__ == "__main__":
    App().run()
