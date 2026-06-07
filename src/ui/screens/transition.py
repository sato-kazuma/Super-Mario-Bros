"""
transition.py — Schermata di transizione WORLD X-Y.
"""
import pygame
from ...settings import BASE_HEIGHT
from ..hud import GameFont


class WorldTransition:
    DURATION = 180

    def __init__(self):
        self._font  = GameFont(GameFont.SMALL)
        self._timer = self.DURATION
        self._world = 1
        self._level = 1
        self._lives = 3

    def reset(self, world: int, level: int, lives: int):
        self._world = world
        self._level = level
        self._lives = lives
        self._timer = self.DURATION

    def update(self) -> bool:
        self._timer -= 1
        return self._timer <= 0

    def draw(self, surface: pygame.Surface):
        surface.fill((0, 0, 0))
        f  = self._font
        lh = f.line_height()
        cy = BASE_HEIGHT // 2
        f.render_centered(surface, f"WORLD  {self._world}-{self._level}",
                          cy - lh - 4, (255, 255, 255))
        f.render_centered(surface, f"x  {self._lives}",
                          cy + 4, (255, 255, 255))
