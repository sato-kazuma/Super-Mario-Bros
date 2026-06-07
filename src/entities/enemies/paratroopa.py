"""
paratroopa.py - Paratroopa (koopa alato).

Comportamento:
  - Va avanti e indietro su PATROL_RANGE px attorno alla posizione di spawn.
  - Verde e rosso: stesso pattern di pattuglia orizzontale.
  - Stomp -> perde le ali, spawna KoopaTroopa nella direzione di volo.
"""

import os
import pygame
from ..base_entity import BaseEntity, AnimationState
from ...core.physics import PhysicsEngine
from ...settings import ASSETS_DIR, ENEMY_WALK_SPEED, TILE_SIZE


PATROL_RANGE = 80   # pixel per lato


class Paratroopa(BaseEntity):

    WIDTH     = 14
    HEIGHT    = 16
    FLY_SPEED = 1.2

    def __init__(self, x: float, y: float, color: str = "green", direction: int = -1):
        self.color    = color
        self._physics = PhysicsEngine()
        super().__init__(x, y)

        self.direction    = direction
        self.facing_right = direction > 0
        self.score_value  = 100

        self._origin_x  = float(x)
        self._patrol_dx = 0.0

        self.body.affected_by_gravity = False
        self.body.vel[0] = self.FLY_SPEED * self.direction
        self.body.vel[1] = 0.0

        self._spawn_koopa = False

    def _load_spr(self, rel: str, size) -> pygame.Surface:
        p = os.path.join(ASSETS_DIR, "sprites", "enemies", "koopa", rel)
        if os.path.isfile(p):
            try:
                surf = pygame.image.load(p).convert_alpha()
                return pygame.transform.scale(surf, size)
            except Exception:
                pass
        s = pygame.Surface(size, pygame.SRCALPHA)
        s.fill((0, 160, 80, 200) if self.color == "green" else (200, 60, 60, 200))
        return s

    def _setup_animations(self):
        ts = TILE_SIZE
        if self.color == "green":
            r1 = self._load_spr("flying/flying_green_koopa/right/flyng_green_koopa_anim1_right.png",  (ts, ts))
            r2 = self._load_spr("flying/flying_green_koopa/right/flying_green_koopa_anim2_right.png", (ts, ts))
        else:
            r1 = self._load_spr("flying/flying_red_koopa/right/red_koopa_flying_anim_1_right.png", (ts, ts))
            r2 = self._load_spr("flying/flying_red_koopa/right/red_koopa_flying_anim_2_right.png", (ts, ts))

        # Left = flip di right (sprite simmetrici)
        l1 = pygame.transform.flip(r1, True, False)
        l2 = pygame.transform.flip(r2, True, False)

        self._animations["fly_r"] = AnimationState([r1, r2], fps=8)
        self._animations["fly_l"] = AnimationState([l1, l2], fps=8)

    def _get_anim_key(self) -> str:
        return "fly_r" if self.facing_right else "fly_l"

    def update(self, dt: float, solid_rects=None, **kwargs):
        if not self.alive:
            return

        self._patrol_dx += self.FLY_SPEED * self.direction
        if abs(self._patrol_dx) >= PATROL_RANGE:
            self.direction    *= -1
            self.facing_right  = self.direction > 0
            self._patrol_dx    = PATROL_RANGE * (-1 if self.direction > 0 else 1)

        self.body.pos[0] += self.FLY_SPEED * self.direction
        self.body.update_aabb()

        if self.body.y > 500:
            self.to_remove = True
            self.alive     = False

        self._update_animation(dt)

    def stomp(self):
        self.alive        = False
        self.to_remove    = True
        self._spawn_koopa = True

    def hit_by_fireball(self):
        self.alive     = False
        self.to_remove = True

    def draw(self, surface: pygame.Surface, camera):
        sprite = self.current_sprite
        if sprite is None:
            return
        sx, sy = camera.world_to_screen(self.body.x, self.body.y)
        off_x = (sprite.get_width()  - self.body.aabb.w) // 2
        off_y =  sprite.get_height() - self.body.aabb.h
        surface.blit(sprite, (int(sx) - off_x, int(sy) - off_y))
