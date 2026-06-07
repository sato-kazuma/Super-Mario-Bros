"""
level_select.py — Selezione livello a due livelli (Mondo → Livello).
"""
import pygame
from ...settings import BASE_WIDTH, BASE_HEIGHT
from ..hud import GameFont
from ._shared import _BgMixin


class LevelSelectScreen(_BgMixin):
    """Navigazione Mondo → Livello con sblocco progressivo."""

    ALL_LEVELS = [
        (1, 1), (1, 2), (1, 3), (1, 4),
        (2, 1), (2, 2), (2, 3), (2, 4),
        (3, 1), (3, 2), (3, 3), (3, 4),
    ]
    LEVELS_PER_WORLD = 4
    WORLDS           = [1, 2, 3]

    def __init__(self, assets):
        self._font     = GameFont(GameFont.SMALL)
        self._assets   = assets
        self._blink    = 0
        self._unlocked = 0
        self._records: dict = {}
        self._view      = "world"
        self._sel_world = 0
        self._sel_level = 0

    def reset(self):
        self._blink      = 0
        self._view       = "world"
        self._sel_world  = 0
        self._sel_level  = 0

    # ------------------------------------------------------------------
    # Sblocco
    # ------------------------------------------------------------------
    def _world_unlocked(self, wi: int) -> bool:
        return wi == 0 or self._unlocked >= wi * self.LEVELS_PER_WORLD

    def _level_flat(self, wi: int, li: int) -> int:
        return wi * self.LEVELS_PER_WORLD + li

    def _level_unlocked(self, wi: int, li: int) -> bool:
        return self._level_flat(wi, li) <= self._unlocked

    def set_unlocked(self, idx: int):
        self._unlocked = max(self._unlocked, idx)

    def apply_save_data(self, save_data: dict):
        for entry in save_data.get("unlocked_levels", []):
            w, l = entry[0], entry[1]
            for i, (aw, al) in enumerate(self.ALL_LEVELS):
                if aw == w and al == l:
                    self.set_unlocked(i)
                    break

    @property
    def unlocked_count(self) -> int:
        return self._unlocked + 1

    # ------------------------------------------------------------------
    # Record
    # ------------------------------------------------------------------
    def save_record(self, world: int, level: int, score: int, time: int):
        key  = (world, level)
        prev = self._records.get(key, {"score": 0, "time": 9999})
        self._records[key] = {
            "score": max(prev["score"], score),
            "time":  min(prev["time"], time),
        }

    def get_record(self, world: int, level: int) -> dict:
        return self._records.get((world, level), {})

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update(self, input_handler):
        self._blink = (self._blink + 1) % 60
        if self._view == "world":
            return self._update_world(input_handler)
        return self._update_level(input_handler)

    def _update_world(self, inp):
        n = len(self.WORLDS)
        if inp.nav_left():
            self._sel_world = max(0, self._sel_world - 1)
        if inp.nav_right():
            nw = self._sel_world + 1
            if nw < n and self._world_unlocked(nw):
                self._sel_world = nw
        if inp.confirming() and self._world_unlocked(self._sel_world):
            self._view = "level"
            self._sel_level = 0
        if inp.backing():
            return "back"
        return None

    def _update_level(self, inp):
        n = self.LEVELS_PER_WORLD
        if inp.nav_left():
            self._sel_level = max(0, self._sel_level - 1)
        if inp.nav_right():
            nl = self._sel_level + 1
            if nl < n and self._level_unlocked(self._sel_world, nl):
                self._sel_level = nl
        if inp.confirming() and self._level_unlocked(self._sel_world, self._sel_level):
            return (self.WORLDS[self._sel_world], self._sel_level + 1)
        if inp.backing():
            self._view = "world"
        return None

    def handle_click(self, nx: int, ny: int):
        if self._view == "world":
            for wi, rect in enumerate(getattr(self, "_world_rects", [])):
                if self._world_unlocked(wi) and rect.collidepoint(nx, ny):
                    self._sel_world = wi
                    self._view = "level"
                    self._sel_level = 0
                    return None
            back = getattr(self, "_back_rect", None)
            if back and back.collidepoint(nx, ny):
                return "back"
        else:
            for li, rect in enumerate(getattr(self, "_level_rects", [])):
                if self._level_unlocked(self._sel_world, li) and rect.collidepoint(nx, ny):
                    self._sel_level = li
                    return (self.WORLDS[self._sel_world], li + 1)
            back = getattr(self, "_back_rect", None)
            if back and back.collidepoint(nx, ny):
                self._view = "world"
        return None

    # ------------------------------------------------------------------
    # Draw
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface):
        self._draw_bg(surface, self._assets)
        if self._view == "world":
            self._draw_world_select(surface)
        else:
            self._draw_level_select(surface)

    def _cell(self, surface, cx, cy, cw, ch, locked, selected):
        if locked:
            pygame.draw.rect(surface, (25, 25, 25), (cx+2, cy+2, cw-4, ch-4))
            pygame.draw.rect(surface, (45, 45, 45), (cx+2, cy+2, cw-4, ch-4), 1)
        else:
            bg  = (160, 80, 10) if selected else (60, 50, 30)
            brd = (255, 200, 0) if selected else (100, 80, 40)
            if selected and self._blink > 45:
                bg = (200, 110, 20)
            pygame.draw.rect(surface, bg,  (cx+2, cy+2, cw-4, ch-4))
            pygame.draw.rect(surface, brd, (cx+2, cy+2, cw-4, ch-4), 1)

    def _draw_world_select(self, surface):
        f  = self._font
        lh = f.line_height()
        pw, ph = 220, 90
        px = (BASE_WIDTH - pw) // 2
        py = 18
        panel = pygame.Surface((pw, ph), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 185))
        surface.blit(panel, (px, py))
        f.render_centered(surface, "SELECT WORLD", py + 6, (255, 220, 0))
        cell_w, cell_h = 60, 44
        n  = len(self.WORLDS)
        ox = (BASE_WIDTH - n * cell_w) // 2
        oy = py + lh + 14
        self._world_rects = []
        for wi, w in enumerate(self.WORLDS):
            cx = ox + wi * cell_w
            self._world_rects.append(pygame.Rect(cx+2, oy+2, cell_w-4, cell_h-4))
            locked = not self._world_unlocked(wi)
            sel    = (wi == self._sel_world) and not locked
            self._cell(surface, cx, oy, cell_w, cell_h, locked, sel)
            if not locked:
                label = "W %d" % w
                lx = cx + (cell_w - f.measure(label)) // 2
                ly = oy + (cell_h - lh) // 2
                f.render(surface, label, lx, ly,
                         (255, 255, 255) if not sel else (255, 230, 80))
        back_str = "< BACK"
        bx = px + 4
        by = py + ph - lh - 4
        f.render(surface, back_str, bx, by, (160, 160, 160))
        self._back_rect = pygame.Rect(bx, by, f.measure(back_str), lh)

    def _draw_level_select(self, surface):
        f  = self._font
        lh = f.line_height()
        wi = self._sel_world
        w  = self.WORLDS[wi]
        pw, ph = 220, 90
        px = (BASE_WIDTH - pw) // 2
        py = 18
        panel = pygame.Surface((pw, ph), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 185))
        surface.blit(panel, (px, py))
        f.render_centered(surface, "WORLD %d" % w, py + 6, (255, 220, 0))
        n = self.LEVELS_PER_WORLD
        cell_w, cell_h = 48, 42
        ox = (BASE_WIDTH - n * cell_w) // 2
        oy = py + lh + 14
        self._level_rects = []
        for li in range(n):
            cx = ox + li * cell_w
            self._level_rects.append(pygame.Rect(cx+2, oy+2, cell_w-4, cell_h-4))
            locked = not self._level_unlocked(wi, li)
            sel    = (li == self._sel_level) and not locked
            self._cell(surface, cx, oy, cell_w, cell_h, locked, sel)
            if not locked:
                label = "%d-%d" % (w, li + 1)
                lx = cx + (cell_w - f.measure(label)) // 2
                ly = oy + (cell_h - lh) // 2 - 3
                f.render(surface, label, lx, ly,
                         (255, 255, 255) if not sel else (255, 230, 80))
                rec = self._records.get((w, li + 1))
                if rec:
                    rs = str(rec["score"]).zfill(5)
                    rx = cx + (cell_w - f.measure(rs)) // 2
                    f.render(surface, rs, rx, ly + lh + 1, (255, 220, 80))
        back_str = "< WORLDS"
        bx = px + 4
        by = py + ph - lh - 4
        f.render(surface, back_str, bx, by, (160, 160, 160))
        self._back_rect = pygame.Rect(bx, by, f.measure(back_str), lh)
