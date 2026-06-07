"""
blooper.py — Blooper: calamaro dei livelli acquatici.

Si muove verso Mario con movimenti a scatti verticali.
Non ha gravità. Può essere schiacciato o colpito da fuoco.
"""

import os
import pygame
from ..base_entity import BaseEntity, AnimationState
from ...settings import ASSETS_DIR


class Blooper(BaseEntity):
    """
    Blooper: calamaro che nuota verso Mario.
    Pattern: scende veloce, poi risale lentamente (ciclo).
    """

    WIDTH  = 12
    HEIGHT = 16

    DEATH_DURATION = 30
    PHASE_DOWN_FRAMES  = 40
    PHASE_UP_FRAMES    = 60

    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self.body.affected_by_gravity = False
        self.score_value = 200
        self._dying       = False
        self._death_timer = 0
        self._phase       = "down"
        self._phase_timer = self.PHASE_DOWN_FRAMES
        self._target_x    = x    # aggiornato dall'esterno o da LevelManager
        self._setup_animations()

    def _load_sprite(self, fname: str) -> pygame.Surface:
        path = os.path.join(ASSETS_DIR, "sprites", "enemies", "squid", fname)
        try:
            return pygame.image.load(path).convert_alpha()
        except Exception:
            s = pygame.Surface((16, 18), pygame.SRCALPHA)
            s.fill((150, 80, 200, 220))
            return s

    def _setup_animations(self):
        f1 = self._load_sprite("squid_animation_1.png")
        f2 = self._load_sprite("squid_animation_2.png")
        self._animations["swim"]      = AnimationState([f1, f2], fps=4)
        self._animations["swim_open"] = AnimationState([f2, f1], fps=4)
        self._animations["die"]       = AnimationState([f1], fps=1, loop=False)

    def _get_anim_key(self) -> str:
        if self._dying:
            return "die"
        return "swim" if self._phase == "down" else "swim_open"

    def set_target_x(self, tx: float):
        """Aggiorna la posizione X target (es. posizione di Mario)."""
        self._target_x = tx

    def update(self, dt: float, solid_rects=None, mario=None, **kwargs):
        if self._dying:
            self._death_timer -= 1
            if self._death_timer <= 0:
                self.to_remove = True
            self._update_animation(dt)
            return

        self._phase_timer -= 1

        if self._phase == "down":
            # Scende veloce verso Mario
            self.body.pos[1] += 2.5
            # Si sposta orizzontalmente verso Mario
            dx = self._target_x - self.body.x
            if abs(dx) > 2:
                self.body.pos[0] += 1.5 * (1 if dx > 0 else -1)
            self.facing_right = dx > 0
            if self._phase_timer <= 0:
                self._phase       = "up"
                self._phase_timer = self.PHASE_UP_FRAMES
        else:
            # Risale lentamente
            self.body.pos[1] -= 1.0
            if self._phase_timer <= 0:
                self._phase       = "down"
                self._phase_timer = self.PHASE_DOWN_FRAMES

        self.body.update_aabb()
        self._update_animation(dt)

    def stomp(self):
        if not self._dying:
            self.alive        = False
            self._dying       = True
            self._death_timer = self.DEATH_DURATION
            self.body.vel     = [0.0, 0.0]

    def hit_by_fireball(self):
        self.stomp()

    def draw(self, surface: pygame.Surface, camera):
        sprite = self.current_sprite
        if sprite is None:
            return
        sx, sy = camera.world_to_screen(self.body.x, self.body.y)
        if not self.facing_right:
            sprite = pygame.transform.flip(sprite, True, False)
        surface.blit(sprite, (int(sx), int(sy)))
