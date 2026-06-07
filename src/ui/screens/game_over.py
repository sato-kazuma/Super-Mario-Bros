"""
game_over.py — Schermata Game Over.
"""
import pygame
from ...settings import BASE_HEIGHT
from ..hud import GameFont


class GameOverScreen:
    DURATION = 300

    def __init__(self):
        self._font_big = GameFont(GameFont.LARGE)
        self._font     = GameFont(GameFont.SMALL)
        self._timer    = self.DURATION
        self._score    = 0

    def reset(self, score: int = 0):
        self._timer = self.DURATION
        self._score = score

    def update(self, input_handler) -> bool:
        self._timer -= 1
        return self._timer <= 0 or input_handler.confirming()

    def draw(self, surface: pygame.Surface):
        surface.fill((0, 0, 0))
        fb   = self._font_big
        f    = self._font
        lhb  = fb.line_height()
        lh   = f.line_height()
        cy   = BASE_HEIGHT // 2 - lhb
        fb.render_centered(surface, "GAME", cy - lhb - 4, (255, 60, 60))
        fb.render_centered(surface, "OVER", cy,            (255, 60, 60))
        f.render_centered(surface, f"SCORE  {str(self._score).zfill(6)}",
                          cy + lhb + 10, (255, 255, 100))
        f.render_centered(surface, "PRESS ENTER TO CONTINUE",
                          cy + lhb + 10 + lh + 8, (170, 170, 170))
