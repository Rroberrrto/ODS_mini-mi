"""Ventana 5 — Mi progreso.

Muestra el mejor puntaje de cada juego + número de veces jugado. Si no
hay progreso, invita al niño a elegir su primer juego. Frases amables,
sin comparar con otros niños.
"""

import pygame
from common import colors as C
from common.widgets import Button, BackButton, draw_card


class ProgressScreen:
    def __init__(self, app):
        self.app = app
        self.font_title = pygame.font.SysFont("Arial", 40, bold=True)
        self.font_card_title = pygame.font.SysFont("Arial", 22, bold=True)
        self.font_card_body = pygame.font.SysFont("Arial", 18)
        self.font_small = pygame.font.SysFont("Arial", 18)

        self.back_btn = BackButton(lambda: app.goto("welcome"))
        self.home_btn = Button(
            (300, 650, 200, 56),
            "Volver al inicio",
            lambda: app.goto("welcome"),
            variant="secondary",
        )
        # Botones para empezar un juego desde el estado vacío
        self.empty_btns = [
            Button((160, 400, 220, 56), "Hojas navegantes",
                   lambda: app.goto("leaves"), variant="secondary"),
            Button((400, 400, 220, 56), "Arma tu casa",
                   lambda: app.goto("house"), variant="secondary"),
            Button((640, 400, 220, 56), "Aprendo palabras",
                   lambda: app.goto("words"), variant="secondary"),
        ]
        self.play_again_btn = Button(
            (524, 650, 200, 56),
            "Jugar otra vez",
            lambda: app.goto("welcome"),
            variant="primary",
        )

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if self.app.storage.has_progress():
            self.home_btn.handle_event(event)
            self.play_again_btn.handle_event(event)
        else:
            for b in self.empty_btns:
                b.handle_event(event)

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill(C.BG)
        self.back_btn.draw(surface)

        title = self.font_title.render("¡Mira lo que descubriste!", True, C.INK)
        surface.blit(title, title.get_rect(center=(512, 80)))

        data = self.app.storage.data

        if not self.app.storage.has_progress():
            msg = self.font_card_title.render(
                "Todavía no has jugado. ¡Escoge tu primera actividad!",
                True, C.INK_DIM,
            )
            surface.blit(msg, msg.get_rect(center=(512, 320)))
            for b in self.empty_btns:
                b.draw(surface)
            return

        # Tarjetas con resultados por juego
        card_w, card_h, gap = 240, 320, 30
        total_w = 3 * card_w + 2 * gap
        start_x = (1024 - total_w) // 2
        y = 180

        games = [
            {"key": "leaves", "name": "Hojas navegantes",
             "stat_fmt": "{best} de 8 al primer intento",
             "best_key": "best_streak"},
            {"key": "house", "name": "Arma tu casa",
             "stat_fmt": "{best} de 3 piezas bien puestas",
             "best_key": "best_pieces"},
            {"key": "words", "name": "Aprendo palabras",
             "stat_fmt": "{best} de 4 objetos relacionados",
             "best_key": "best_correct"},
        ]

        for i, g in enumerate(games):
            card_rect = pygame.Rect(start_x + i * (card_w + gap), y, card_w, card_h)
            draw_card(surface, card_rect)
            name = self.font_card_title.render(g["name"], True, C.INK)
            surface.blit(name, name.get_rect(center=(card_rect.centerx, card_rect.y + 40)))

            gd = data[g["key"]]
            best = gd.get(g["best_key"], 0)
            times = gd.get("times_played", 0)

            # Big number
            big = pygame.font.SysFont("Arial", 72, bold=True).render(
                str(best), True, C.CLAY,
            )
            surface.blit(big, big.get_rect(center=(card_rect.centerx, card_rect.y + 140)))

            stat = self.font_card_body.render(
                g["stat_fmt"].format(best=best), True, C.INK_DIM,
            )
            surface.blit(stat, stat.get_rect(center=(card_rect.centerx, card_rect.y + 210)))

            times_label = self.font_small.render(
                f"Jugado {times} {'vez' if times == 1 else 'veces'}",
                True, C.MUTED,
            )
            surface.blit(times_label, times_label.get_rect(
                center=(card_rect.centerx, card_rect.y + 270),
            ))

        self.home_btn.draw(surface)
        self.play_again_btn.draw(surface)

        amable = self.font_small.render(
            "Cada vez que juegas, entrenas tu cerebro un poquito más.",
            True, C.MUTED,
        )
        surface.blit(amable, amable.get_rect(center=(512, 560)))
