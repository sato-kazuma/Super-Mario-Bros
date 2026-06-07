"""
terrain.py — Tile di terreno: GroundTile, CastleBrick.
"""
import pygame
from ...core.asset_manager import AssetManager
from ...settings import TILE_SIZE, TileType
from .base import BaseTile


class GroundTile(BaseTile):
    def __init__(self, x, y, variant="ow"):
        key = "ground_%s" % variant
        super().__init__(x, y, TileType.GROUND, "blocks", key)
        self._color = (101, 67, 33) if variant == "ow" else (80, 80, 80)

    def draw(self, surface, camera):
        sx, sy = camera.world_to_screen(self.x, self.y)
        if self._sprite:
            surface.blit(self._sprite, (int(sx), int(sy)))
        else:
            pygame.draw.rect(surface, self._color,
                             (int(sx), int(sy), TILE_SIZE, TILE_SIZE))
            pygame.draw.rect(surface, (60, 40, 10),
                             (int(sx), int(sy), TILE_SIZE, TILE_SIZE), 1)


class CastleBrick(BaseTile):
    """Castle brick tile."""
    def __init__(self, x, y):
        super().__init__(x, y, TileType.CASTLE, "misc", "castle_brick")
        self._color = (100, 60, 60)

    def draw(self, surface, camera):
        sx, sy = camera.world_to_screen(self.x, self.y)
        if self._sprite:
            surface.blit(self._sprite, (int(sx), int(sy)))
        else:
            pygame.draw.rect(surface, self._color,
                             (int(sx), int(sy), TILE_SIZE, TILE_SIZE))
