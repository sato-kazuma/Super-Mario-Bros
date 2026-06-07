"""
screen_manager.py — Gestione schermo, scaling e ridimensionamento finestra.

Il gioco usa una risoluzione base NES (256×240). Tutto il rendering avviene
su una superficie interna (base_surface), che viene poi scalata per riempire
la finestra corrente mantenendo il rapporto d'aspetto.
"""

import pygame
from ..settings import (
    BASE_WIDTH, BASE_HEIGHT, ASPECT_RATIO,
    DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT,
    MIN_SCALE, MAX_SCALE, FPS, WINDOW_TITLE
)


class ScreenManager:
    """
    Gestisce la finestra pygame, lo scaling e il ridimensionamento.

    Attributi pubblici principali:
        base_surface  : pygame.Surface — superficie NES 256×240 su cui si disegna
        window        : pygame.Surface — finestra reale (display)
        scale         : float — fattore di scala corrente
        offset_x/y    : int   — margini neri laterali/superiori (letterbox)
        win_w / win_h : int   — dimensioni correnti della finestra
    """

    def __init__(self):
        pygame.display.set_caption(WINDOW_TITLE)

        # Adatta la finestra alla risoluzione del monitor mantenendo proporzioni
        info = pygame.display.Info()
        screen_w = info.current_w or DEFAULT_WINDOW_WIDTH
        screen_h = info.current_h or DEFAULT_WINDOW_HEIGHT
        # Scala intera massima che si adatta allo schermo (con 40px di margine per taskbar)
        max_scale_x = (screen_w)      // BASE_WIDTH
        max_scale_y = (screen_h - 60) // BASE_HEIGHT
        best_scale  = max(1, min(max_scale_x, max_scale_y, MAX_SCALE))
        self.win_w  = BASE_WIDTH  * best_scale
        self.win_h  = BASE_HEIGHT * best_scale

        self.window = pygame.display.set_mode(
            (self.win_w, self.win_h),
            pygame.RESIZABLE
        )

        # Superficie base NES — tutto il gioco si disegna qui
        self.base_surface = pygame.Surface((BASE_WIDTH, BASE_HEIGHT))

        # Calcola lo scaling iniziale
        self._recalculate_scaling()

        self.clock = pygame.time.Clock()

    def _recalculate_scaling(self):
        """Ricalcola scala e offset letterbox in base alla finestra corrente."""
        scale_x = self.win_w / BASE_WIDTH
        scale_y = self.win_h / BASE_HEIGHT
        # Usa il minore per mantenere proporzioni; non limitare MAX_SCALE in fullscreen
        self.scale = min(scale_x, scale_y)
        self.scale = max(float(MIN_SCALE), self.scale)

        scaled_w = int(BASE_WIDTH  * self.scale)
        scaled_h = int(BASE_HEIGHT * self.scale)

        self.offset_x = (self.win_w - scaled_w) // 2
        self.offset_y = (self.win_h - scaled_h) // 2
        self._scaled_w = scaled_w
        self._scaled_h = scaled_h
        from .debug_logger import dbg
        dbg("Screen", f"win={self.win_w}x{self.win_h} scale={self.scale:.2f} "
                      f"scaled={scaled_w}x{scaled_h} offset=({self.offset_x},{self.offset_y})")

    def handle_resize(self, new_w: int, new_h: int):
        """Chiamato quando l'utente ridimensiona la finestra."""
        self.win_w = max(BASE_WIDTH, new_w)
        self.win_h = max(BASE_HEIGHT, new_h)
        self.window = pygame.display.set_mode(
            (self.win_w, self.win_h),
            pygame.RESIZABLE
        )
        self._recalculate_scaling()

    def begin_frame(self):
        """Pulisce la finestra con il nero (per i bordi letterbox)."""
        self.window.fill((0, 0, 0))

    def end_frame(self):
        """
        Scala la base_surface sulla finestra reale e aggiorna il display.
        Usa pygame.transform.scale per compatibilità massima tra PC.
        """
        scaled = pygame.transform.scale(
            self.base_surface,
            (self._scaled_w, self._scaled_h)
        )
        self.window.blit(scaled, (self.offset_x, self.offset_y))
        pygame.display.flip()
        self.clock.tick(FPS)

    def screen_to_world(self, screen_pos: tuple) -> tuple:
        """Converte coordinate schermo reale → coordinate base NES."""
        sx, sy = screen_pos
        wx = (sx - self.offset_x) / self.scale
        wy = (sy - self.offset_y) / self.scale
        return (wx, wy)

    @property
    def delta_time(self) -> float:
        return self.clock.get_time()

    @property
    def actual_fps(self) -> float:
        return self.clock.get_fps()
