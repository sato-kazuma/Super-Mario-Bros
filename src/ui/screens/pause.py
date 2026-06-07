"""
pause.py — Overlay di pausa.
"""
import os
import math
import pygame
from ...settings import BASE_WIDTH, BASE_HEIGHT, ASSETS_DIR
from ..hud import GameFont
from ._shared import _BgMixin


class PauseOverlay(_BgMixin):
    OPTIONS = ["CONTINUE", "OPTIONS", "BACK TO MENU"]

    def __init__(self, assets=None):
        self._font_big   = GameFont(GameFont.LARGE)
        self._font       = GameFont(GameFont.SMALL)
        self._assets     = assets
        self._sel        = 0
        self._blink      = 0
        self._bullet_spr = self._load_bullet()

    def _load_bullet(self):
        p = os.path.join(ASSETS_DIR, "sprites", "enemies", "cannon", "cannon_bullet_right.png")
        if os.path.isfile(p):
            try:
                return pygame.image.load(p).convert_alpha()
            except Exception:
                pass
        return None

    def reset(self):
        self._sel   = 0
        self._blink = 0

    def _confirm(self) -> str:
        if self._sel == 0:   return "resume"
        elif self._sel == 1: return "options"
        else:                return "menu"

    def handle_click(self, nx: int, ny: int):
        for i, rect in enumerate(getattr(self, "_option_rects", [])):
            if rect.collidepoint(nx, ny):
                self._sel = i
                return self._confirm()
        return None

    def update(self, input_handler) -> str:
        self._blink = (self._blink + 1) % 60
        if input_handler.nav_up():
            self._sel = (self._sel - 1) % len(self.OPTIONS)
        if input_handler.nav_down():
            self._sel = (self._sel + 1) % len(self.OPTIONS)
        if input_handler.confirming():
            return self._confirm()
        if input_handler.pausing() or input_handler.backing():
            return "resume"
        return None

    def draw(self, surface: pygame.Surface):
        overlay = pygame.Surface((BASE_WIDTH, BASE_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 165))
        surface.blit(overlay, (0, 0))
        fb  = self._font_big
        f   = self._font
        lh  = f.line_height()
        cy  = BASE_HEIGHT // 2 - 18
        fb.render_centered(surface, "PAUSED", cy - fb.line_height() - 8, (255, 255, 255))
        max_w   = max(f.measure(opt) for opt in self.OPTIONS)
        start_x = (BASE_WIDTH - max_w) // 2 - lh - 6
        pulse   = (math.sin(self._blink * 0.18) + 1) / 2
        self._option_rects = []
        for i, opt in enumerate(self.OPTIONS):
            y   = cy + i * (lh + 12)
            sel = (i == self._sel)
            self._option_rects.append(pygame.Rect(start_x, y, max_w + lh + 6, lh + 4))
            col = (255, int(220 + 35 * pulse), int(80 + 80 * (1 - pulse))) if sel else (150, 150, 150)
            if sel and self._bullet_spr:
                scaled = pygame.transform.scale(self._bullet_spr, (lh * 2, lh))
                surface.blit(scaled, (start_x - lh, y))
            elif sel:
                pygame.draw.circle(surface, (220, 60, 0), (start_x + lh // 2, y + lh // 2), 4)
            else:
                pygame.draw.circle(surface, (80, 80, 80), (start_x + lh // 2, y + lh // 2), 3)
            f.render(surface, opt, start_x + lh + 4, y, col)

        # Mappa comandi
        KEYMAP = [("MOVE", "ARROWS"), ("JUMP", "SPC/UP"), ("RUN", "SHIFT/Z"), ("FIRE", "Z / X")]
        cols    = 2
        col_w   = 56
        row_h   = lh + 6
        panel_w = col_w * cols + 6
        panel_h = (len(KEYMAP) // cols) * row_h + 6
        panel_x = 4
        panel_y = BASE_HEIGHT - panel_h - 4
        panel   = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 160))
        surface.blit(panel, (panel_x, panel_y))
        pygame.draw.rect(surface, (70, 70, 70), (panel_x, panel_y, panel_w, panel_h), 1)
        for idx, (action, keys) in enumerate(KEYMAP):
            col = idx % cols
            row = idx // cols
            ex  = panel_x + 3 + col * col_w
            ey  = panel_y + 3 + row * row_h
            f.render(surface, action, ex, ey,         (255, 220, 60))
            f.render(surface, keys,   ex, ey + lh - 1, (160, 160, 160))
