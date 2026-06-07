"""mushroom.py — Fungo rosso (small→big) e fungo verde (1UP)."""

import pygame
from ..base_entity import BaseEntity, AnimationState
from ...core.physics import PhysicsEngine
from ...core.asset_manager import AssetManager
from ...core.audio_manager import AudioManager
from ...settings import TILE_SIZE, GRAVITY


class Mushroom(BaseEntity):
    """Fungo rosso: fa crescere Mario."""

    WIDTH  = 14
    HEIGHT = 14

    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self._physics  = PhysicsEngine()
        self.direction = 1
        self.body.vel[0] = 1.5
        self._emerged  = False
        self._emerge_y = y - TILE_SIZE
        self._start_y  = y
        self._setup_animations()

    def _setup_animations(self):
        a = AssetManager()
        self._animations["idle"] = AnimationState(
            [a.get_sprite("items", "mushroom_red")], fps=1
        )

    def _get_anim_key(self) -> str:
        return "idle"

    def update(self, dt: float, solid_rects=None, **kwargs):
        if not self._emerged:
            self.body.pos[1] -= 1.0
            self.body.update_aabb()
            if self.body.y <= self._emerge_y:
                self.body.pos[1] = self._emerge_y
                self._emerged = True
            self._update_animation(dt)
            return

        self._physics.apply_gravity(self.body)
        if solid_rects:
            result = self._physics.move_and_collide(self.body, solid_rects)
            if result.hit_left or result.hit_right:
                self.direction *= -1
                self.body.vel[0] = 1.5 * self.direction
        else:
            self.body.pos[0] += 1.5 * self.direction
            self.body.pos[1] = min(self.body.pos[1] + GRAVITY,
                                   self._start_y + TILE_SIZE * 5)
            self.body.update_aabb()
        self._update_animation(dt)

    def collect(self, mario):
        if not self._emerged:
            # Il fungo sta ancora emergendo dal blocco: Mario è sotto il blocco
            # e la AABB del fungo si sovrappone temporaneamente → ignora
            return
        from ..mario import MarioState
        AudioManager().powerup("mushroom")
        if mario.mario_state != MarioState.SMALL:
            mario.combo_hit()
        else:
            mario.grow()
            mario.add_score(1000)
        self.to_remove = True


class Mushroom1UP(Mushroom):
    """Fungo verde: vita extra."""

    def _setup_animations(self):
        a = AssetManager()
        self._animations["idle"] = AnimationState(
            [a.get_sprite("items", "mushroom_1up")], fps=1
        )

    def collect(self, mario):
        if not self._emerged:
            return   # ignora durante l'emergenza dal blocco
        AudioManager().one_up()
        mario.lives += 1
        self.to_remove = True
