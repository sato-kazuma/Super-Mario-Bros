"""star_burst.py — Esplosione a raggi quando un nemico viene sconfitto."""

import math
import pygame


class StarBurst:
    def __init__(self, x: float, y: float):
        self.x, self.y = x, y
        self.to_remove = False
        self._timer = 18
        self._rays = [
            {"dx": math.cos(i * math.pi / 4),
             "dy": math.sin(i * math.pi / 4),
             "length": 0.0}
            for i in range(8)
        ]

    def update(self):
        self._timer -= 1
        if self._timer <= 0:
            self.to_remove = True
        for r in self._rays:
            r["length"] = (1.0 - self._timer / 18) * 14

    def draw(self, surface: pygame.Surface, camera):
        if self.to_remove:
            return
        sx, sy = camera.world_to_screen(self.x, self.y)
        for r in self._rays:
            ex = int(sx + r["dx"] * r["length"])
            ey = int(sy + r["dy"] * r["length"])
            pygame.draw.line(surface, (255, 255, 255), (int(sx), int(sy)), (ex, ey), 2)
        pygame.draw.circle(surface, (255, 240, 80),
                           (int(sx), int(sy)),
                           max(1, int(self._rays[0]["length"] * 0.4)))
