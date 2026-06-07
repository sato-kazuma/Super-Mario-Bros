"""floating_text.py — Testo galleggiante (punteggio, 1UP, ecc.)"""

import pygame


class FloatingText:
    def __init__(self, x: float, y: float, text: str, color=(255, 255, 255)):
        self.x, self.y = x, y
        self.text  = text
        self.color = color
        self._timer = 60
        self._vy    = -1.0
        self.to_remove = False

    def update(self):
        self.y    += self._vy
        self._vy  *= 0.95
        self._timer -= 1
        if self._timer <= 0:
            self.to_remove = True

    def draw(self, surface: pygame.Surface, camera):
        try:
            font = pygame.font.SysFont("Arial", 8)
            sx, sy = camera.world_to_screen(self.x, self.y)
            surface.blit(font.render(self.text, False, self.color), (int(sx), int(sy)))
        except Exception:
            pass
