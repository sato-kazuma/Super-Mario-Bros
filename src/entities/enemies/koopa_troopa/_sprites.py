"""
_sprites.py — _SpritesMixin: caricamento animazioni per KoopaTroopa.
"""
import os
import pygame
from ....settings import ASSETS_DIR, TILE_SIZE
from ...base_entity import AnimationState


class _SpritesMixin:
    """Mixin: tutto il caricamento sprite per KoopaTroopa."""

    SHELL_H = 12

    def _load_img(self, rel: str, size=None) -> pygame.Surface:
        p = os.path.join(ASSETS_DIR, "sprites", "enemies", "koopa", rel)
        if os.path.isfile(p):
            try:
                surf = pygame.image.load(p).convert_alpha()
                if size:
                    surf = pygame.transform.scale(surf, size)
                return surf
            except Exception:
                pass
        w, h = size if size else (TILE_SIZE, TILE_SIZE)
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        s.fill((0, 160, 80, 200) if self.color == "green" else (200, 60, 60, 200))
        return s

    def _setup_animations(self):
        ts = TILE_SIZE
        if self.color == "green":
            r1 = self._try_walk_sprite("ground/green_koopa/right", ts, frame=0)
            r2 = self._try_walk_sprite("ground/green_koopa/right", ts, frame=1)
            if r1 is None:
                r1, r2 = self._walk_from_sheet(ts)
            l1 = self._try_walk_sprite("ground/green_koopa/left", ts, frame=0)
            l2 = self._try_walk_sprite("ground/green_koopa/left", ts, frame=1)
            if l1 is None:
                l1 = pygame.transform.flip(r1, True, False)
                l2 = pygame.transform.flip(r2, True, False)
            shell      = self._load_img("ground/green_koopa/green_koopa_about_to_emerge.png",
                                        (ts, self.SHELL_H))
            idle_f1, idle_f2 = self._idle_sheet_frames(ts)
        else:
            r1 = self._load_img("ground/red_koopa/right/red_koopa_anim_1_right.png", (ts, ts))
            r2 = self._load_img("ground/red_koopa/right/red_koopa_anim_2_right.png", (ts, ts))
            l1 = pygame.transform.flip(r1, True, False)
            l2 = pygame.transform.flip(r2, True, False)
            shell   = pygame.transform.scale(r1.copy(), (ts, self.SHELL_H))
            idle_f1 = r1
            idle_f2 = r2

        self._animations["walk_r"] = AnimationState([r1, r2],           fps=6)
        self._animations["walk_l"] = AnimationState([l1, l2],           fps=6)
        self._animations["shell"]  = AnimationState([shell],            fps=1)
        self._animations["idle"]   = AnimationState([idle_f1, idle_f2], fps=5)
        self._animations["emerge"] = AnimationState(
            [shell, idle_f1, shell, idle_f2], fps=5)

    def _try_walk_sprite(self, rel_dir: str, ts: int, frame: int = 0):
        d = os.path.join(ASSETS_DIR, "sprites", "enemies", "koopa", rel_dir)
        if not os.path.isdir(d):
            return None
        pngs = sorted(f for f in os.listdir(d) if f.endswith(".png"))
        if not pngs:
            return None
        p = os.path.join(d, pngs[frame % len(pngs)])
        try:
            surf = pygame.image.load(p).convert_alpha()
            return pygame.transform.scale(surf, (ts, ts))
        except Exception:
            return None

    def _walk_from_sheet(self, ts: int):
        path = os.path.join(ASSETS_DIR, "sprites", "enemies", "koopa",
                            "ground", "green_koopa", "green_koopa_idle_spritesheet.png")
        try:
            sheet = pygame.image.load(path).convert_alpha()
            f1 = pygame.Surface((16, 15), pygame.SRCALPHA)
            f1.blit(sheet, (0, 0), (0, 0, 16, 15))
            f2 = pygame.Surface((16, 15), pygame.SRCALPHA)
            f2.blit(sheet, (0, 0), (16, 0, 16, 15))
            return (pygame.transform.scale(f1, (ts, ts)),
                    pygame.transform.scale(f2, (ts, ts)))
        except Exception:
            fb = pygame.Surface((ts, ts), pygame.SRCALPHA)
            fb.fill((0, 160, 80, 200))
            return fb, fb

    def _idle_sheet_frames(self, ts: int):
        return self._walk_from_sheet(ts)
