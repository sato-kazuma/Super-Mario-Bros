"""
goomba.py — Goomba: nemico base che cammina e muore se schiacciato.
"""

import pygame
from ..base_entity import BaseEntity, AnimationState
from ...core.physics import PhysicsEngine
from ...core.asset_manager import AssetManager
from ...settings import ENEMY_WALK_SPEED, SCORE_GOOMBA_STOMP


class Goomba(BaseEntity):
    """
    Nemico base: cammina orizzontalmente, muore se schiacciato.
    Si inverte di direzione se colpisce un muro.
    """

    WIDTH  = 14
    HEIGHT = 14
    SQUISH_DURATION = 20   # frame da schiacciato prima di sparire

    def __init__(self, x: float, y: float, direction: int = -1):
        super().__init__(x, y)
        self._physics     = PhysicsEngine()
        self.direction    = direction
        self.body.vel[0]  = ENEMY_WALK_SPEED * direction
        self.facing_right = direction > 0
        self._squished    = False
        self._squish_timer = 0
        self.score_value  = SCORE_GOOMBA_STOMP
        self._setup_animations()

    def _setup_animations(self):
        a = AssetManager()
        self._animations["walk"] = AnimationState(
            [a.get_sprite("goomba", "walk1"), a.get_sprite("goomba", "walk2")],
            fps=6.0
        )
        self._animations["squished"] = AnimationState(
            [a.get_sprite("goomba", "squished")], fps=1.0, loop=False
        )

    def _get_anim_key(self) -> str:
        return "squished" if self._squished else "walk"

    def update(self, dt: float, solid_rects, **kwargs):
        if not self.alive:
            self._squish_timer -= 1
            self._update_animation(dt)
            if self._squish_timer <= 0:
                self.to_remove = True
            return

        self._physics.apply_gravity(self.body)
        result = self._physics.move_and_collide(self.body, solid_rects)

        if result.hit_left or result.hit_right:
            self.direction *= -1
            self.body.vel[0] = ENEMY_WALK_SPEED * self.direction
            self.facing_right = self.direction > 0

        self._update_animation(dt)

    def stomp(self):
        """Mario schiaccia il Goomba."""
        self._squished     = True
        self.alive         = False
        self._squish_timer = self.SQUISH_DURATION
        self.body.vel      = [0.0, 0.0]
        self.body.affected_by_gravity = False

    def draw(self, surface: pygame.Surface, camera):
        """Bottom-align: Goomba sprite è 16px, AABB è 14px."""
        sprite = self.current_sprite
        if sprite is None:
            return
        sx, sy = camera.world_to_screen(self.body.x, self.body.y)
        off_x = (sprite.get_width()  - self.body.aabb.w) // 2
        off_y =  sprite.get_height() - self.body.aabb.h
        surface.blit(sprite, (int(sx) - off_x, int(sy) - off_y))

    def hit_by_fireball(self):
        self.stomp()
