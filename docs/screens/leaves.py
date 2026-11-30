"""Ventana 2 — Hojas navegantes.

Paradigma Flanker simplificado. Cada ronda muestra una hoja con una
dirección (apunta izq/der) y un movimiento (vuela izq/der) que pueden
coincidir o entrar en conflicto. El color codifica la regla:

- VERDE  → responder hacia dónde APUNTA
- AMARILLO → responder hacia dónde VUELA

Entrena control inhibitorio (cuando punta y vuelo van en sentidos
opuestos) y flexibilidad cognitiva (cuando la regla cambia de ronda a
ronda). 8 rondas por sesión.
"""

import pygame
import random
from common import colors as C
from common.widgets import Button, BackButton, draw_pill


ROUNDS = 8
STATE_PLAYING = "playing"
STATE_CORRECT = "correct"
STATE_WRONG = "wrong"
STATE_DONE = "done"


class LeavesScreen:
    def __init__(self, app):
        self.app = app
        self.font_title = pygame.font.SysFont("Arial", 36, bold=True)
        self.font_big = pygame.font.SysFont("Arial", 48, bold=True)
        self.font_med = pygame.font.SysFont("Arial", 24, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 18)

        self.back_btn = BackButton(lambda: app.goto("welcome"))

        # Rondas pre-generadas al entrar: alterna reglas, mezcla congruencia
        self.rounds_data = self._generate_rounds()
        self.round_idx = 0
        self.correct_first_try = 0
        self.first_try_this_round = True
        self.state = STATE_PLAYING
        self.feedback_timer = 0.0

        # Botones de respuesta - tamaño generoso para dedos de niño
        btn_y = 560
        btn_size = 90
        self.left_btn = Button(
            (380, btn_y, btn_size, btn_size),
            "←",
            lambda: self._answer("left"),
            variant="secondary",
            font=pygame.font.SysFont("Arial", 48, bold=True),
        )
        self.right_btn = Button(
            (554, btn_y, btn_size, btn_size),
            "→",
            lambda: self._answer("right"),
            variant="secondary",
            font=pygame.font.SysFont("Arial", 48, bold=True),
        )

        # Botón de fin de juego
        self.finish_btn = Button(
            (412, 480, 200, 70),
            "Volver al inicio",
            lambda: self._finish_and_exit(),
            variant="primary",
        )

    def _generate_rounds(self):
        """Genera 8 rondas: alterna rule verde/amarillo, mezcla congruencia."""
        rounds = []
        for i in range(ROUNDS):
            rule = "point" if i % 2 == 0 else "fly"
            point_dir = random.choice(["left", "right"])
            # ~50% congruente, ~50% incongruente (más carga en inhibición)
            if random.random() < 0.5:
                fly_dir = point_dir
            else:
                fly_dir = "left" if point_dir == "right" else "right"
            rounds.append({"rule": rule, "point": point_dir, "fly": fly_dir})
        return rounds

    def _current(self):
        return self.rounds_data[self.round_idx]

    def _correct_answer(self):
        r = self._current()
        return r["point"] if r["rule"] == "point" else r["fly"]

    def _answer(self, direction):
        if self.state != STATE_PLAYING:
            return
        if direction == self._correct_answer():
            if self.first_try_this_round:
                self.correct_first_try += 1
            self.state = STATE_CORRECT
            self.feedback_timer = 0.8
        else:
            self.first_try_this_round = False
            self.state = STATE_WRONG
            self.feedback_timer = 1.2

    def _next_round(self):
        self.round_idx += 1
        if self.round_idx >= ROUNDS:
            # Guardar y mostrar pantalla de fin
            self.app.storage.record_leaves(self.correct_first_try)
            self.state = STATE_DONE
        else:
            self.first_try_this_round = True
            self.state = STATE_PLAYING

    def _finish_and_exit(self):
        self.app.goto("welcome")

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if self.state == STATE_PLAYING:
            self.left_btn.handle_event(event)
            self.right_btn.handle_event(event)
        elif self.state == STATE_DONE:
            self.finish_btn.handle_event(event)

    def update(self, dt):
        if self.state in (STATE_CORRECT, STATE_WRONG):
            self.feedback_timer -= dt
            if self.feedback_timer <= 0:
                if self.state == STATE_CORRECT:
                    self._next_round()
                else:
                    # Volver a jugar la misma ronda con pista
                    self.state = STATE_PLAYING

    def draw(self, surface):
        surface.fill(C.BG)
        self.back_btn.draw(surface)

        if self.state == STATE_DONE:
            self._draw_done(surface)
            return

        r = self._current()
        rule_is_point = r["rule"] == "point"
        leaf_color = C.GREEN_PALE if rule_is_point else C.YELLOW_PALE
        leaf_border = C.GREEN if rule_is_point else C.YELLOW

        # Banner de pregunta
        banner = pygame.Rect(200, 90, 624, 80)
        pygame.draw.rect(surface, C.WHITE, banner, border_radius=16)
        pygame.draw.rect(surface, leaf_border, banner, 3, border_radius=16)
        question = "¿Hacia dónde apuntan?" if rule_is_point else "¿Hacia dónde vuelan?"
        q = self.font_title.render(question, True, C.INK)
        surface.blit(q, q.get_rect(center=banner.center))

        # Contador de rondas
        count = self.font_med.render(
            f"Ronda {self.round_idx + 1} de {ROUNDS}", True, C.MUTED
        )
        surface.blit(count, count.get_rect(center=(512, 200)))

        # Zona de la hoja
        leaf_center = (512, 360)
        self._draw_leaf(surface, leaf_center, r["point"], r["fly"], leaf_color, leaf_border)

        # Feedback
        if self.state == STATE_CORRECT:
            msg = self.font_big.render("¡Muy bien!", True, C.GREEN)
            surface.blit(msg, msg.get_rect(center=(512, 470)))
        elif self.state == STATE_WRONG:
            msg = self.font_big.render("Casi. Mira otra vez.", True, C.CLAY)
            surface.blit(msg, msg.get_rect(center=(512, 470)))
            # Pista: resaltar la flecha correcta con un halo
            correct = self._correct_answer()
            btn_rect = self.left_btn.rect if correct == "left" else self.right_btn.rect
            halo = btn_rect.inflate(20, 20)
            pygame.draw.rect(surface, C.CLAY, halo, 4, border_radius=18)

        # Botones de respuesta
        self.left_btn.draw(surface)
        self.right_btn.draw(surface)

        # Leyenda de color
        legend_y = 690
        pill_size = 14
        pygame.draw.circle(surface, C.GREEN, (340, legend_y), pill_size, 3)
        pygame.draw.circle(surface, C.GREEN_PALE, (340, legend_y), pill_size - 3)
        gl = self.font_small.render("verde = apuntan", True, C.MUTED)
        surface.blit(gl, (360, legend_y - 10))
        pygame.draw.circle(surface, C.YELLOW, (550, legend_y), pill_size, 3)
        pygame.draw.circle(surface, C.YELLOW_PALE, (550, legend_y), pill_size - 3)
        yl = self.font_small.render("amarillo = vuelan", True, C.MUTED)
        surface.blit(yl, (570, legend_y - 10))

    def _draw_leaf(self, surface, center, point_dir, fly_dir, fill, border):
        """Dibuja una hoja apuntando en 'point_dir' con un rastro hacia 'fly_dir'."""
        cx, cy = center
        # Rastro (dashed arrow) mostrando dirección de vuelo
        if fly_dir == "left":
            start_x = cx + 160
            end_x = cx - 110
        else:
            start_x = cx - 160
            end_x = cx + 110
        # líneas discontinuas simples
        n_dashes = 8
        for i in range(n_dashes):
            t1 = i / n_dashes
            t2 = (i + 0.5) / n_dashes
            x1 = start_x + (end_x - start_x) * t1
            x2 = start_x + (end_x - start_x) * t2
            pygame.draw.line(surface, C.MUTED, (x1, cy - 20), (x2, cy - 20), 3)
        # punta de flecha
        arrow_dir = 1 if fly_dir == "right" else -1
        tip = (end_x, cy - 20)
        pygame.draw.polygon(
            surface, C.MUTED,
            [tip, (tip[0] - 12 * arrow_dir, tip[1] - 8),
             (tip[0] - 12 * arrow_dir, tip[1] + 8)],
        )

        # Hoja (forma orientada según point_dir): un óvalo con punta
        if point_dir == "right":
            tip_x = cx + 100
            base_x = cx - 100
        else:
            tip_x = cx - 100
            base_x = cx + 100

        leaf_points = [
            (tip_x, cy),
            ((tip_x + base_x) // 2, cy - 70),
            (base_x, cy - 20),
            (base_x + (10 if point_dir == "right" else -10), cy),
            (base_x, cy + 20),
            ((tip_x + base_x) // 2, cy + 70),
        ]
        pygame.draw.polygon(surface, fill, leaf_points)
        pygame.draw.polygon(surface, border, leaf_points, 5)
        # nervadura central
        pygame.draw.line(surface, border, (tip_x, cy), (base_x, cy), 3)
        # pequeño tallo
        stem_dx = -15 if point_dir == "right" else 15
        pygame.draw.line(surface, border, (base_x, cy), (base_x + stem_dx, cy + 15), 4)

    def _draw_done(self, surface):
        title = self.font_big.render("¡Terminaste!", True, C.INK)
        surface.blit(title, title.get_rect(center=(512, 260)))
        score = self.font_med.render(
            f"Acertaste {self.correct_first_try} de {ROUNDS} al primer intento.",
            True, C.INK_DIM,
        )
        surface.blit(score, score.get_rect(center=(512, 340)))
        self.finish_btn.draw(surface)
