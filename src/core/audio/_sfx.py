"""
_sfx.py — _SfxMixin: gestione Sound Effects.
"""
import os
import random
import pygame
from ._paths import AUDIO_PATHS, SFX_DIR


class _SfxMixin:
    """Mixin: caricamento e riproduzione SFX."""

    def _load_sounds(self):
        if not self._enabled:
            return
        loaded  = 0
        missing = []
        for name, path in AUDIO_PATHS.items():
            if not name.startswith("sfx_"):
                continue
            if not os.path.exists(path):
                missing.append(name)
                continue
            try:
                snd = pygame.mixer.Sound(path)
                snd.set_volume(self._sfx_volume)
                self._sounds[name] = snd
                loaded += 1
            except Exception as e:
                from ..debug_logger import dbg
                dbg("AudioMgr", "WARN SFX '%s': %s" % (name, e))
        from ..debug_logger import dbg
        dbg("AudioMgr", "SFX caricati: %d, mancanti: %d" % (loaded, len(missing)))
        if missing:
            dbg("AudioMgr", "SFX mancanti: %s" % missing)

    def pause_sfx(self):
        if self._enabled:
            from ..debug_logger import dbg
            dbg("AudioMgr", "pause_sfx: tutti i canali SFX in pausa")
            pygame.mixer.pause()

    def unpause_sfx(self):
        if self._enabled:
            from ..debug_logger import dbg
            dbg("AudioMgr", "unpause_sfx: canali SFX ripresi")
            pygame.mixer.unpause()

    def stop_all_sfx(self):
        if self._enabled:
            from ..debug_logger import dbg
            dbg("AudioMgr", "stop_all_sfx: tutti i canali SFX fermati")
            pygame.mixer.stop()

    def play_sfx(self, key: str):
        if not self._enabled or self._muted:
            return
        snd = self._sounds.get(key)
        if snd:
            snd.play()

    def play_random_sfx(self):
        """SFX casuale da powerups/ — usato nella preview opzioni."""
        if not self._enabled or self._muted:
            return
        powerups_dir = os.path.join(SFX_DIR, "powerups")
        candidates = [
            k for k in self._sounds
            if self._sounds[k] and AUDIO_PATHS.get(k, "").startswith(powerups_dir)
        ]
        if candidates:
            self.play_sfx(random.choice(candidates))

    def set_sfx_volume(self, vol: float):
        self._sfx_volume = max(0.0, min(1.0, vol))
        for s in self._sounds.values():
            if s:
                s.set_volume(self._sfx_volume)

    # --- shortcut methods ---
    def jump(self, big: bool = False):   self.play_sfx("sfx_jump_big" if big else "sfx_jump")
    def coin(self):                       self.play_sfx("sfx_coin")
    def stomp(self):                      self.play_sfx("sfx_stomp")
    def kick(self):                       self.play_sfx("sfx_stomp")
    def fireball(self):                   self.play_sfx("sfx_fireball")
    def die(self):                        self.play_sfx("sfx_die")
    def one_up(self):                     self.play_sfx("sfx_1up")
    def pipe(self):                       self.play_sfx("sfx_pipe")
    def block_destroyed(self):            self.play_sfx("sfx_brick_bump")
    def brick_bump(self):                 self.play_sfx("sfx_brick_bump")
    def goal_flag(self):                  self.play_sfx("sfx_goal_flag")
    def grow(self):                       self.play_sfx("sfx_grow")
    def shrink(self):                     self.play_sfx("sfx_shrink")
    def shell_wall(self):                 self.play_sfx("sfx_shell_wall")
    def powerup_emerge(self):             self.play_sfx("sfx_powerup_emerge")
    def gameover_sfx(self):              self.play_sfx("sfx_gameover")
    def play_pause_jingle(self):          self.play_sfx("sfx_pause")

    def powerup(self, kind: str = "mushroom"):
        sfx_map = {
            "mushroom": "sfx_powerup_mushroom",
            "flower":   "sfx_powerup_mushroom",
            "star":     "sfx_powerup_star",
        }
        self.play_sfx(sfx_map.get(kind, "sfx_powerup_mushroom"))
