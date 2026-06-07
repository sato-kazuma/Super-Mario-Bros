"""
options.py — Schermata impostazioni (volume musica e SFX).
"""
import os
import math
import pygame
from ...settings import BASE_WIDTH, BASE_HEIGHT, ASSETS_DIR
from ..hud import GameFont
from ._shared import _BgMixin


class OptionsScreen(_BgMixin):
    """Settings: volume musica/SFX."""

    _ITEMS = ["MUSIC VOL", "SFX VOL", "BACK"]

    def __init__(self, assets, audio_manager):
        self._font   = GameFont(GameFont.SMALL)
        self._assets = assets
        self._audio  = audio_manager
        self._sel    = 0
        self._blink  = 0
        self._music_vol     = int(audio_manager._music_volume * 10)
        self._sfx_vol       = int(audio_manager._sfx_volume   * 10)
        self._cursor_frames = self._load_cursor_frames()

    def _load_cursor_frames(self) -> list:
        items_dir = os.path.join(ASSETS_DIR, "sprites", "items", "powerup")
        squid_dir = os.path.join(ASSETS_DIR, "sprites", "enemies", "squid")

        def _load_list(paths):
            frames = []
            for p in paths:
                if os.path.isfile(p):
                    try:
                        frames.append(pygame.image.load(p).convert_alpha())
                    except Exception:
                        pass
            return frames or None

        mushroom = _load_list([os.path.join(items_dir, "grow_mushroom", "mushroom_grow_anim_1.png")])
        flower   = _load_list([os.path.join(items_dir, "fire_flower",   "fire_flower_1.png")])
        squid    = _load_list([os.path.join(squid_dir, "squid_animation_1.png")])
        # 3 item → 3 cursori: mushroom=MUSIC, flower=SFX, squid=BACK
        return [mushroom, flower, squid]

    def _get_cursor_sprite(self, size: int, item_idx: int = 0) -> pygame.Surface:
        frames = (self._cursor_frames[item_idx]
                  if item_idx < len(self._cursor_frames) else None)
        if frames:
            return pygame.transform.scale(frames[0], (size, size))
        fb = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(fb, (180, 100, 0), (size // 2, size // 2), size // 2)
        return fb

    def reset(self):
        self._sel       = 0
        self._blink     = 0
        self._music_vol = int(self._audio._music_volume * 10)
        self._sfx_vol   = int(self._audio._sfx_volume   * 10)

    def update(self, input_handler):
        self._blink = (self._blink + 1) % 60
        if input_handler.nav_up():
            self._sel = (self._sel - 1) % len(self._ITEMS)
        if input_handler.nav_down():
            self._sel = (self._sel + 1) % len(self._ITEMS)
        if self._sel == 0:
            if input_handler.nav_right():
                self._music_vol = min(10, self._music_vol + 1)
                self._audio.set_music_volume(self._music_vol / 10)
            if input_handler.nav_left():
                self._music_vol = max(0, self._music_vol - 1)
                self._audio.set_music_volume(self._music_vol / 10)
        elif self._sel == 1:
            if input_handler.nav_right():
                self._sfx_vol = min(10, self._sfx_vol + 1)
                self._audio.set_sfx_volume(self._sfx_vol / 10)
                self._audio.play_random_sfx()
            if input_handler.nav_left():
                self._sfx_vol = max(0, self._sfx_vol - 1)
                self._audio.set_sfx_volume(self._sfx_vol / 10)
                self._audio.play_random_sfx()
        if input_handler.confirming() and self._sel == 2:
            return "back"
        if input_handler.backing():
            return "back"
        return None

    def handle_click(self, nx: int, ny: int):
        for i, rect in enumerate(getattr(self, "_item_rects", [])):
            if rect.collidepoint(nx, ny):
                self._sel = i
                if i == 2:
                    return "back"
        return None

    def draw(self, surface: pygame.Surface):
        self._draw_bg(surface, self._assets)
        f     = self._font
        lh    = f.line_height()
        pulse = (math.sin(self._blink * 0.18) + 1) / 2

        title_h     = lh + 4
        options_h   = len(self._ITEMS) * (lh + 12)
        gap         = 14
        total       = title_h + gap + options_h
        block_start = (BASE_HEIGHT - total) // 2

        panel_pad = 12
        pw = 190
        ph = total + panel_pad * 2
        px = (BASE_WIDTH - pw) // 2
        py = block_start - panel_pad
        panel = pygame.Surface((pw, ph), pygame.SRCALPHA)
        panel.fill((10, 15, 35, 200))
        surface.blit(panel, (px, py))
        pygame.draw.rect(surface, (60, 60, 120), (px, py, pw, ph), 1)

        f.render_centered(surface, "SETTINGS", block_start, (255, 220, 0))
        top = block_start + title_h + gap

        max_label_w = max(f.measure(it) for it in ["MUSIC", "SFX", "BACK"])
        bar_w   = 56
        total_w = max_label_w + 6 + bar_w
        gsize   = lh
        start_x = (BASE_WIDTH - total_w) // 2 - gsize - 6

        self._item_rects = []
        for i, item in enumerate(self._ITEMS):
            y   = top + i * (lh + 12)
            sel = (i == self._sel)
            self._item_rects.append(pygame.Rect(start_x, y, total_w + gsize + 6, lh + 4))
            cursor = self._get_cursor_sprite(gsize, i)
            if not sel:
                dim = pygame.Surface((gsize, gsize), pygame.SRCALPHA)
                dim.fill((30, 30, 30, 160))
                cursor = cursor.copy()
                cursor.blit(dim, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            surface.blit(cursor, (start_x, y))
            col = (255, int(220 + 35 * pulse), int(80 + 80 * (1 - pulse))) if sel else (160, 160, 160)
            tx  = start_x + gsize + 6
            if item == "MUSIC VOL":
                f.render(surface, "MUSIC", tx, y, col)
                self._draw_bar(surface, tx + f.measure("MUSIC") + 6, y, self._music_vol, sel)
            elif item == "SFX VOL":
                f.render(surface, "SFX", tx, y, col)
                self._draw_bar(surface, tx + f.measure("SFX") + 6, y, self._sfx_vol, sel)
            elif item == "BACK":
                f.render(surface, "BACK", tx, y, col)


    def _draw_bar(self, surface, x, y, val, sel):
        bw, bh = 56, 5
        pygame.draw.rect(surface, (50, 50, 50), (x, y + 2, bw, bh))
        fill = int(bw * val / 10)
        if fill > 0:
            pygame.draw.rect(surface, (255, 180, 0) if sel else (80, 160, 80),
                             (x, y + 2, fill, bh))
        pygame.draw.rect(surface, (100, 100, 100), (x, y + 2, bw, bh), 1)
