"""
base.py — BaseTile: classe base per tutti i tile.
"""
import pygame
from ...core.asset_manager import AssetManager
from ...settings import TILE_SIZE


class BaseTile:
    def __init__(self, x, y, tile_type, sprite_group, sprite_key):
        self.x         = x * TILE_SIZE
        self.y         = y * TILE_SIZE
        self.tile_type = tile_type
        self.solid     = True
        self.rect      = pygame.Rect(self.x, self.y, TILE_SIZE, TILE_SIZE)
        self._sprite        = None
        self._sprite_group  = sprite_group
        self._sprite_key    = sprite_key
        self._setup_sprite()

    def _setup_sprite(self):
        self._sprite = AssetManager().get_sprite(self._sprite_group, self._sprite_key)

    def draw(self, surface, camera):
        sx, sy = camera.world_to_screen(self.x, self.y)
        if self._sprite:
            surface.blit(self._sprite, (int(sx), int(sy)))
        else:
            pygame.draw.rect(surface, (150, 75, 0),
                             (int(sx), int(sy), TILE_SIZE, TILE_SIZE))

    def on_hit(self, mario):
        pass
