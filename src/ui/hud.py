"""
hud.py - HUD in-game: score, vite, monete, timer, mondo, bottone pausa.
"""

import os
import math
import pygame
from typing import Optional
from ..settings import BASE_WIDTH, BASE_HEIGHT, ASSET_PATHS, ASSETS_DIR
from ..core.asset_manager import AssetManager


class GameFont:
    SMALL  = 8
    MEDIUM = 8
    LARGE  = 16
    _cache: dict = {}

    def __init__(self, size: int = 8):
        self._size = size
        self._font: Optional[pygame.font.Font] = None
        self._load()

    def _load(self):
        if self._size in GameFont._cache:
            self._font = GameFont._cache[self._size]
            return
        font_path = ASSET_PATHS.get("font_ttf", "")
        if os.path.isfile(font_path):
            try:
                self._font = pygame.font.Font(font_path, self._size)
                GameFont._cache[self._size] = self._font
                return
            except Exception as e:
                print("[GameFont] TTF error: %s" % e)
        self._font = pygame.font.Font(None, max(self._size + 4, 12))
        GameFont._cache[self._size] = self._font

    def render(self, surface, text, x, y, color=(255, 255, 255)):
        if self._font is None:
            return
        surf = self._font.render(text.upper(), False, color)
        surface.blit(surf, (x, y))

    def measure(self, text: str) -> int:
        if self._font is None:
            return len(text) * self._size
        return self._font.size(text.upper())[0]

    def line_height(self) -> int:
        if self._font is None:
            return self._size
        return self._font.get_linesize()

    def render_centered(self, surface, text, y, color=(255, 255, 255)):
        x = (surface.get_width() - self.measure(text)) // 2
        self.render(surface, text, max(0, x), y, color)


