"""
mario/__init__.py — Classe Mario: giocatore principale.
Usa mixin per separare animazioni e combattimento.
"""
import pygame
from ..base_entity import BaseEntity, AnimationState
from ...core.physics import PhysicsEngine
from ...core.asset_manager import AssetManager
from ...core.audio_manager import AudioManager
from ...core.debug_logger import dbg
from ...settings import (
    MARIO_WALK_SPEED, MARIO_RUN_SPEED, MARIO_FRICTION,
    JUMP_FORCE, MAX_FALL_SPEED, MARIO_INVINCIBLE_FRAMES, TILE_SIZE,
)
from ._states    import MarioState
from ._animation import _AnimMixin
from ._combat    import _CombatMixin


class Mario(_AnimMixin, _CombatMixin, BaseEntity):

    WIDTH_SMALL  = 12
    HEIGHT_SMALL = 14
    WIDTH_BIG    = 12
    HEIGHT_BIG   = 28

    def __init__(self, x: float, y: float):
        self.mario_state = MarioState.SMALL
        self.WIDTH  = self.WIDTH_SMALL
        self.HEIGHT = self.HEIGHT_SMALL
        self._assets  = AssetManager()
        self._physics = PhysicsEngine()
        super().__init__(x, y)

        self.score = 0
        self.coins = 0
        self.lives = 3

        self._jumping         = False
        self._jump_held_timer = 0
        self._MAX_JUMP_HOLD   = 12

        self._invincible_timer = 0
        self._blink_counter    = 0

        self.is_dead      = False
        self._death_timer = 0
        self._death_phase = 0
        self._death_vel   = 0.0

        self._star_timer  = 0
        self._star_active = False

        self._transition_timer  = 0
        self._transition_phase  = 0
        self._transition_target = None
        self._transition_from   = None
        self._visual_state      = None

        self._combo_idx   = 0
        self._combo_timer = 0

        self._skidding = False
        self._ducking  = False

        # Fuoco — burst: 2 spari, poi cooldown
        self._fire_cooldown      = 0
        self._FIRE_COOLDOWN_LONG = 120
        self._fire_burst_count   = 0
        self.active_fireballs    = 0

        self._setup_animations()

    # ------------------------------------------------------------------
    # Update principale
    # ------------------------------------------------------------------

    def update(self, dt, input_handler, solid_rects, locked=False, **kwargs):
        """locked=True: blocca input (dopo flagpole toccata)."""
        new_fireballs = []

        if self.is_dead:
            self._update_death()
            self._update_animation(dt)
            return new_fireballs

        if self._transition_timer > 0:
            self._transition_timer -= 1
            phase = (self._transition_timer // 5) % 2
            self._visual_state = (self._transition_target if phase == 0
                                  else self._transition_from)
            if self._transition_timer == 0:
                self._visual_state = None

        if self._star_active:
            self._star_timer -= 1
            if self._star_timer <= 0:
                self._star_active = False

        if self._invincible_timer > 0:
            self._invincible_timer -= 1
            self._blink_counter    += 1

        if self._fire_cooldown > 0:
            self._fire_cooldown -= 1
            if self._fire_cooldown == 0:
                self._fire_burst_count = 0

        self.update_combo(dt)

        if not locked:
            fb = self._handle_input(input_handler)
            if fb is not None:
                new_fireballs.append(fb)
        else:
            self.body.vel[0] = 0.0
            self._skidding   = False
            self._ducking    = False

        self._physics.apply_gravity(self.body)
        result = self._physics.move_and_collide(self.body, solid_rects)
        if result.hit_top and result.block_ref is not None:
            result.block_ref.on_hit(self)

        self._update_animation(dt)

        if not hasattr(self, "_dbg_tick"):
            self._dbg_tick = 0
        self._dbg_tick += 1
        if self._dbg_tick % 300 == 0:
            dbg("Mario", "state=%s dir=%s anim='%s' on_ground=%s vel=(%.1f,%.1f)" % (
                self.mario_state, "R" if self.facing_right else "L",
                self._get_anim_key(), self.body.on_ground,
                self.body.vel[0], self.body.vel[1]))

        return new_fireballs

    def _handle_input(self, inp):
        run   = inp.running()
        speed = MARIO_RUN_SPEED if run else MARIO_WALK_SPEED

        if (inp.ducking() and self.body.on_ground
                and self.mario_state != MarioState.SMALL):
            self._ducking = True
        else:
            self._ducking = False

        go_r = inp.moving_right()
        go_l = inp.moving_left()
        if go_r and go_l:
            go_r = go_l = False

        prev_vx = self.body.vel[0]

        if go_r:
            self.facing_right = True
            self.body.vel[0]  = min(self.body.vel[0] + 0.5, speed)
            self._skidding    = False
        elif go_l:
            self.facing_right = False
            self.body.vel[0]  = max(self.body.vel[0] - 0.5, -speed)
            self._skidding    = False
        else:
            self.body.vel[0] *= MARIO_FRICTION
            if abs(self.body.vel[0]) < 0.1:
                self.body.vel[0] = 0.0

        if self.body.on_ground:
            if prev_vx > 0.5 and go_l:    self._skidding = True
            elif prev_vx < -0.5 and go_r: self._skidding = True
            else:                          self._skidding = False

        if inp.jumping() and self.body.on_ground:
            self.body.vel[1]      = JUMP_FORCE
            self.body.on_ground   = False
            self._jumping         = True
            self._jump_held_timer = self._MAX_JUMP_HOLD
            AudioManager().jump(big=(self.mario_state != MarioState.SMALL))

        if inp.holding_jump() and self._jumping and self._jump_held_timer > 0:
            self.body.vel[1]      -= 0.3
            self._jump_held_timer -= 1
        else:
            self._jump_held_timer = 0

        if self.body.on_ground:
            self._jumping = False

        if (self.mario_state == MarioState.FIRE
                and inp.firing()
                and self._fire_cooldown == 0
                and self.active_fireballs < 2):
            self._fire_burst_count += 1
            if self._fire_burst_count >= 2:
                self._fire_cooldown = self._FIRE_COOLDOWN_LONG
            return self._shoot_fireball()

        return None

    def _shoot_fireball(self):
        from ..items import Fireball
        d  = 1 if self.facing_right else -1
        fx = self.body.x + (self.body.aabb.w if self.facing_right else 0)
        fy = self.body.y + self.body.aabb.h // 2
        return Fireball(fx, fy, d)

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def rect(self):
        return self.body.aabb.as_rect()

    @property
    def x(self):
        return self.body.x

    @property
    def y(self):
        return self.body.y
