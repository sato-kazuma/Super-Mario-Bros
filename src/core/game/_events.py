"""
_events.py — _EventsMixin: gestione eventi, click, pause.
"""
import pygame
from ...settings import GameState
from ..debug_logger import dbg
from ...entities.mario import Mario


class _EventsMixin:
    """Mixin per GameManager: eventi SDL, click mouse, handler risultati schermate."""

    def _process_events(self) -> list:
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                self._running = False
            elif event.type == pygame.VIDEORESIZE:
                self._screen.handle_resize(event.w, event.h)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    self._audio.toggle_mute()
                elif event.key == pygame.K_F5:
                    self._hard_reset()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                nx, ny = self._screen.screen_to_world(event.pos)
                self._handle_mouse_click(int(nx), int(ny))
        return events

    def _handle_mouse_click(self, nx, ny):
        if self._state == GameState.PLAYING:
            btn = getattr(self._hud, "pause_button_rect", None)
            if btn and btn.collidepoint(nx, ny):
                self._trigger_pause()
        elif self._state == GameState.MENU:
            result = self._menu.handle_click(nx, ny)
            if result is not None:
                self._handle_menu_result(result)
        elif self._state == GameState.OPTIONS:
            result = self._options.handle_click(nx, ny)
            if result is not None:
                self._handle_options_result(result)
        elif self._state == GameState.LEVEL_SELECT:
            result = self._levelselect.handle_click(nx, ny)
            if result is not None:
                self._handle_levelselect_result(result)
        elif self._state == GameState.PAUSED:
            result = self._pause_ovl.handle_click(nx, ny)
            if result is not None:
                self._handle_pause_result(result)
        elif self._state == GameState.WORLD_CLEAR:
            result = self._worldclear.handle_click(nx, ny)
            if result is not None:
                self._handle_worldclear_result(result)
        elif self._state == GameState.GAME_OVER:
            self._audio.stop_music()
            self._audio.play_music("theme_title")
            self._state = GameState.MENU

    def _handle_menu_result(self, result):
        if result == GameState.LEVEL_SELECT:
            self._levelselect.reset()
            self._state = GameState.LEVEL_SELECT
        elif result == GameState.OPTIONS:
            self._options.reset()
            self._state = GameState.OPTIONS
        elif result == "quit":
            self._running = False

    def _handle_options_result(self, result):
        if result == "back":
            prev = getattr(self, "_pre_pause_state", GameState.MENU)
            self._state = prev
            self._pre_pause_state = GameState.MENU

    def _handle_levelselect_result(self, result):
        if result == "back":
            self._state = GameState.MENU
        elif isinstance(result, tuple):
            world, level = result
            self._current_world = world
            self._current_level = level
            self._mario = Mario(0, 0)
            self._mario.lives = 3
            self._mario.score = 0
            self._mario.coins = 0
            self._go_to_transition()

    def _handle_pause_result(self, result):
        if result == "resume":
            dbg("Game", "pausa rimossa, ripresa gioco")
            self._audio.unpause_sfx()
            self._audio.resume_music()
            self._state = GameState.PLAYING
        elif result == "options":
            self._options.reset()
            self._pre_pause_state = GameState.PAUSED
            self._state = GameState.OPTIONS
        elif result == "menu":
            self._audio.stop_music()
            self._audio.play_music("theme_title")
            self._state = GameState.MENU

    def _handle_worldclear_result(self, result):
        if result == "next":
            self._audio.stop_music()
            self._preserve_mario_state = True
            nw, nl = self._next_world_level(self._current_world, self._current_level)
            self._current_world = nw
            self._current_level = nl
            self._go_to_transition()
        elif result == "menu":
            self._audio.stop_music()
            self._audio.play_music("theme_title")
            self._state = GameState.MENU

    def _trigger_pause(self):
        dbg("Game", "pausa attivata (stato precedente: %s)" % self._state)
        self._audio.play_pause_jingle()
        self._audio.pause_sfx()
        self._audio.pause_music()
        self._state = GameState.PAUSED
