"""
koopa_troopa/__init__.py — KoopaTroopa: tartaruga verde/rossa.

Meccanica:
  WALK → stomp → SHELL_IDLE (3s) → EMERGE_WARN (1s) → WALK
  SHELL_IDLE → stomp → DEAD
  SHELL_IDLE → kick  → SHELL_ROLL
  SHELL_ROLL → stomp → SHELL_IDLE
"""
import pygame
from ...base_entity import BaseEntity
from ....core.physics import PhysicsEngine
from ....core.audio_manager import AudioManager
from ....core.debug_logger import dbg
from ....settings import (
    ENEMY_WALK_SPEED, SHELL_KICK_SPEED, TILE_SIZE,
    SCORE_KOOPA_STOMP, SCORE_KOOPA_SHELL,
)
from ._state   import _State, SHELL_IDLE_FRAMES, EMERGE_WARN_FRAMES, MAX_BOUNCES
from ._sprites import _SpritesMixin


class KoopaTroopa(_SpritesMixin, BaseEntity):

    WIDTH  = 14
    HEIGHT = 16
    SHELL_H = 12

    def __init__(self, x: float, y: float, color: str = "green"):
        self.color    = color
        self._physics = PhysicsEngine()
        super().__init__(x, y)

        self.direction       = -1
        self.body.vel[0]     = ENEMY_WALK_SPEED * self.direction
        self.facing_right    = False
        self._walk_direction = -1

        self._state       = _State.WALK
        self._state_timer = 0
        self._bounces     = 0
        self.score_value  = SCORE_KOOPA_STOMP

        self.in_shell     = False
        self.shell_moving = False
        self.shell_vel    = 0.0

    def _get_anim_key(self) -> str:
        if self._state == _State.WALK:
            return "walk_r" if self.facing_right else "walk_l"
        if self._state in (_State.SHELL_IDLE, _State.SHELL_ROLL):
            return "shell"
        if self._state == _State.EMERGE_WARN:
            return "emerge"
        return "shell"

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------

    def update(self, dt: float, solid_rects=None, **kwargs):
        if self._state == _State.DEAD:
            self.to_remove = True
            return
        sr = solid_rects or []
        if   self._state == _State.WALK:        self._update_walk(sr)
        elif self._state == _State.SHELL_IDLE:  self._update_shell_idle()
        elif self._state == _State.EMERGE_WARN: self._update_emerge_warn()
        elif self._state == _State.SHELL_ROLL:  self._update_shell_roll(sr)
        self._update_animation(dt)
        self._sync_flags()

    def _update_walk(self, solid_rects):
        self._physics.apply_gravity(self.body)
        result = self._physics.move_and_collide(self.body, solid_rects)
        if result.hit_left or result.hit_right:
            self.direction   *= -1
            self.body.vel[0]  = ENEMY_WALK_SPEED * self.direction
            self.facing_right = self.direction > 0
        if self.color == "red" and self.body.on_ground:
            self._check_cliff(solid_rects)
        if self.body.y > 500:
            self.to_remove = True
            self._state = _State.DEAD

    def _check_cliff(self, solid_rects):
        px = (self.body.x + self.body.aabb.w + 2
              if self.direction > 0 else self.body.x - 2)
        py = self.body.y + self.body.aabb.h + 4
        probe = pygame.Rect(int(px), int(py), 4, 4)
        if not any(probe.colliderect(r) for r, _, _ in solid_rects):
            self.direction   *= -1
            self.body.vel[0]  = ENEMY_WALK_SPEED * self.direction
            self.facing_right = self.direction > 0

    def _update_shell_idle(self):
        self._state_timer -= 1
        if self._state_timer <= 0:
            self._enter_emerge_warn()

    def _enter_emerge_warn(self):
        self._state       = _State.EMERGE_WARN
        self._state_timer = EMERGE_WARN_FRAMES
        self.body.aabb.h  = self.HEIGHT
        self.body.pos[1] -= (self.HEIGHT - self.SHELL_H)
        self.body.update_aabb()

    def _update_emerge_warn(self):
        self._state_timer -= 1
        if self._state_timer <= 0:
            self._emerge()

    def _emerge(self):
        self.direction    = self._walk_direction
        self.facing_right = self.direction > 0
        self.body.vel[0]  = ENEMY_WALK_SPEED * self.direction
        self._state       = _State.WALK
        self._state_timer = 0
        self._bounces     = 0
        self.alive        = True
        self.score_value  = SCORE_KOOPA_STOMP

    def _update_shell_roll(self, solid_rects):
        self.body.vel[0] = self.shell_vel
        self._physics.apply_gravity(self.body)
        result = self._physics.move_and_collide(self.body, solid_rects)
        if result.hit_left or result.hit_right:
            self.shell_vel *= -1
            self._bounces  += 1
            dbg("KoopaTroopa", "shell rimbalzo #%d parete=%s vel=%.1f" % (
                self._bounces, "SX" if result.hit_left else "DX", self.shell_vel))
            AudioManager().shell_wall()
            if self._bounces >= MAX_BOUNCES:
                self._state    = _State.DEAD
                self.to_remove = True
                return
        if self.body.y > 500:
            self._state    = _State.DEAD
            self.to_remove = True

    def _sync_flags(self):
        self.in_shell     = self._state in (_State.SHELL_IDLE,
                                             _State.EMERGE_WARN,
                                             _State.SHELL_ROLL)
        self.shell_moving = self._state == _State.SHELL_ROLL
        if not self.shell_moving:
            self.shell_vel = 0.0

    # ------------------------------------------------------------------
    # Interazioni
    # ------------------------------------------------------------------

    def stomp(self):
        if self._state == _State.WALK:
            self._walk_direction = self.direction
            self._state       = _State.SHELL_IDLE
            self._state_timer = SHELL_IDLE_FRAMES
            self._bounces     = 0
            self.body.vel[0]  = 0.0
            old_h             = self.body.aabb.h
            self.body.aabb.h  = self.SHELL_H
            self.body.pos[1] += (old_h - self.SHELL_H)
            self.body.update_aabb()
            self.score_value  = SCORE_KOOPA_STOMP

        elif self._state == _State.SHELL_IDLE:
            self.alive     = False
            self.to_remove = True
            self._state    = _State.DEAD

        elif self._state == _State.EMERGE_WARN:
            self._state       = _State.SHELL_IDLE
            self._state_timer = SHELL_IDLE_FRAMES
            self.body.aabb.h  = self.SHELL_H
            self.body.pos[1] += (self.HEIGHT - self.SHELL_H)
            self.body.update_aabb()

        elif self._state == _State.SHELL_ROLL:
            self._state       = _State.SHELL_IDLE
            self._state_timer = SHELL_IDLE_FRAMES
            self.body.vel[0]  = 0.0
            self.shell_vel    = 0.0
            self._bounces     = 0

    def kick(self, direction: int):
        if self._state == _State.SHELL_IDLE:
            self._state      = _State.SHELL_ROLL
            self.shell_vel   = SHELL_KICK_SPEED * direction
            self.body.vel[0] = self.shell_vel
            self._bounces    = 0
            self.score_value = SCORE_KOOPA_SHELL

    def hit_by_fireball(self):
        self.alive     = False
        self.to_remove = True
        self._state    = _State.DEAD

    # ------------------------------------------------------------------
    # Draw
    # ------------------------------------------------------------------

    def draw(self, surface: pygame.Surface, camera):
        sprite = self.current_sprite
        if sprite is None:
            return
        sx, sy = camera.world_to_screen(self.body.x, self.body.y)
        off_x = (sprite.get_width()  - self.body.aabb.w) // 2
        off_y =  sprite.get_height() - self.body.aabb.h
        surface.blit(sprite, (int(sx) - off_x, int(sy) - off_y))
