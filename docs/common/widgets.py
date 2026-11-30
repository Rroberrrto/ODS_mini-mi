"""Widgets reutilizables: botón, badge, back button.

Un botón pensado para niños (target táctil grande, estados claros).
"""

import pygame
from common import colors as C


class Button:
    """Botón rectangular con 3 variantes: primary, secondary, danger.

    - primary:   fondo oscuro, texto claro (acción principal)
    - secondary: fondo blanco con borde (acción alternativa)
    - accent:    fondo clay (destacar)
    """

    MIN_SIZE = 56  # tamaño mínimo recomendado para dedo infantil

    def __init__(self, rect, label, on_click, variant="secondary", font=None):
        self.rect = pygame.Rect(rect)
        # asegurar tamaño mínimo
        if self.rect.width < self.MIN_SIZE:
            self.rect.width = self.MIN_SIZE
        if self.rect.height < self.MIN_SIZE:
            self.rect.height = self.MIN_SIZE
        self.label = label
        self.on_click = on_click
        self.variant = variant
        self.font = font or pygame.font.SysFont("Arial", 22, bold=True)
        self._hover = False

    def handle_event(self, event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self._hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click()
                return True
        return False

    def draw(self, surface):
        if self.variant == "primary":
            bg = C.INK
            fg = C.WHITE
            border = None
        elif self.variant == "accent":
            bg = C.CLAY if not self._hover else C.CLAY_DEEP
            fg = C.WHITE
            border = None
        else:  # secondary
            bg = C.WHITE
            fg = C.INK
            border = C.INK if self._hover else C.LINE_DIM

        pygame.draw.rect(surface, bg, self.rect, border_radius=14)
        if border is not None:
            pygame.draw.rect(surface, border, self.rect, 2, border_radius=14)

        text = self.font.render(self.label, True, fg)
        surface.blit(text, text.get_rect(center=self.rect.center))


class BackButton(Button):
    """Botón pequeño para volver al inicio, esquina superior izquierda."""
    def __init__(self, on_click):
        font = pygame.font.SysFont("Arial", 18, bold=True)
        super().__init__((16, 16, 120, 44), "← Inicio", on_click, "secondary", font)


def draw_pill(surface, rect, text, bg_color, fg_color, font=None):
    """Píldora/etiqueta coloreada para destacar función cognitiva."""
    font = font or pygame.font.SysFont("Arial", 16, bold=True)
    pygame.draw.rect(surface, bg_color, rect, border_radius=rect.height // 2)
    text_surf = font.render(text, True, fg_color)
    surface.blit(text_surf, text_surf.get_rect(center=rect.center))


def draw_card(surface, rect, bg=C.WHITE, border=C.LINE):
    """Tarjeta blanca con borde suave y esquinas redondeadas."""
    pygame.draw.rect(surface, bg, rect, border_radius=20)
    pygame.draw.rect(surface, border, rect, 2, border_radius=20)


def wrapped_text(surface, text, font, color, rect, line_spacing=1.2):
    """Dibuja texto con wrap dentro de un rectángulo. Devuelve altura usada."""
    words = text.split()
    lines = []
    current = ""
    for w in words:
        test = (current + " " + w).strip()
        if font.size(test)[0] <= rect.width:
            current = test
        else:
            if current:
                lines.append(current)
            current = w
    if current:
        lines.append(current)

    line_h = int(font.get_height() * line_spacing)
    for i, line in enumerate(lines):
        surf = font.render(line, True, color)
        surface.blit(surf, (rect.x, rect.y + i * line_h))
    return len(lines) * line_h
