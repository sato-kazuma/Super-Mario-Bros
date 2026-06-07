"""
world_clear.py — Schermata "COURSE CLEAR!".
"""
import math
import pygame
from ...settings import BASE_WIDTH, BASE_HEIGHT
from ..hud import GameFont


class WorldClearScreen:
    DURATION = 240
    OPTIONS  = ["NEXT LEVEL", "MAIN MENU"]

    def __init__(self):
        self._font_big = GameFont(GameFont.LARGE)
        self._font     = GameFont(GameFont.SMALL)
        self._timer    = self.DURATION
        self._score    = 0
        self._world    = 1
        self._level    = 1
        self._sel          = 0
        self._blink        = 0
        self._done_waiting = False
        self.option_rects: list = []

    def reset(self, score: int = 0, world: int = 1, level: int = 1,
              timer: int = 0, record: dict = None):
        self._score  = score
        self._world  = world
        self._level  = level
        self._timer  = self.DURATION
        self._sel    = 0
        self._blink  = 0
        self._record = record or {}
        self._done_waiting = False
        self.option_rects  = []

    def _confirm(self) -> str:
        return "next" if self._sel == 0 else "menu"

    def handle_click(self, nx: int, ny: int):
        if not self._done_waiting:
            return None
        for i, rect in enumerate(self.option_rects):
            if rect.collidepoint(nx, ny):
                self._sel = i
                return self._confirm()
        return None

    def update(self, input_handler):
        self._blink = (self._blink + 1) % 60
        if self._timer > 0:
            self._timer -= 1
        else:
            self._done_waiting = True
        if not self._done_waiting:
            return None
        if input_handler.nav_up():
            self._sel = (self._sel - 1) % len(self.OPTIONS)
        if input_handler.nav_down():
            self._sel = (self._sel + 1) % len(self.OPTIONS)
        if input_handler.confirming():
            return self._confirm()
        return None

    def draw(self, surface: pygame.Surface):
        surface.fill((0, 0, 0))
        fb  = self._font_big
        f   = self._font
        lh  = f.line_height()
        lhb = fb.line_height()
        cy  = BASE_HEIGHT // 2 - 30
        fb.render_centered(surface, "COURSE CLEAR!", cy, (255, 220, 0))
        f.render_centered(surface, "WORLD  %d-%d" % (self._world, self._level),
                          cy + lhb + 8, (255, 255, 255))
        f.render_centered(surface, "SCORE  %s" % str(self._score).zfill(6),
                          cy + lhb + 8 + lh + 6, (255, 255, 100))
        if not self._done_waiting:
            return
        pulse   = (math.sin(self._blink * 0.18) + 1) / 2
        max_w   = max(f.measure(opt) for opt in self.OPTIONS)
        start_x = (BASE_WIDTH - max_w) // 2 - lh - 6
        top     = cy + lhb + 8 + lh * 2 + 20
        self.option_rects = []
        for i, opt in enumerate(self.OPTIONS):
            y   = top + i * (lh + 12)
            sel = (i == self._sel)
            self.option_rects.append(pygame.Rect(start_x, y, max_w + lh + 6, lh + 4))
            col = (255, int(220 + 35 * pulse), int(80 + 80 * (1 - pulse))) if sel else (160, 160, 160)
            pygame.draw.circle(surface,
                               (220, 60, 0) if sel else (80, 80, 80),
                               (start_x + lh // 2, y + lh // 2), 4 if sel else 3)
            f.render(surface, opt, start_x + lh + 4, y, col)
