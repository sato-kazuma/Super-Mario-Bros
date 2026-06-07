"""poof_effect.py — Animazione poof arancione quando un nemico viene eliminato."""

import os
import pygame
from ...settings import TILE_SIZE, ASSETS_DIR

_frames_cache = None


def _load_frames():
    global _frames_cache
    if _frames_cache is not None:
        return _frames_cache
    sheet_path = os.path.join(
        ASSETS_DIR, "sprites", "items", "effects", "exp", "orange",
        "poof_spritesheet_anim.png"
    )
    try:
        sheet = pygame.image.load(sheet_path).convert_alpha()
        w = sheet.get_width()
        frame_w = w // 3
        frame_h = sheet.get_height()
        frames = []
        for i in range(3):
            s = pygame.Surface((frame_w, frame_h), pygame.SRCALPHA)
            s.blit(sheet, (0, 0), (i * frame_w, 0, frame_w, frame_h))
            frames.append(s)
        _frames_cache = frames
    except Exception:
        # Fallback: cerchi colorati
        frames = []
        for r, col in [(8, (255, 140, 0)), (6, (255, 180, 0)), (4, (255, 220, 100))]:
            s = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            pygame.draw.circle(s, col, (TILE_SIZE // 2, TILE_SIZE // 2), r)
            frames.append(s)
        _frames_cache = frames
    return _frames_cache


class PoofEffect:
    """Effetto esplosione 3-frame che appare quando un nemico è sconfitto."""

    FPS = 12   # frame di gioco per frame di animazione

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.to_remove = False
        self._frame_idx   = 0
        self._frame_timer = 0
        self._frames      = _load_frames()

    def update(self):
        self._frame_timer += 1
        if self._frame_timer >= self.FPS:
            self._frame_timer = 0
            self._frame_idx  += 1
            if self._frame_idx >= len(self._frames):
                self.to_remove = True

    def draw(self, surface: pygame.Surface, camera):
        if self.to_remove or self._frame_idx >= len(self._frames):
            return
        sx, sy = camera.world_to_screen(self.x, self.y)
        spr = self._frames[self._frame_idx]
        # Centra il poof sull'entità
        ox = (spr.get_width()  - TILE_SIZE) // 2
        oy = (spr.get_height() - TILE_SIZE) // 2
        surface.blit(spr, (int(sx) - ox, int(sy) - oy))
