"""
time_up.py — Schermata TIME UP.
"""
import pygame
from ...settings import BASE_HEIGHT
from ..hud import GameFont


class TimeUpScreen:
    DURATION = 120

    def __init__(self):
        self._font_big = GameFont(GameFont.LARGE)
        self._timer    = self.DURATION

    def reset(self):
        self._timer = self.DURATION

    def update(self) -> bool:
        self._timer -= 1
        return self._timer <= 0

    def draw(self, surface: pygame.Surface):
        surface.fill((0, 0, 0))
        fb = self._font_big
        cy = BASE_HEIGHT // 2
        fb.render_centered(surface, "TIME UP!", cy - fb.line_height() // 2, (255, 80, 80))
