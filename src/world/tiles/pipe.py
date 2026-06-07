"""
pipe.py — Pipe (tubo verde).
"""
import pygame
from ...core.asset_manager import AssetManager
from ...settings import TILE_SIZE, TileType
from .base import BaseTile


class Pipe(BaseTile):
    def __init__(self, x, y, height_tiles=2, has_piranha=False, warp_dest=None):
        """
        warp_dest (dict o None):
            { "world": W, "level": L, "col": C }  → warp a livello diverso
            { "col": C, "row": R }                 → warp stesso livello
        """
        super().__init__(x, y, TileType.PIPE_TOP_L, "misc", "pipe_top_l")
        self.height_tiles = height_tiles
        self.has_piranha  = has_piranha
        self.warp_dest    = warp_dest
        assets       = AssetManager()
        self._top_l  = assets.get_sprite("misc", "pipe_top_l")
        self._top_r  = assets.get_sprite("misc", "pipe_top_r")
        self._body_l = assets.get_sprite("misc", "pipe_body_l")
        self._body_r = assets.get_sprite("misc", "pipe_body_r")
        self.rect = pygame.Rect(self.x, self.y,
                                TILE_SIZE * 2, TILE_SIZE * height_tiles)

    def draw(self, surface, camera):
        sx, sy = camera.world_to_screen(self.x, self.y)
        ts = TILE_SIZE
        if self._top_l:
            surface.blit(self._top_l, (int(sx),      int(sy)))
            surface.blit(self._top_r, (int(sx) + ts, int(sy)))
        else:
            pygame.draw.rect(surface, (0, 160, 0), (int(sx), int(sy), ts * 2, ts))
        for row in range(1, self.height_tiles):
            by = int(sy) + row * ts
            if self._body_l:
                surface.blit(self._body_l, (int(sx),      by))
                surface.blit(self._body_r, (int(sx) + ts, by))
            else:
                pygame.draw.rect(surface, (0, 130, 0), (int(sx), by, ts * 2, ts))

    def get_rects(self):
        return [
            pygame.Rect(self.x, self.y + row * TILE_SIZE, TILE_SIZE * 2, TILE_SIZE)
            for row in range(self.height_tiles)
        ]
