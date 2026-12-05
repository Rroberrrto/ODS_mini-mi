"""Ventana 1 — Bienvenida.

Muestra tres tarjetas grandes con los juegos y un botón "Mi progreso".
"""

import pygame
from common import colors as C
from common.widgets import Button


class WelcomeScreen:
    def __init__(self, app):
        self.app = app
        self.font_title = pygame.font.SysFont("Arial", 56, bold=True)
        self.font_sub = pygame.font.SysFont("Arial", 24)
        self.font_card = pygame.font.SysFont("Arial", 26, bold=True)
        self.font_card_sub = pygame.font.SysFont("Arial", 18)

        # Tres tarjetas en fila horizontal
        card_w, card_h, gap = 280, 340, 30
        total_w = 3 * card_w + 2 * gap
        start_x = (1024 - total_w) // 2
        y = 220

        self.cards = [
            {"name": "Hojas navegantes", "desc": "sigue hacia dónde van",
             "screen": "leaves", "rect": pygame.Rect(start_x, y, card_w, card_h),
             "icon": "leaf"},
            {"name": "Arma tu casa", "desc": "acomoda las figuras",
             "screen": "house", "rect": pygame.Rect(start_x + card_w + gap, y, card_w, card_h),
             "icon": "house"},
            {"name": "Aprendo palabras", "desc": "escucha y relaciona",
             "screen": "words", "rect": pygame.Rect(start_x + 2 * (card_w + gap), y, card_w, card_h),
             "icon": "room"},
        ]

        self.progress_btn = Button(
            (400, 620, 224, 60),
            "Mi progreso",
            lambda: app.goto("progress"),
            variant="secondary",
        )
        self._hover_card = None

    def handle_event(self, event):
        self.progress_btn.handle_event(event)
        if event.type == pygame.MOUSEMOTION:
            self._hover_card = None
            for c in self.cards:
                if c["rect"].collidepoint(event.pos):
                    self._hover_card = c["screen"]
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for c in self.cards:
                if c["rect"].collidepoint(event.pos):
                    self.app.goto(c["screen"])

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill(C.BG)

        title = self.font_title.render("¡Hola, explorador!", True, C.INK)
        surface.blit(title, title.get_rect(center=(512, 80)))
        sub = self.font_sub.render("¿Qué quieres jugar?", True, C.INK_DIM)
        surface.blit(sub, sub.get_rect(center=(512, 150)))

        for card in self.cards:
            r = card["rect"]
            hovered = self._hover_card == card["screen"]
            border_color = C.CLAY if hovered else C.LINE_DIM
            pygame.draw.rect(surface, C.WHITE, r, border_radius=20)
            pygame.draw.rect(surface, border_color, r, 3, border_radius=20)

            # Icono
            icon_area = pygame.Rect(r.centerx - 80, r.y + 40, 160, 160)
            self._draw_icon(surface, icon_area, card["icon"])

            # Nombre y descripción
            name = self.font_card.render(card["name"], True, C.INK)
            surface.blit(name, name.get_rect(center=(r.centerx, r.y + 240)))
            desc = self.font_card_sub.render(card["desc"], True, C.MUTED)
            surface.blit(desc, desc.get_rect(center=(r.centerx, r.y + 278)))

        self.progress_btn.draw(surface)

        footer = self.font_card_sub.render("Mini Mí · juego para 4-6 años", True, C.MUTED)
        surface.blit(footer, footer.get_rect(center=(512, 720)))

    def _draw_icon(self, surface, rect, kind):
        if kind == "leaf":
            points = [
                (rect.x + 20,  rect.y + 120),
                (rect.x + 40,  rect.y + 40),
                (rect.x + 110, rect.y + 50),
                (rect.x + 140, rect.y + 110),
                (rect.x + 100, rect.y + 150),
            ]
            pygame.draw.polygon(surface, C.GREEN_PALE, points)
            pygame.draw.polygon(surface, C.GREEN, points, 4)
            pygame.draw.line(surface, C.GREEN,
                             (rect.x + 110, rect.y + 50),
                             (rect.x + 130, rect.y + 30), 4)
        elif kind == "house":
            roof = [(rect.centerx, rect.y + 20),
                    (rect.right - 20, rect.y + 80),
                    (rect.x + 20, rect.y + 80)]
            pygame.draw.polygon(surface, C.RED_PALE, roof)
            pygame.draw.polygon(surface, C.RED, roof, 4)
            body = pygame.Rect(rect.x + 30, rect.y + 80, rect.width - 60, 70)
            pygame.draw.rect(surface, C.SAND, body)
            pygame.draw.rect(surface, C.BROWN, body, 4)
            door = pygame.Rect(rect.centerx - 15, rect.y + 110, 30, 40)
            pygame.draw.rect(surface, C.YELLOW_PALE, door)
            pygame.draw.rect(surface, C.BROWN, door, 3)
        elif kind == "room":
            pygame.draw.rect(surface, C.BLUE_PALE, rect)
            pygame.draw.rect(surface, C.BLUE, rect, 4)
            # mesa simple
            pygame.draw.rect(surface, C.BROWN, pygame.Rect(rect.x + 20, rect.y + 90, 50, 8))
            pygame.draw.rect(surface, C.BROWN, pygame.Rect(rect.x + 22, rect.y + 98, 6, 40))
            pygame.draw.rect(surface, C.BROWN, pygame.Rect(rect.x + 64, rect.y + 98, 6, 40))
            # lámpara
            pygame.draw.polygon(surface, C.YELLOW_PALE,
                                [(rect.x + 110, rect.y + 60),
                                 (rect.x + 130, rect.y + 90),
                                 (rect.x + 90, rect.y + 90)])
            pygame.draw.rect(surface, C.BROWN, pygame.Rect(rect.x + 108, rect.y + 90, 4, 40))