class HUD:
    """
    HUD stile NES migliorato.
    Layout (a 256px di larghezza):
      ┌────────────────────────────────────────────┐
      │ MARIO      ♥x3  ©x00   WORLD   TIME    ‖  │
      │ 000000                  1-1     400        │
      └────────────────────────────────────────────┘
    """

    BAR_HEIGHT  = 28
    _BTN_W      = 14
    _BTN_H      = 14
    _BTN_MARGIN = 3

    # Frame animazione moneta nell'HUD (cicla tra i 4 frame)
    _COIN_ANIM_SPEED = 8   # frame di gioco per frame sprite

    def __init__(self):
        self._font   = GameFont(GameFont.SMALL)
        self._tick   = 0
        self._coin_frames: list = []   # caricato lazy
        self._mario_icon:  Optional[pygame.Surface] = None
        self._coin_icon:   Optional[pygame.Surface] = None

        self.pause_button_rect = pygame.Rect(
            BASE_WIDTH - self._BTN_W - self._BTN_MARGIN,
            self._BTN_MARGIN,
            self._BTN_W, self._BTN_H
        )

    # ------------------------------------------------------------------
    # Caricamento asset lazy
    # ------------------------------------------------------------------

    def _ensure_assets(self):
        """Carica gli asset HUD la prima volta che vengono usati."""
        if self._coin_frames:
            return
        # Sprite moneta da items/coin/
        coin_dir = os.path.join(ASSETS_DIR, "sprites", "items", "coin")
        for fn in ["coin_anim1.png", "coin_anim2.png",
                   "coin_anim3.png", "coin_anim4.png"]:
            path = os.path.join(coin_dir, fn)
            try:
                surf = pygame.image.load(path).convert_alpha()
                self._coin_frames.append(surf)
            except Exception:
                pass
        if not self._coin_frames:
            # Fallback: quadrato giallo
            fb = pygame.Surface((8, 8), pygame.SRCALPHA)
            fb.fill((255, 220, 0, 220))
            self._coin_frames = [fb]

        # Mario icon: percorso aggiornato dopo rename
        mario_path = os.path.join(
            ASSETS_DIR, "sprites", "mario",
            "small_mario", "small_walking", "right",
            "small_mario_walking_anim1_and_stop_right.png"
        )
        try:
            self._mario_icon = pygame.image.load(mario_path).convert_alpha()
        except Exception:
            self._mario_icon = AssetManager().get_sprite("mario_small", "stand_r")

    # ------------------------------------------------------------------
    # Draw principale
    # ------------------------------------------------------------------

    def draw(self, surface, mario, world: int, level: int, timer: int, paused: bool = False):
        if not paused:
            self._tick += 1
        self._ensure_assets()

        f  = self._font
        lh = f.line_height()

        # ── Sfondo HUD semitrasparente con bordo inferiore ─────────────
        hud_bg = pygame.Surface((BASE_WIDTH, self.BAR_HEIGHT))
        hud_bg.fill((10, 10, 10))
        hud_bg.set_alpha(185)
        surface.blit(hud_bg, (0, 0))
        # Bordo inferiore dorato sottile
        pygame.draw.line(surface, (200, 160, 40),
                         (0, self.BAR_HEIGHT - 1),
                         (BASE_WIDTH, self.BAR_HEIGHT - 1), 1)

        y1 = 2
        y2 = y1 + lh + 1

        btn_x     = self.pause_button_rect.x
        content_w = btn_x - 2
        mid_x     = content_w // 2

        # Layout colonne:
        #  [2..50]   MARIO label / score (6 cifre)
        #  [54..90]  vite (icona + xN) riga 1 / monete (icona + xNN) riga 2
        #  [mid]     WORLD / 1-1
        #  [right]   TIME / 400

        SCORE_COL = 2
        INFO_COL  = 54   # colonna vite/monete, ben spaziata dal score

        # ── MARIO + score ──────────────────────────────────────────────
        f.render(surface, "MARIO", SCORE_COL, y1, (255, 220, 80))
        f.render(surface, str(mario.score).zfill(6), SCORE_COL, y2)

        # ── Vite (icona Mario + xN) ───────────────────────────────────
        icon = self._mario_icon
        if icon is not None:
            ih = lh
            iw = max(1, int(icon.get_width() * ih / max(1, icon.get_height())))
            iw = min(iw, lh)   # limita larghezza all'altezza riga
            scaled = pygame.transform.scale(icon, (iw, ih))
            surface.blit(scaled, (INFO_COL, y1))
            f.render(surface, "x%d" % mario.lives,
                     INFO_COL + iw + 2, y1, (255, 255, 255))

        # ── Monete (icona animata + xNN) ──────────────────────────────
        coin_frame_idx = (self._tick // self._COIN_ANIM_SPEED) % len(self._coin_frames)
        coin_surf      = self._coin_frames[coin_frame_idx]
        coin_ih        = lh
        coin_iw        = max(1, int(coin_surf.get_width() * coin_ih / max(1, coin_surf.get_height())))
        coin_iw        = min(coin_iw, lh)
        scaled_coin    = pygame.transform.scale(coin_surf, (coin_iw, coin_ih))
        surface.blit(scaled_coin, (INFO_COL, y2))
        # Posizione x fissa indipendente dalla larghezza della moneta
        f.render(surface, "x%s" % str(mario.coins).zfill(2),
                 INFO_COL + lh + 3, y2, (255, 240, 80))

        # ── WORLD (colonna centrale) ───────────────────────────────────
        world_str = "%d-%d" % (world, level)
        f.render(surface, "WORLD", mid_x - f.measure("WORLD") // 2, y1, (255, 220, 80))
        f.render(surface, world_str, mid_x - f.measure(world_str) // 2, y2)

        # ── TIME (colonna destra) ──────────────────────────────────────
        time_label = "TIME"
        time_x     = content_w - f.measure(time_label) - 4
        f.render(surface, time_label, time_x, y1, (255, 220, 80))

        timer_str = str(timer).zfill(3)
        if timer <= 100:
            # Effetto pulse: scala il testo (simile all'originale NES)
            pulse = abs(math.sin(self._tick * 0.2))
            timer_color = (255, int(60 + 100 * pulse), int(60 + 40 * pulse))
        else:
            timer_color = (255, 255, 255)
        timer_val_x = time_x + f.measure(time_label) // 2 - f.measure(timer_str) // 2
        f.render(surface, timer_str, timer_val_x, y2, timer_color)

        # ── Bottone pausa ‖ ───────────────────────────────────────────
        self._draw_pause_button(surface)

    def _draw_pause_button(self, surface):
        bx = self.pause_button_rect.x
        by = self.pause_button_rect.y
        bw = self._BTN_W
        bh = self._BTN_H

        btn_surf = pygame.Surface((bw, bh))
        btn_surf.fill((40, 40, 40))
        btn_surf.set_alpha(220)
        surface.blit(btn_surf, (bx, by))
        pygame.draw.rect(surface, (140, 140, 140), (bx, by, bw, bh), 1)

        bar_w = 3
        gap   = 2
        total = bar_w * 2 + gap
        bar_x = bx + (bw - total) // 2
        bar_y = by + 3
        bar_h = bh - 6
        pygame.draw.rect(surface, (200, 200, 200), (bar_x, bar_y, bar_w, bar_h))
        pygame.draw.rect(surface, (200, 200, 200),
                         (bar_x + bar_w + gap, bar_y, bar_w, bar_h))

    def draw_lives_coins(self, surface, mario):
        f = self._font
        f.render(surface, "x%d" % mario.lives, 4, BASE_HEIGHT - 12)
        f.render(surface, "x%s" % str(mario.coins).zfill(2),
                    BASE_WIDTH // 2, BASE_HEIGHT - 12, (255, 255, 80))
