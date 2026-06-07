"""
_shared.py — Costanti e mixin condivisi tra tutte le schermate.
"""
import pygame
from ...settings import BASE_WIDTH, BASE_HEIGHT, TILE_SIZE

_SKY      = (92, 148, 252)
_DARK     = (0, 0, 0)
_GROUND_Y1 = BASE_HEIGHT - 32
_GROUND_Y2 = BASE_HEIGHT - 16
_SPRITE_Y  = BASE_HEIGHT - 48


class _BgMixin:
    """Disegna il background condiviso: cielo, suolo, cespugli."""

    def _draw_bg(self, surface: pygame.Surface, assets):
        surface.fill(_SKY)
        ground = assets.get_sprite("blocks", "ground_ow")
        cols   = BASE_WIDTH // TILE_SIZE + 1
        for col in range(cols):
            surface.blit(ground, (col * TILE_SIZE, _GROUND_Y1))
            surface.blit(ground, (col * TILE_SIZE, _GROUND_Y2))
        try:
            bl = assets.get_sprite("misc", "bush_l")
            bm = assets.get_sprite("misc", "bush_m")
            br = assets.get_sprite("misc", "bush_r")
            for i, spr in enumerate([bl, bm, bm, br]):
                surface.blit(spr, (152 + i * TILE_SIZE, _SPRITE_Y))
        except Exception:
            pass
