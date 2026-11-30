"""Ventana 4 — Aprendo palabras.

Fase 1 (explorar): el niño ve una habitación con 4 objetos etiquetados
y un botón "Ya los vi" para avanzar. Fase 2 (responder): las etiquetas
desaparecen. Para cada objeto resaltado, el niño elige el nombre
correcto entre 3 opciones. Entrena vocabulario receptivo y asociación
objeto-palabra.
"""

import pygame
import random
from common import colors as C
from common.widgets import Button, BackButton


PHASE_EXPLORE = "explore"
PHASE_QUESTION = "question"
PHASE_FEEDBACK = "feedback"
PHASE_DONE = "done"


class WordsScreen:
    def __init__(self, app):
        self.app = app
        self.font_title = pygame.font.SysFont("Arial", 32, bold=True)
        self.font_med = pygame.font.SysFont("Arial", 24, bold=True)
        self.font_label = pygame.font.SysFont("Arial", 22, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 18)

        self.back_btn = BackButton(lambda: app.goto("welcome"))

        # 4 objetos con posición en la "habitación"
        self.objects = [
            {"name": "mesa",    "pos": (280, 420), "label_pos": (280, 490)},
            {"name": "silla",   "pos": (430, 420), "label_pos": (430, 490)},
            {"name": "ventana", "pos": (620, 260), "label_pos": (620, 200)},
            {"name": "lámpara", "pos": (790, 340), "label_pos": (790, 410)},
        ]
        random.shuffle(self.objects)
        self.question_order = list(range(4))
        random.shuffle(self.question_order)
        self.current_q = 0
        self.correct_count = 0
        self.feedback_timer = 0.0
        self.last_answer_correct = False
        self.last_chosen = None

        self.phase = PHASE_EXPLORE
        self.ready_btn = Button(
            (412, 680, 200, 56),
            "Ya los vi",
            self._go_to_questions,
            variant="primary",
        )
        self.finish_btn = Button(
            (412, 580, 200, 70),
            "Volver al inicio",
            lambda: app.goto("welcome"),
            variant="primary",
        )
        # Opciones de respuesta: se generan cuando entra cada pregunta
        self.option_buttons = []

    def _go_to_questions(self):
        self.phase = PHASE_QUESTION
        self._setup_question()

    def _setup_question(self):
        """Genera 3 opciones con distractores y crea botones."""
        target_idx = self.question_order[self.current_q]
        target_name = self.objects[target_idx]["name"]
        other_names = [o["name"] for i, o in enumerate(self.objects) if i != target_idx]
        random.shuffle(other_names)
        options = [target_name] + other_names[:2]
        random.shuffle(options)

        self.option_buttons = []
        btn_w, btn_h, gap = 180, 64, 24
        total_w = 3 * btn_w + 2 * gap
        start_x = (1024 - total_w) // 2
        y = 640
        for i, name in enumerate(options):
            x = start_x + i * (btn_w + gap)
            btn = Button((x, y, btn_w, btn_h), name,
                         lambda n=name: self._answer(n),
                         variant="secondary",
                         font=self.font_med)
            self.option_buttons.append(btn)

    def _answer(self, chosen_name):
        if self.phase != PHASE_QUESTION:
            return
        target_idx = self.question_order[self.current_q]
        target_name = self.objects[target_idx]["name"]
        self.last_chosen = chosen_name
        if chosen_name == target_name:
            self.correct_count += 1
            self.last_answer_correct = True
            self.feedback_timer = 1.2
        else:
            self.last_answer_correct = False
            self.feedback_timer = 1.4
        self.phase = PHASE_FEEDBACK

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if self.phase == PHASE_EXPLORE:
            self.ready_btn.handle_event(event)
        elif self.phase == PHASE_QUESTION:
            for b in self.option_buttons:
                b.handle_event(event)
        elif self.phase == PHASE_DONE:
            self.finish_btn.handle_event(event)

    def update(self, dt):
        if self.phase == PHASE_FEEDBACK:
            self.feedback_timer -= dt
            if self.feedback_timer <= 0:
                self.current_q += 1
                if self.current_q >= len(self.objects):
                    self.app.storage.record_words(self.correct_count)
                    self.phase = PHASE_DONE
                else:
                    self._setup_question()
                    self.phase = PHASE_QUESTION

    def draw(self, surface):
        surface.fill(C.BG)
        self.back_btn.draw(surface)

        if self.phase == PHASE_DONE:
            self._draw_done(surface)
            return

        # Encabezado
        if self.phase == PHASE_EXPLORE:
            title = self.font_title.render("Esta es tu habitación", True, C.INK)
        else:
            idx = self.question_order[self.current_q]
            target_name = self.objects[idx]["name"]
            title = self.font_title.render("¿Cómo se llama esto?", True, C.INK)
        surface.blit(title, title.get_rect(center=(512, 80)))

        if self.phase == PHASE_QUESTION or self.phase == PHASE_FEEDBACK:
            prog = self.font_small.render(
                f"Objeto {self.current_q + 1} de {len(self.objects)}",
                True, C.MUTED,
            )
            surface.blit(prog, prog.get_rect(center=(512, 125)))

        # Habitación
        room_rect = pygame.Rect(140, 150, 744, 420)
        pygame.draw.rect(surface, C.BLUE_PALE, room_rect, border_radius=16)
        pygame.draw.rect(surface, C.BLUE, room_rect, 3, border_radius=16)

        # Dibujar objetos
        highlight_idx = None
        if self.phase in (PHASE_QUESTION, PHASE_FEEDBACK):
            highlight_idx = self.question_order[self.current_q]

        for i, obj in enumerate(self.objects):
            is_highlighted = (i == highlight_idx)
            self._draw_object(surface, obj, is_highlighted)
            if self.phase == PHASE_EXPLORE:
                label = self.font_label.render(obj["name"], True, C.INK)
                surface.blit(label, label.get_rect(center=obj["label_pos"]))

        # Botones / feedback
        if self.phase == PHASE_EXPLORE:
            self.ready_btn.draw(surface)
        elif self.phase == PHASE_QUESTION:
            for b in self.option_buttons:
                b.draw(surface)
        elif self.phase == PHASE_FEEDBACK:
            if self.last_answer_correct:
                msg = self.font_med.render("¡Sí! Es " + self.last_chosen, True, C.GREEN)
            else:
                idx = self.question_order[self.current_q]
                target = self.objects[idx]["name"]
                msg = self.font_med.render(f"Era: {target}", True, C.CLAY)
            surface.blit(msg, msg.get_rect(center=(512, 670)))

    def _draw_object(self, surface, obj, highlighted):
        """Dibuja uno de los 4 objetos con forma distinta y reconocible."""
        cx, cy = obj["pos"]
        name = obj["name"]

        if highlighted:
            # halo detrás del objeto
            pygame.draw.circle(surface, C.CLAY_PALE, (cx, cy), 85)
            pygame.draw.circle(surface, C.CLAY, (cx, cy), 85, 4)

        if name == "mesa":
            top = pygame.Rect(cx - 50, cy - 10, 100, 12)
            pygame.draw.rect(surface, C.BROWN, top)
            pygame.draw.rect(surface, C.BROWN, pygame.Rect(cx - 45, cy + 2, 8, 50))
            pygame.draw.rect(surface, C.BROWN, pygame.Rect(cx + 37, cy + 2, 8, 50))
        elif name == "silla":
            back = pygame.Rect(cx - 25, cy - 40, 50, 12)
            seat = pygame.Rect(cx - 25, cy - 5, 50, 20)
            pygame.draw.rect(surface, C.BROWN, back)
            pygame.draw.rect(surface, C.YELLOW, seat)
            pygame.draw.rect(surface, C.BROWN, seat, 2)
            pygame.draw.rect(surface, C.BROWN, pygame.Rect(cx - 22, cy + 15, 6, 30))
            pygame.draw.rect(surface, C.BROWN, pygame.Rect(cx + 16, cy + 15, 6, 30))
        elif name == "ventana":
            rect = pygame.Rect(cx - 50, cy - 50, 100, 80)
            pygame.draw.rect(surface, C.WHITE, rect)
            pygame.draw.rect(surface, C.BLUE, rect, 4)
            pygame.draw.line(surface, C.BLUE, (cx, cy - 50), (cx, cy + 30), 3)
            pygame.draw.line(surface, C.BLUE, (cx - 50, cy - 10), (cx + 50, cy - 10), 3)
        elif name == "lámpara":
            # pantalla
            pts = [(cx - 30, cy + 10), (cx + 30, cy + 10),
                   (cx + 20, cy - 30), (cx - 20, cy - 30)]
            pygame.draw.polygon(surface, C.YELLOW_PALE, pts)
            pygame.draw.polygon(surface, C.BROWN, pts, 3)
            # poste
            pygame.draw.rect(surface, C.BROWN, pygame.Rect(cx - 3, cy + 10, 6, 50))
            # base
            pygame.draw.rect(surface, C.BROWN, pygame.Rect(cx - 20, cy + 58, 40, 6))

    def _draw_done(self, surface):
        title = self.font_title.render("¡Terminaste!", True, C.INK)
        surface.blit(title, title.get_rect(center=(512, 260)))
        score = self.font_med.render(
            f"Relacionaste bien {self.correct_count} de {len(self.objects)}.",
            True, C.INK_DIM,
        )
        surface.blit(score, score.get_rect(center=(512, 340)))
        self.finish_btn.draw(surface)
