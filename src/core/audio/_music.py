"""
_music.py — _MusicMixin: gestione BGM (play, stop, pause, stella, hurry).
"""
import os
import pygame
from ._paths import AUDIO_PATHS


class _MusicMixin:
    """Mixin: tutto ciò che riguarda la musica di sottofondo."""

    def play_music(self, key: str, loop: bool = True):
        from ..debug_logger import dbg
        if not self._enabled or self._muted:
            return
        if key == self._current_music:
            return
        path = AUDIO_PATHS.get(key)
        if not path or not os.path.exists(path):
            dbg("AudioMgr", "WARN musica '%s' non trovata" % key)
            return
        try:
            dbg("AudioMgr", "play_music: %s (era: %s)" % (key, self._current_music))
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self._music_volume)
            pygame.mixer.music.play(-1 if loop else 0)
            self._current_music = key
        except Exception as e:
            dbg("AudioMgr", "ERR musica '%s': %s" % (key, e))

    def stop_music(self):
        if self._enabled:
            pygame.mixer.music.stop()
        self._current_music = None

    def pause_music(self):
        if self._enabled:
            pygame.mixer.music.pause()

    def resume_music(self):
        """Riprende la musica dal punto esatto della pausa."""
        if self._enabled:
            pygame.mixer.music.unpause()

    def play_star_music(self, base_music: str):
        self._pre_star_music = base_music
        self.play_music("theme_star")

    def end_star_music(self):
        if self._pre_star_music:
            self._current_music = None
            bgm = self._pre_star_music
            self._pre_star_music = None   # reset PRIMA di play per evitare loop
            self.play_music(bgm)

    def toggle_mute(self):
        self._muted = not self._muted
        if self._enabled:
            pygame.mixer.music.set_volume(0.0 if self._muted else self._music_volume)

    def set_music_volume(self, vol: float):
        self._music_volume = max(0.0, min(1.0, vol))
        if self._enabled and not self._muted:
            pygame.mixer.music.set_volume(self._music_volume)
