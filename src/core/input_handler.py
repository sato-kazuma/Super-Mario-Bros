"""
input_handler.py — Gestione degli input da tastiera.

Mappa i tasti fisici ad azioni di gioco astratte e fornisce
state queries (pressed, held, just_released) per ogni azione.
"""

import pygame
from typing import Dict, Set


class Action:
    """Costanti per le azioni di gioco."""
    LEFT       = "left"
    RIGHT      = "right"
    JUMP       = "jump"
    RUN        = "run"       # Corsa — SHIFT (tenuto)
    FIRE       = "fire"      # Sparo pallina fuoco — Z o X (premuto)
    DOWN       = "down"      # Accucciamento
    PAUSE      = "pause"
    START      = "start"
    SELECT     = "select"
    # UI navigation
    UI_UP      = "ui_up"
    UI_DOWN    = "ui_down"
    UI_CONFIRM = "ui_confirm"
    UI_BACK    = "ui_back"


# Mapping di default (modificabile dall'utente)
#
#   Tasti consigliati stile NES:
#     FRECCE   → movimento
#     SPAZIO   → salto
#     SHIFT    → corsa
#     Z / X    → sparo (Fire Mario) e anche corsa, come il tasto B originale
#
DEFAULT_KEY_MAP: Dict[str, list] = {
    Action.LEFT:       [pygame.K_LEFT,  pygame.K_a],
    Action.RIGHT:      [pygame.K_RIGHT, pygame.K_d],
    Action.JUMP:       [pygame.K_SPACE, pygame.K_UP, pygame.K_w],
    Action.RUN:        [pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_z, pygame.K_x],
    Action.FIRE:       [pygame.K_z, pygame.K_x],        # just_pressed → sparo
    Action.DOWN:       [pygame.K_DOWN,  pygame.K_s],
    Action.PAUSE:      [pygame.K_ESCAPE, pygame.K_p],
    Action.START:      [pygame.K_RETURN, pygame.K_KP_ENTER],
    Action.SELECT:     [pygame.K_BACKSPACE],
    Action.UI_UP:      [pygame.K_UP,    pygame.K_w],
    Action.UI_DOWN:    [pygame.K_DOWN,  pygame.K_s],
    Action.UI_CONFIRM: [pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER],
    Action.UI_BACK:    [pygame.K_ESCAPE],
}


class InputHandler:
    """
    Gestisce lo stato di input per un singolo frame.

    Aggiornare chiamando update() all'inizio di ogni frame DOPO
    aver processato gli eventi pygame.
    """

    def __init__(self, key_map: Dict[str, list] = None):
        self._key_map = key_map or DEFAULT_KEY_MAP
        self._held: Set[str] = set()
        self._just_pressed: Set[str] = set()
        self._just_released: Set[str] = set()
        self._prev_held: Set[str] = set()

    def update(self, events: list):
        """
        Aggiorna lo stato degli input processando la lista di eventi pygame.
        Deve essere chiamato ogni frame.
        """
        self._prev_held = set(self._held)
        self._just_pressed.clear()
        self._just_released.clear()

        # Stato corrente dei tasti fisici
        keys = pygame.key.get_pressed()

        # Aggiorna held in base allo stato corrente
        self._held.clear()
        for action, key_list in self._key_map.items():
            if any(keys[k] for k in key_list):
                self._held.add(action)

        # just_pressed = ora tenuto ma prima no
        self._just_pressed = self._held - self._prev_held
        # just_released = prima tenuto ma ora no
        self._just_released = self._prev_held - self._held

    # ------------------------------------------------------------------
    # Query API
    # ------------------------------------------------------------------

    def is_held(self, action: str) -> bool:
        """True se il tasto per l'azione è tenuto premuto."""
        return action in self._held

    def just_pressed(self, action: str) -> bool:
        """True solo nel frame in cui il tasto è stato premuto."""
        return action in self._just_pressed

    def just_released(self, action: str) -> bool:
        """True solo nel frame in cui il tasto è stato rilasciato."""
        return action in self._just_released

    # Shortcuts semantici
    def moving_left(self)  -> bool: return self.is_held(Action.LEFT)
    def moving_right(self) -> bool: return self.is_held(Action.RIGHT)
    def jumping(self)      -> bool: return self.just_pressed(Action.JUMP)
    def holding_jump(self) -> bool: return self.is_held(Action.JUMP)
    def running(self)      -> bool: return self.is_held(Action.RUN)
    def firing(self)       -> bool: return self.just_pressed(Action.FIRE)
    def ducking(self)      -> bool: return self.is_held(Action.DOWN)
    def moving_down(self)  -> bool: return self.just_pressed(Action.DOWN)  # per warp tubi
    def pausing(self)      -> bool: return self.just_pressed(Action.PAUSE)
    def confirming(self)   -> bool: return self.just_pressed(Action.UI_CONFIRM)
    def going_back(self)   -> bool: return self.just_pressed(Action.UI_BACK)
    def backing(self)      -> bool: return self.just_pressed(Action.UI_BACK)   # alias
    def nav_up(self)       -> bool: return self.just_pressed(Action.UI_UP)
    def nav_down(self)     -> bool: return self.just_pressed(Action.UI_DOWN)
    def nav_left(self)     -> bool: return self.just_pressed(Action.LEFT)
    def nav_right(self)    -> bool: return self.just_pressed(Action.RIGHT)

    def remap(self, action: str, keys: list):
        """Permette di rimappare un'azione a runtime."""
        self._key_map[action] = keys
