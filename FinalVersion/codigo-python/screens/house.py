"""Ventana 3 — Arma tu casa.

Fase 1: muestra el modelo (3 piezas en sus posiciones) por 5 segundos.
Fase 2: el modelo desaparece. El niño arrastra 3 piezas desde la bandeja
inferior a las siluetas punteadas. Puede pedir "Ver otra vez" (3 s más).
Al terminar, "Revisar" valida con tolerancia de 40 px. Entrena memoria
de trabajo visoespacial.
"""

import pygame
from common import colors as C
from common.widgets import Button, BackButton


PHASE_OBSERVE = "observe"
PHASE_BUILD = "build"
PHASE_REVIEW = "review"

OBSERVE_SECONDS = 5.0
PEEK_SECONDS = 3.0
TOLERANCE = 40  # px


class HouseScreen:
    def __init__(self, app):
        self.app = app
        self.font_title = pygame.font.SysFont("Arial", 36, bold=True)
        self.font_med = pygame.font.SysFont("Arial", 24, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 18)

        self.back_btn = BackButton(lambda: app.goto("welcome"))

        # Zonas objetivo (donde debe acabar cada pieza).
        # Cada pieza tiene un centro objetivo y un tamaño.
        cx = 512
        self.targets = [
            {"kind": "roof",   "center": (cx, 220), "size": (240, 120)},
            {"kind": "walls",  "center": (cx, 340), "size": (200, 120)},
            {"kind": "door",   "center": (cx, 380), "size": (50,  80)},
        ]
        # Piezas en la bandeja (posiciones iniciales mezcladas)
        tray_y = 580
        self.pieces = [
            {"kind": "walls", "pos": [260, tray_y], "size": (120, 70), "dragging": False, "placed_offset": (0, 0)},
            {"kind": "door",  "pos": [512, tray_y], "size": (40, 60),  "dragging": False, "placed_offset": (0, 0)},
            {"kind": "roof",  "pos": [720, tray_y], "size": (140, 70), "dragging": False, "placed_offset": (0, 0)},
        ]
        self.active_piece = None
        self.drag_offset = (0, 0)

        self.phase = PHASE_OBSERVE
        self.observe_timer = OBSERVE_SECONDS

        self.review_btn = Button(
            (330, 680, 200, 56),
            "Revisar mi casa",
            self._review,
            variant="primary",
        )
        self.peek_btn = Button(
            (560, 680, 180, 56),
            "Ver otra vez",
            self._peek,
            variant="secondary",
        )
        self.finish_btn = Button(
            (412, 580, 200, 70),
            "Volver al inicio",
            lambda: app.goto("welcome"),
            variant="primary",
        )

        self.correct_count = 0

    def _peek(self):
        if self.phase == PHASE_BUILD:
            self.phase = PHASE_OBSERVE
            self.observe_timer = PEEK_SECONDS

    def _review(self):
        if self.phase != PHASE_BUILD:
            return
        # Contar cuántas piezas están cerca de su objetivo
        correct = 0
        for piece in self.pieces:
            target = next(t for t in self.targets if t["kind"] == piece["kind"])
            tx, ty = target["center"]
            px, py = piece["pos"]
            if abs(px - tx) <= TOLERANCE and abs(py - ty) <= TOLERANCE:
                correct += 1
        self.correct_count = correct
        self.app.storage.record_house(correct)
        self.phase = PHASE_REVIEW

    def handle_event(self, event):
        self.back_btn.handle_event(event)

        if self.phase == PHASE_BUILD:
            self.review_btn.handle_event(event)
            self.peek_btn.handle_event(event)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Buscar pieza bajo el cursor (de atrás hacia adelante)
                for piece in reversed(self.pieces):
                    rect = self._piece_rect(piece)
                    if rect.collidepoint(event.pos):
                        self.active_piece = piece
                        piece["dragging"] = True
                        self.drag_offset = (piece["pos"][0] - event.pos[0],
                                            piece["pos"][1] - event.pos[1])
                        break
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self.active_piece:
                    self.active_piece["dragging"] = False
                    self.active_piece = None
            elif event.type == pygame.MOUSEMOTION:
                if self.active_piece:
                    self.active_piece["pos"][0] = event.pos[0] + self.drag_offset[0]
                    self.active_piece["pos"][1] = event.pos[1] + self.drag_offset[1]

        elif self.phase == PHASE_REVIEW:
            self.finish_btn.handle_event(event)

    def update(self, dt):
        if self.phase == PHASE_OBSERVE:
            self.observe_timer -= dt
            if self.observe_timer <= 0:
                self.phase = PHASE_BUILD

    def draw(self, surface):
        surface.fill(C.BG)
        self.back_btn.draw(surface)

        if self.phase == PHASE_OBSERVE:
            self._draw_observe(surface)
        elif self.phase == PHASE_BUILD:
            self._draw_build(surface)
        elif self.phase == PHASE_REVIEW:
            self._draw_review(surface)

    def _draw_observe(self, surface):
        title = self.font_title.render("Observa esta casa", True, C.INK)
        surface.blit(title, title.get_rect(center=(512, 80)))
        sub = self.font_med.render(
            f"Quedan {int(self.observe_timer) + 1} s", True, C.CLAY,
        )
        surface.blit(sub, sub.get_rect(center=(512, 130)))
        # Dibujar casa modelo en sus posiciones objetivo
        for target in self.targets:
            self._draw_piece_at(surface, target["kind"], target["center"], solid=True)

    def _draw_build(self, surface):
        title = self.font_title.render("Ahora tú armas la casa", True, C.INK)
        surface.blit(title, title.get_rect(center=(512, 80)))
        sub = self.font_small.render(
            "Arrastra cada figura a su lugar", True, C.MUTED,
        )
        surface.blit(sub, sub.get_rect(center=(512, 125)))

        # Siluetas punteadas de donde van las piezas
        for target in self.targets:
            self._draw_target_outline(surface, target)

        # Bandeja inferior
        tray_rect = pygame.Rect(130, 540, 764, 90)
        pygame.draw.rect(surface, C.LINE, tray_rect, border_radius=12)
        pygame.draw.rect(surface, C.LINE_DIM, tray_rect, 2, border_radius=12)
        tray_label = self.font_small.render("Piezas", True, C.MUTED)
        surface.blit(tray_label, (tray_rect.x + 12, tray_rect.y + 6))

        # Piezas (las que se están arrastrando dibujar al final)
        for piece in self.pieces:
            if not piece["dragging"]:
                self._draw_piece_at(surface, piece["kind"], piece["pos"], solid=True)
        for piece in self.pieces:
            if piece["dragging"]:
                self._draw_piece_at(surface, piece["kind"], piece["pos"], solid=True, lifted=True)

        self.review_btn.draw(surface)
        self.peek_btn.draw(surface)

    def _draw_review(self, surface):
        title = self.font_title.render(
            f"Pusiste bien {self.correct_count} de 3 piezas",
            True, C.INK,
        )
        surface.blit(title, title.get_rect(center=(512, 80)))
        sub = self.font_small.render(
            "A la izquierda, tu casa. A la derecha, el modelo.", True, C.MUTED,
        )
        surface.blit(sub, sub.get_rect(center=(512, 125)))

        # Lado izquierdo: lo que armó el niño
        left_label = self.font_med.render("Tu casa", True, C.INK_DIM)
        surface.blit(left_label, left_label.get_rect(center=(256, 170)))
        for piece in self.pieces:
            offset = (piece["pos"][0] - 512 + 256,
                      piece["pos"][1] - 340 + 320)
            self._draw_piece_at(surface, piece["kind"], offset, solid=True)

        # Lado derecho: modelo
        right_label = self.font_med.render("Modelo", True, C.INK_DIM)
        surface.blit(right_label, right_label.get_rect(center=(768, 170)))
        for target in self.targets:
            tx, ty = target["center"]
            self._draw_piece_at(surface, target["kind"], (tx - 512 + 768, ty - 340 + 320), solid=True)

        self.finish_btn.draw(surface)

    def _piece_rect(self, piece):
        w, h = piece["size"]
        x, y = piece["pos"]
        return pygame.Rect(x - w // 2, y - h // 2, w, h)

    def _draw_target_outline(self, surface, target):
        """Silueta punteada donde va una pieza."""
        kind = target["kind"]
        cx, cy = target["center"]
        if kind == "roof":
            pts = [(cx - 120, cy + 40), (cx, cy - 40), (cx + 120, cy + 40)]
            for i in range(len(pts)):
                a = pts[i]
                b = pts[(i + 1) % len(pts)]
                self._dashed_line(surface, a, b, C.LINE_DIM, 2, 8)
        elif kind == "walls":
            rect = pygame.Rect(cx - 100, cy - 40, 200, 80)
            self._dashed_rect(surface, rect, C.LINE_DIM, 2, 8)
        elif kind == "door":
            rect = pygame.Rect(cx - 20, cy - 30, 40, 60)
            self._dashed_rect(surface, rect, C.LINE_DIM, 2, 6)

    def _draw_piece_at(self, surface, kind, center, solid=True, lifted=False):
        cx, cy = int(center[0]), int(center[1])
        shadow_offset = 6 if lifted else 0
        if kind == "roof":
            pts = [(cx - 120, cy + 40), (cx, cy - 40), (cx + 120, cy + 40)]
            if lifted:
                shadow = [(p[0], p[1] + shadow_offset) for p in pts]
                pygame.draw.polygon(surface, C.LINE_DIM, shadow)
            pygame.draw.polygon(surface, C.RED_PALE, pts)
            pygame.draw.polygon(surface, C.RED, pts, 4)
        elif kind == "walls":
            rect = pygame.Rect(cx - 100, cy - 40, 200, 80)
            if lifted:
                shadow = rect.copy()
                shadow.y += shadow_offset
                pygame.draw.rect(surface, C.LINE_DIM, shadow, border_radius=4)
            pygame.draw.rect(surface, C.SAND, rect)
            pygame.draw.rect(surface, C.BROWN, rect, 4)
        elif kind == "door":
            rect = pygame.Rect(cx - 20, cy - 30, 40, 60)
            if lifted:
                shadow = rect.copy()
                shadow.y += shadow_offset
                pygame.draw.rect(surface, C.LINE_DIM, shadow, border_radius=2)
            pygame.draw.rect(surface, C.YELLOW_PALE, rect)
            pygame.draw.rect(surface, C.BROWN, rect, 3)

    def _dashed_line(self, surface, start, end, color, width, dash):
        import math
        x1, y1 = start
        x2, y2 = end
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        if length == 0:
            return
        steps = int(length // (dash * 2))
        for i in range(steps + 1):
            t1 = (i * 2 * dash) / length
            t2 = min(((i * 2 + 1) * dash) / length, 1.0)
            if t1 >= 1.0:
                break
            sx = x1 + dx * t1
            sy = y1 + dy * t1
            ex = x1 + dx * t2
            ey = y1 + dy * t2
            pygame.draw.line(surface, color, (sx, sy), (ex, ey), width)

    def _dashed_rect(self, surface, rect, color, width, dash):
        tl = rect.topleft
        tr = rect.topright
        br = rect.bottomright
        bl = rect.bottomleft
        self._dashed_line(surface, tl, tr, color, width, dash)
        self._dashed_line(surface, tr, br, color, width, dash)
        self._dashed_line(surface, br, bl, color, width, dash)
        self._dashed_line(surface, bl, tl, color, width, dash)
