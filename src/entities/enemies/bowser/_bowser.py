"""
_bowser.py — Bowser: boss dei livelli castello.
"""
import os
import pygame
from ...base_entity import BaseEntity, AnimationState
from ....core.physics import PhysicsEngine
from ....settings import ASSETS_DIR, ENEMY_WALK_SPEED
from ._fireball import BowserFireball


class Bowser(BaseEntity):
    """
    Boss finale. Cammina avanti/indietro, lancia palle di fuoco,
    resiste a 5 colpi di fireball. Non stompabile.
    """

    WIDTH  = 32
    HEIGHT = 32

    MAX_HP           = 5
    FIRE_INTERVAL    = 120
    WALK_RANGE_TILES = 6
    DEATH_DURATION   = 60

    def __init__(self, x: float, y: float, direction: int = -1):
        self._physics = PhysicsEngine()
        super().__init__(x, y)

        self.direction    = direction
        self.body.vel[0]  = ENEMY_WALK_SPEED * 0.7 * direction
        self.facing_right = direction > 0
        self.score_value  = 5000

        self._hp                   = self.MAX_HP
        self._fire_timer           = self.FIRE_INTERVAL
        self._walk_start_x         = float(x)
        self._dying                = False
        self._death_timer          = 0
        self._pending_fireballs    = []
        self._mario_x              = x
        self._invincible_timer     = 0

        self._setup_animations()

    def _load_sprite(self, rel_path: str) -> pygame.Surface:
        path = os.path.join(ASSETS_DIR, "sprites", "enemies", "bowser", rel_path)
        try:
            return pygame.image.load(path).convert_alpha()
        except Exception:
            s = pygame.Surface((34, 34), pygame.SRCALPHA)
            s.fill((80, 160, 40, 220))
            return s

    def _setup_animations(self):
        w1 = self._load_sprite("bowser_model/left/bowser_walking_anim1_left.png")
        w2 = self._load_sprite("bowser_model/left/bowser_walking_anim2_left.png")
        f1 = self._load_sprite("bowser_model/left/bowser_about_to_fire_while_walking_anim1_left.png")
        f2 = self._load_sprite("bowser_model/left/bowser_about_to_fire_while_walking_anim2_left.png")

        flip = pygame.transform.flip
        self._animations["walk_l"] = AnimationState([w1, w2], fps=5)
        self._animations["walk_r"] = AnimationState([flip(w1, True, False),
                                                      flip(w2, True, False)], fps=5)
        self._animations["fire_l"] = AnimationState([f1, f2], fps=5)
        self._animations["fire_r"] = AnimationState([flip(f1, True, False),
                                                      flip(f2, True, False)], fps=5)
        self._animations["die"]    = AnimationState([w1], fps=1, loop=False)

    def _get_anim_key(self) -> str:
        if self._dying:
            return "die"
        d = "r" if self.facing_right else "l"
        return f"fire_{d}" if self._fire_timer < 30 else f"walk_{d}"

    def set_mario_x(self, mx: float):
        self._mario_x = mx

    @property
    def pending_fireballs(self) -> list:
        result = list(self._pending_fireballs)
        self._pending_fireballs.clear()
        return result

    def update(self, dt: float, solid_rects=None, **kwargs):
        if self._dying:
            self._death_timer -= 1
            if self._death_timer <= 0:
                self.to_remove = True
            self._update_animation(dt)
            return

        if self._invincible_timer > 0:
            self._invincible_timer -= 1

        self._physics.apply_gravity(self.body)
        result = self._physics.move_and_collide(self.body, solid_rects or [])

        # Inversione direzione per range o collisione muri
        dx = abs(self.body.x - self._walk_start_x)
        if dx >= self.WALK_RANGE_TILES * 32 or result.hit_left or result.hit_right:
            self.direction     *= -1
            self.body.vel[0]    = ENEMY_WALK_SPEED * 0.7 * self.direction
            self.facing_right   = self.direction > 0
            self._walk_start_x  = float(self.body.x)

        self._fire_timer -= 1
        if self._fire_timer <= 0:
            self._fire_timer = self.FIRE_INTERVAL
            self._shoot_fireball()

        self._update_animation(dt)

    def _shoot_fireball(self):
        direction = -1 if self._mario_x < self.body.x else 1
        fx = self.body.x + (self.body.aabb.w if direction > 0 else 0)
        fy = self.body.y + self.body.aabb.h // 2
        self._pending_fireballs.append(BowserFireball(fx, fy, direction))

    def stomp(self):
        pass   # Bowser non stompabile — LevelManager gestisce il danno a Mario

    def hit_by_fireball(self):
        if self._invincible_timer > 0:
            return
        self._hp -= 1
        self._invincible_timer = 30
        if self._hp <= 0:
            self._die()

    def _die(self):
        self._dying       = True
        self.alive        = False
        self._death_timer = self.DEATH_DURATION
        self.body.vel     = [0.0, 0.0]

    def draw(self, surface: pygame.Surface, camera):
        if self._dying and (self._death_timer // 4) % 2 == 0:
            return
        sprite = self.current_sprite
        if sprite is None:
            return
        sx, sy = camera.world_to_screen(self.body.x, self.body.y)
        sy -= max(0, sprite.get_height() - self.body.aabb.h)
        if self._invincible_timer > 0 and self._invincible_timer % 4 < 2:
            tinted = sprite.copy()
            tinted.fill((255, 255, 255, 80), special_flags=pygame.BLEND_RGBA_ADD)
            surface.blit(tinted, (int(sx), int(sy)))
        else:
            surface.blit(sprite, (int(sx), int(sy)))
        # HP bar
        bx, by, bw = int(sx), int(sy) - 6, self.body.aabb.w
        pygame.draw.rect(surface, (60, 0, 0),   (bx, by, bw, 4))
        pygame.draw.rect(surface, (220, 40, 40), (bx, by, int(bw * self._hp / self.MAX_HP), 4))
