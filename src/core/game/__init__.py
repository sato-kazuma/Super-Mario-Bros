"""
game/__init__.py — GameManager: orchestratore principale.
Usa tre mixin per tenere le responsabilità separate:
  _EventsMixin  → eventi SDL, click, handler risultati
  _FlowMixin    → begin_level, morte, completamento, warp
  _PlayingMixin → update/draw di tutti gli stati
"""
import sys
import pygame

from ...settings import GameState
from ..screen_manager import ScreenManager
from ..asset_manager  import AssetManager
from ..audio_manager  import AudioManager
from ..input_handler  import InputHandler
from ..camera         import Camera
from ...world.level_manager import LevelManager
from ...entities.mario import Mario
from ...ui.hud import HUD
from ...ui.screens import (
    MainMenu, WorldTransition, GameOverScreen,
    WorldClearScreen, TimeUpScreen, PauseOverlay,
    OptionsScreen, LevelSelectScreen,
)
from ...world.levels import get_next_level
from ..debug_logger import dbg, section, close as close_log
from ..save_manager import load_save, write_save, unlock_level, is_unlocked

from ._events  import _EventsMixin
from ._flow    import _FlowMixin
from ._playing import _PlayingMixin


class GameManager(_EventsMixin, _FlowMixin, _PlayingMixin):
    """
    Orchestratore principale del gioco.
    Mantiene lo stato e delega alle classi mixin:
      - _EventsMixin  : eventi e handler UI
      - _FlowMixin    : transizioni di livello
      - _PlayingMixin : update e draw per stato
    """

    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 2, 256)
        pygame.init()

        self._screen = ScreenManager()
        self._assets = AssetManager()
        self._audio  = AudioManager()
        self._input  = InputHandler()

        self._assets.load_all()
        self._audio.initialize()

        self._level_mgr = LevelManager()
        self._hud       = HUD()

        self._menu        = MainMenu(self._assets)
        self._transition  = WorldTransition()
        self._gameover    = GameOverScreen()
        self._worldclear  = WorldClearScreen()
        self._timeup      = TimeUpScreen()
        self._pause_ovl   = PauseOverlay(self._assets)
        self._options     = OptionsScreen(self._assets, self._audio)
        self._levelselect = LevelSelectScreen(self._assets)

        self._state   = GameState.MENU
        self._running = True

        self._mario:      Mario  = None
        self._camera:     Camera = None
        self._current_world  = 1
        self._current_level  = 1
        self._fireballs:  list = []
        self._hurry_triggered:      bool = False
        self._star_music_on:        bool = False
        self._current_bgm:          str  = "theme_overworld"
        self._pre_pause_state            = GameState.MENU
        self._preserve_mario_state: bool = False

        self._save_data = load_save()
        dbg("Game", "save caricato: last=%d-%d unlocked=%d" % (
            self._save_data["last_world"], self._save_data["last_level"],
            len(self._save_data["unlocked_levels"])))
        self._levelselect.apply_save_data(self._save_data)

        self._audio.play_music("theme_title")

    def run(self):
        while self._running:
            events = self._process_events()
            self._input.update(events)
            self._screen.begin_frame()
            self._update()
            self._draw()
            self._screen.end_frame()
        close_log()
        pygame.quit()
        sys.exit()
