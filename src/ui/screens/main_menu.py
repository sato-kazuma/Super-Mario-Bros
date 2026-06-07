"""
main_menu.py — Menu principale.
"""
import os
import math
import pygame
from ...settings import BASE_WIDTH, BASE_HEIGHT, TILE_SIZE, ASSETS_DIR, ASSET_PATHS, GameState
from ..hud import GameFont
from ._shared import _BgMixin, _SPRITE_Y, _GROUND_Y1


class MainMenu(_BgMixin):
    """Menu principale: Goomba come cursori."""

    OPTIONS = ["PLAY", "SETTINGS", "EXIT"]

    def __init__(self, assets):
        self._font   = GameFont(GameFont.SMALL)
        self._assets = assets
        self._sel    = 0
        self._blink  = 0
        self._goomba_x     = float(BASE_WIDTH + 16)
        self._banner       = self._load_banner()
        self._goomba_sprites = self._load_goomba_sprites()
        self._bg_sprites     = self._load_bg_sprites()
        self.option_rects: list = []

    def _load_goomba_sprites(self) -> list:
        goomba_dir = os.path.join(ASSETS_DIR, "sprites", "enemies", "goomba", "normal")
        sprites = []
        for name in ["goomba_animation_1.png", "goomba_animation_2.png"]:
            p = os.path.join(goomba_dir, name)
            if os.path.isfile(p):
                try:
                    sprites.append(pygame.image.load(p).convert_alpha())
                except Exception:
                    pass
        return sprites if len(sprites) == 2 else []

    def _load_bg_sprites(self) -> dict:
        env = os.path.join(ASSETS_DIR, "sprites", "environment")
        result = {}
        for key, rel in [
            ("bush_large",  "bush/bush-large.png"),
            ("bush_small",  "bush/bush-small.png"),
            ("hill_large",  "hill/hill-large.png"),
            ("hill_small",  "hill/hill-small.png"),
            ("cloud_large", "cloud/cloud-large.png"),
            ("cloud_small", "cloud/cloud-small.png"),
        ]:
            p = os.path.join(env, rel)
            if os.path.isfile(p):
                try:
                    result[key] = pygame.image.load(p).convert_alpha()
                except Exception:
                    pass
        return result

    def _load_banner(self):
        ui_dir = os.path.dirname(ASSET_PATHS.get("gameover", ""))
        for name in ["title.png", "title_banner.png"]:
            p = os.path.join(ui_dir, name)
            if os.path.isfile(p):
                try:
                    img = pygame.image.load(p).convert_alpha()
                    w, h = img.get_width(), img.get_height()
                    MAX_W, MAX_H = 160, 60
                    if w > MAX_W or h > MAX_H:
                        scale = min(MAX_W / w, MAX_H / h)
                        img = pygame.transform.scale(img, (int(w * scale), int(h * scale)))
                    return img
                except Exception:
                    pass
        return None

    def update(self, input_handler):
        self._blink = (self._blink + 1) % 60
        self._goomba_x -= 0.6
        if self._goomba_x < -16:
            self._goomba_x = float(BASE_WIDTH + 16)
        if input_handler.nav_up():
            self._sel = (self._sel - 1) % len(self.OPTIONS)
        if input_handler.nav_down():
            self._sel = (self._sel + 1) % len(self.OPTIONS)
        if input_handler.confirming():
            return self._confirm()
        return None

    def _confirm(self):
        if self._sel == 0:   return GameState.LEVEL_SELECT
        elif self._sel == 1: return GameState.OPTIONS
        else:                return "quit"

    def handle_click(self, nx: int, ny: int):
        for i, rect in enumerate(self.option_rects):
            if rect.collidepoint(nx, ny):
                self._sel = i
                return self._confirm()
        return None

    def draw(self, surface: pygame.Surface):
        self._draw_bg(surface, self._assets)
        self._draw_bg_decoration(surface)
        mario_spr = self._assets.get_sprite("mario_small", "stand_r")
        surface.blit(mario_spr, (16, _SPRITE_Y))
        gf_idx = 0 if self._blink < 30 else 1
        if self._goomba_sprites:
            g_spr = self._goomba_sprites[gf_idx]
        else:
            gf_key = "walk1" if self._blink < 30 else "walk2"
            g_spr = self._assets.get_sprite("goomba", gf_key)
        surface.blit(g_spr, (int(self._goomba_x), _SPRITE_Y))
        if not self._banner:
            self._draw_banner(surface)
        self._draw_options(surface)

    def _draw_bg_decoration(self, surface: pygame.Surface):
        bg = self._bg_sprites
        if "hill_large" in bg:
            h = bg["hill_large"]
            surface.blit(h, (20, _GROUND_Y1 - h.get_height()))
            surface.blit(h, (BASE_WIDTH - h.get_width() - 10, _GROUND_Y1 - h.get_height()))
        if "hill_small" in bg:
            h = bg["hill_small"]
            surface.blit(h, (BASE_WIDTH // 2 - h.get_width() // 2, _GROUND_Y1 - h.get_height()))
        if "bush_large" in bg:
            b = bg["bush_large"]
            surface.blit(b, (60, _GROUND_Y1 - b.get_height()))
        if "bush_small" in bg:
            b = bg["bush_small"]
            surface.blit(b, (BASE_WIDTH - b.get_width() - 80, _GROUND_Y1 - b.get_height()))
        if "cloud_large" in bg:
            c = bg["cloud_large"]
            surface.blit(c, (30, 14))
            surface.blit(c, (BASE_WIDTH - c.get_width() - 20, 22))
        if "cloud_small" in bg:
            c = bg["cloud_small"]
            surface.blit(c, (BASE_WIDTH // 2 - c.get_width() // 2, 8))

    def _draw_banner(self, surface):
        if self._banner:
            bw = self._banner.get_width()
            bx = (BASE_WIDTH - bw) // 2
            surface.blit(self._banner, (bx, 12))
        else:
            bw = 200
            bx = (BASE_WIDTH - bw) // 2
            pygame.draw.rect(surface, (180, 80, 10), (bx, 30, bw, 46))
            GameFont(GameFont.LARGE).render_centered(
                surface, "SUPER MARIO BROS", 44, (255, 200, 180))

    def _draw_options(self, surface):
        f  = self._font
        lh = f.line_height()
        bh = self._banner.get_height() if self._banner else 46
        options_h   = len(self.OPTIONS) * (lh + 12)
        gap         = 18
        total       = bh + gap + options_h
        block_start = (BASE_HEIGHT - total) // 2
        if self._banner:
            bw = self._banner.get_width()
            bx = (BASE_WIDTH - bw) // 2
            surface.blit(self._banner, (bx, block_start))
        top     = block_start + bh + gap
        max_w   = max(f.measure(opt) for opt in self.OPTIONS)
        gsize   = lh
        start_x = (BASE_WIDTH - max_w) // 2 - gsize - 6
        if self._goomba_sprites:
            goomba_walk = self._goomba_sprites
        else:
            goomba_walk = [self._assets.get_sprite("goomba", "walk1"),
                           self._assets.get_sprite("goomba", "walk2")]
        gf_idx = 0 if self._blink < 30 else 1
        pulse  = (math.sin(self._blink * 0.18) + 1) / 2
        self.option_rects = []
        for i, opt in enumerate(self.OPTIONS):
            y   = top + i * (lh + 12)
            sel = (i == self._sel)
            self.option_rects.append(pygame.Rect(start_x, y, max_w + gsize + 6, lh + 4))
            base_spr = goomba_walk[gf_idx] if sel else goomba_walk[0]
            cursor   = pygame.transform.scale(base_spr, (gsize, gsize))
            if not sel:
                gray_ovl = pygame.Surface((gsize, gsize), pygame.SRCALPHA)
                gray_ovl.fill((30, 30, 30, 160))
                cursor = cursor.copy()
                cursor.blit(gray_ovl, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            surface.blit(cursor, (start_x, y))
            if sel:
                col = (255, int(220 + 35 * pulse), int(80 + 80 * (1 - pulse)))
            else:
                col = (160, 160, 160)
            f.render(surface, opt, start_x + gsize + 6, y, col)
