"""
environment.py — Tile ambientali: BridgeTile, AxeTile, CastleDecor, FlagPole.
"""
import os
from typing import Optional
import pygame
from ...core.asset_manager import AssetManager
from ...settings import TILE_SIZE, TileType, ASSETS_DIR
from .base import BaseTile


class BridgeTile(BaseTile):
    """Tile del ponte Bowser: solido, rimosso dall'ascia."""
    def __init__(self, x, y):
        super().__init__(x, y, TileType.GROUND, "blocks", "ground_ug")
        self._color = (139, 90, 43)

    def draw(self, surface, camera):
        sx, sy = camera.world_to_screen(self.x, self.y)
        spr = AssetManager().get_sprite("misc", "bridge_tile")
        if spr:
            surface.blit(spr, (int(sx), int(sy)))
        else:
            pygame.draw.rect(surface, self._color,
                             (int(sx), int(sy), TILE_SIZE, TILE_SIZE))


class AxeTile(BaseTile):
    """Ascia castello: Mario la tocca → ponte crolla."""
    BLINK_RATE = 15

    def __init__(self, x, y):
        super().__init__(x, y, TileType.GROUND, "misc", "axe")
        self.solid  = False
        self._blink = 0

    def update(self):
        self._blink = (self._blink + 1) % (self.BLINK_RATE * 2)

    def draw(self, surface, camera):
        sx, sy = camera.world_to_screen(self.x, self.y)
        key     = "axe" if self._blink < self.BLINK_RATE else "axe_2"
        spr     = AssetManager().get_sprite("misc", key)
        if spr:
            surface.blit(spr, (int(sx), int(sy)))
        else:
            pygame.draw.rect(surface, (255, 60, 0),
                             (int(sx), int(sy), TILE_SIZE, TILE_SIZE))

    def check_mario(self, mario) -> bool:
        m = mario.rect
        a = pygame.Rect(int(self.x), int(self.y), TILE_SIZE, TILE_SIZE)
        return m.colliderect(a)


class CastleDecor:
    """Decorazione castello: solo visiva, nessuna hitbox."""
    _surf_cache: dict = {}

    def __init__(self, x: int, y: int, small: bool = False):
        self.x      = x * TILE_SIZE
        self.y      = y * TILE_SIZE
        self.solid  = False
        self.to_remove = False
        key = "small" if small else "big"
        if key not in CastleDecor._surf_cache:
            fname = "37_castello_piccolo.png" if small else "36_castello_grande.png"
            root  = os.path.dirname(os.path.dirname(os.path.dirname(
                    os.path.dirname(os.path.abspath(__file__)))))
            path  = os.path.join(root, "assets", "source", "scenary", fname)
            try:
                raw = pygame.image.load(path).convert_alpha()
                tw  = 9 * TILE_SIZE if not small else 5 * TILE_SIZE
                th  = int(raw.get_height() * tw / raw.get_width())
                CastleDecor._surf_cache[key] = pygame.transform.scale(raw, (tw, th))
            except Exception:
                CastleDecor._surf_cache[key] = None
        self._surf = CastleDecor._surf_cache[key]

    def update(self):
        pass

    def draw(self, surface, camera):
        if self._surf is None:
            return
        sx, sy = camera.world_to_screen(self.x, self.y)
        sy = sy - self._surf.get_height() + TILE_SIZE
        surface.blit(self._surf, (int(sx), int(sy)))


class FlagPole(BaseTile):
    """Asta della bandiera con animazione di discesa."""
    _pole_surf_cache: Optional[pygame.Surface] = None
    _flag_surf_cache: Optional[pygame.Surface] = None
    FLAG_SLIDE_SPEED = 1.2

    def __init__(self, x, y, ground_row=13):
        super().__init__(x, y, TileType.FLAGPOLE, "misc", "flagpole")
        self.solid       = False
        self._ground_y   = ground_row * TILE_SIZE
        self._pole_top_y = self.y
        self._pole_h     = self._ground_y - self._pole_top_y
        self.height_px   = self._pole_h
        self._load_component_sprites()
        self.triggered   = False
        self.completed   = False
        self._score      = 0
        self._flag_top    = float(self._pole_top_y + TILE_SIZE)
        self._flag_bottom = float(self._ground_y - TILE_SIZE * 2)
        self._flag_y      = self._flag_bottom
        self.trigger_rect = pygame.Rect(
            self.x + TILE_SIZE // 4, self._pole_top_y,
            TILE_SIZE // 2, self._pole_h)
        self.rect = self.trigger_rect

    def _load_component_sprites(self):
        comp = os.path.join(ASSETS_DIR, "sprites", "environment", "flagpole_component")
        if FlagPole._pole_surf_cache is None:
            p = os.path.join(comp, "flagpole.png")
            try:
                raw     = pygame.image.load(p).convert_alpha()
                scale_h = max(self._pole_h, 16)
                scale_w = max(1, int(raw.get_width() * scale_h / raw.get_height()))
                FlagPole._pole_surf_cache = pygame.transform.scale(raw, (scale_w, scale_h))
            except Exception:
                FlagPole._pole_surf_cache = None
        if FlagPole._flag_surf_cache is None:
            p = os.path.join(comp, "flag.png")
            try:
                FlagPole._flag_surf_cache = pygame.image.load(p).convert_alpha()
            except Exception:
                FlagPole._flag_surf_cache = None

    def check_mario(self, mario):
        if self.triggered:
            return 0, False
        if mario.rect.colliderect(self.trigger_rect):
            self.triggered = True
            relative = 1.0 - (mario.y - self._pole_top_y) / max(1, self._pole_h)
            relative = max(0.0, min(1.0, relative))
            give_1up = relative >= 0.90
            for thresh, pts in [(0.8, 5000), (0.6, 2000), (0.4, 800),
                                 (0.2, 400), (0.0, 100)]:
                if relative >= thresh:
                    self._score = pts
                    break
            return self._score, give_1up
        return 0, False

    def update(self, dt_sec=1 / 60):
        if not self.triggered:
            return
        if self._flag_y > self._flag_top:
            self._flag_y -= self.FLAG_SLIDE_SPEED
        else:
            self._flag_y = self._flag_top
            if not self.completed:
                self.completed = True

    def draw(self, surface, camera):
        sx, sy_top = camera.world_to_screen(self.x, self._pole_top_y)
        _, sy_gnd  = camera.world_to_screen(self.x, self._ground_y)
        pole = FlagPole._pole_surf_cache
        if pole is not None:
            pw = pole.get_width()
            px = int(sx) + TILE_SIZE // 2 - pw // 2
            surface.blit(pole, (px, int(sy_top)))
        else:
            px = int(sx) + TILE_SIZE // 2
            pygame.draw.line(surface, (180, 180, 180),
                             (px, int(sy_top)), (px, int(sy_gnd)), 3)
            pygame.draw.circle(surface, (255, 215, 0), (px, int(sy_top)), 5)
        flag = FlagPole._flag_surf_cache
        if flag is not None:
            _, fy_screen = camera.world_to_screen(self.x, self._flag_y)
            surface.blit(flag, (int(sx) + TILE_SIZE // 2 - 12, int(fy_screen)))
        else:
            _, fy_screen = camera.world_to_screen(self.x, self._flag_y)
            pygame.draw.rect(surface, (0, 160, 0),
                             (int(sx) + TILE_SIZE // 2 - 12, int(fy_screen), 12, 10))
