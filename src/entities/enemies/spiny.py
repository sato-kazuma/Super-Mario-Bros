"""
spiny.py — Spiny: nemico con aculei, NON può essere schiacciato.

Cammina come un Goomba ma stomparlo danneggia Mario.
Solo le palle di fuoco (e la stella) lo eliminano.
"""

import os
import pygame
from ..base_entity import BaseEntity, AnimationState
from ...core.physics import PhysicsEngine
from ...settings import ENEMY_WALK_SPEED, ASSETS_DIR


class Spiny(BaseEntity):
    """
    Spiny: cammina lentamente, schiacciarlo danneggia Mario.
    Ucciso solo da: palla di fuoco, stella, guscio Koopa.
    """

    WIDTH  = 14
    HEIGHT = 14
    DEATH_DURATION = 30

    def __init__(self, x: float, y: float, direction: int = -1):
        super().__init__(x, y)
        self._physics     = PhysicsEngine()
        self.direction    = direction
        self.body.vel[0]  = ENEMY_WALK_SPEED * direction
        self.facing_right = direction > 0
        self.score_value  = 200
        self._dying       = False
        self._death_timer = 0
        self._setup_animations()

    def _load_sprite(self, rel_path: str) -> pygame.Surface:
        path = os.path.join(ASSETS_DIR, "sprites", "enemies", "spiny", rel_path)
        try:
            return pygame.image.load(path).convert_alpha()
        except Exception:
            s = pygame.Surface((16, 16), pygame.SRCALPHA)
            s.fill((180, 50, 50, 220))
            return s

    def _setup_animations(self):
        r1 = self._load_sprite("right/spiny_animation1_right.png")
        r2 = self._load_sprite("right/spiny_animation2_right.png")
        self._animations["walk_r"] = AnimationState([r1, r2], fps=6)
        self._animations["walk_l"] = AnimationState(
            [pygame.transform.flip(r1, True, False),
             pygame.transform.flip(r2, True, False)], fps=6)
        # Morte: rimane fermo (aculei) come il Goomba schiacciato
        self._animations["die"] = AnimationState([r1], fps=1, loop=False)

    def _get_anim_key(self) -> str:
        if self._dying:
            return "die"
        return "walk_r" if self.facing_right else "walk_l"

    def update(self, dt: float, solid_rects, **kwargs):
        if self._dying:
            self._death_timer -= 1
            if self._death_timer <= 0:
                self.to_remove = True
            self._update_animation(dt)
            return

        self._physics.apply_gravity(self.body)
        result = self._physics.move_and_collide(self.body, solid_rects)

        if result.hit_left or result.hit_right:
            self.direction *= -1
            self.body.vel[0] = ENEMY_WALK_SPEED * self.direction
            self.facing_right = self.direction > 0

        self._update_animation(dt)

    def stomp(self):
        """Schiacciare uno Spiny danneggia Mario — non fare nulla qui,
        la gestione è in LevelManager._check_mario_enemy."""
        pass  # Spiny non viene ucciso dallo stomp

    def hit_by_fireball(self):
        """Ucciso da palla di fuoco / stella / guscio."""
        if not self._dying:
            self._dying       = True
            self.alive        = False
            self._death_timer = self.DEATH_DURATION
            self.body.vel     = [0.0, -5.0]
            self.body.affected_by_gravity = False

    def draw(self, surface: pygame.Surface, camera):
        sprite = self.current_sprite
        if sprite is None:
            return
        sx, sy = camera.world_to_screen(self.body.x, self.body.y)
        sy += (self.body.aabb.h - sprite.get_height())
        off_x = (sprite.get_width()  - self.body.aabb.w) // 2
        off_y =  sprite.get_height() - self.body.aabb.h
        surface.blit(sprite, (int(sx) - off_x, int(sy) - off_y))
